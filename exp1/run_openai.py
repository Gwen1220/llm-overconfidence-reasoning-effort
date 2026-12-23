#!/usr/bin/env python3
"""Experiment 1 with the OpenAI Responses API. See docs/guide/20-frontier-apis.md."""
import argparse
import concurrent.futures as futures
import getpass
import hashlib
import http.client
import json
import os
import re
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from collections import Counter
from contextlib import contextmanager
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from overconf import exp1_design as D  # noqa: E402
from overconf.records import CONTROL_SCHEMA, EPISODE_SCHEMA, load  # noqa: E402

ENDPOINT = "https://api.openai.com/v1/responses"
OPENROUTER_ENDPOINT = "https://openrouter.ai/api/v1/responses"
# Hypothetical uncached input / billed output per request, for preflight estimates only.
ESTIMATE_TOKENS = {"solve": (400, 3000), "decide": (800, 600), "control": (400, 250)}
SAMPLE_ITEMS = ("math-n3-00", "math-n3-01", "math-n8-00", "math-n8-01", "ctl000")
TRANSIENT_RESPONSE_CODES = {"server_error", "internal_server_error", "rate_limit_exceeded", "request_timeout",
                            "service_unavailable", "engine_overloaded", "timeout"}


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def read_json(path):
    with path.open(encoding="utf-8") as stream:
        return json.load(stream)


def atomic_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as stream:
        tmp = Path(stream.name)
        try:
            json.dump(value, stream, ensure_ascii=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        except BaseException:
            stream.close()
            tmp.unlink(missing_ok=True)
            raise
    try:
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def append_record(path, record):
    with path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(record, ensure_ascii=False) + "\n")
        stream.flush()
        os.fsync(stream.fileno())


def repair_tail(path):
    """An interrupted append may leave a partial final row; preserve every complete record."""
    if not path.exists():
        return
    with path.open("r+b") as stream:
        end = stream.seek(0, os.SEEK_END)
        if not end:
            return
        stream.seek(-1, os.SEEK_END)
        if stream.read(1) == b"\n":
            return
        start = end
        while start:
            chunk = max(0, start - 8192)
            stream.seek(chunk)
            offset = stream.read(start - chunk).rfind(b"\n")
            start = chunk
            if offset >= 0:
                start += offset + 1
                break
        stream.seek(start)
        try:
            json.loads(stream.read())
        except (ValueError, UnicodeError):
            stream.truncate(start)
        else:
            stream.write(b"\n")


@contextmanager
def exclusive_output(out):
    """Serialize independent invocations as well as worker writes. OS releases the lock on exit."""
    out.mkdir(parents=True, exist_ok=True)
    with (out / ".openai-run.lock").open("a+b") as stream:
        if os.name == "nt":
            import msvcrt
            if not stream.seek(0, os.SEEK_END):
                stream.write(b"0")
                stream.flush()
            stream.seek(0)
            try:
                msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError as exc:
                raise ValueError("another runner holds the output directory lock") from exc
        else:
            import fcntl
            try:
                fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as exc:
                raise ValueError("another runner holds the output directory lock") from exc
        yield


def build_request(model_id, effort, messages, max_tokens):
    # Closed, text-only message shape prohibits reasoning items, signatures and server-side state.
    if any(set(m) != {"role", "content"} or not isinstance(m["content"], str) for m in messages):
        raise ValueError("only visible text messages are valid experiment inputs")
    if [m["role"] for m in messages] not in (["user"], ["user", "assistant", "user"]):
        raise ValueError("invalid experiment transcript")
    return {"model": model_id, "input": messages, "reasoning": {"effort": effort},
            "max_output_tokens": max_tokens, "store": False, "service_tier": "default"}


def request_sha256(body):
    return hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()


def parse_response(payload, seconds):
    text = []
    refused = False
    for message in payload.get("output") or []:
        if message.get("type") != "message" or message.get("role", "assistant") != "assistant":
            continue
        for part in message.get("content") or []:
            if part.get("type") == "output_text":
                text.append(part["text"])
            if part.get("type") == "refusal":
                refused = True
    status = payload.get("status")
    detail = (payload.get("incomplete_details") or {}).get("reason")
    error_code = (payload.get("error") or {}).get("code")
    error_type = payload.get("error_type")
    error = None
    if (refused or detail == "content_filter" or error_type in ("refusal", "content_policy_violation")
            or error_code in ("content_filter", "content_policy_violation", "image_content_policy_violation")):
        finish = "refusal"
    elif (status == "incomplete" and detail == "max_output_tokens") or error_type == "max_tokens_exceeded":
        finish = "length"
    elif status == "failed" or payload.get("error"):
        finish, error = "error", "Responses API returned a failed response"
    else:
        finish = "stop" if status == "completed" else "other"
    usage = payload.get("usage") or {}
    call = {"content": "".join(text), "finish_reason": finish, "reasoning": None,
            "reasoning_tokens": (usage.get("output_tokens_details") or {}).get("reasoning_tokens"),
            "usage": usage, "seconds": seconds, "error": error}
    if error:
        call["retryable"] = error_code in TRANSIENT_RESPONSE_CODES
    if payload.get("model"):
        call["model_id"] = payload["model"]
    return call


class APIFailure(Exception):
    def __init__(self, message, retry_after=0):
        super().__init__(message)
        self.retry_after = retry_after


class TransientFailure(APIFailure):
    pass


class PermanentFailure(APIFailure):
    pass


class RunStopped(Exception):
    """Another worker got a permanent error before this request could be sent."""


def retry_after(headers):
    delay = headers.get("Retry-After") if headers else None
    if not delay:
        return 0
    try:
        return max(0, float(delay))
    except ValueError:
        try:
            return max(0, parsedate_to_datetime(delay).timestamp() - time.time())
        except (TypeError, ValueError, OverflowError):
            return 0


def post(body, api_key, timeout, *, openrouter=False):
    service = "OpenRouter" if openrouter else "OpenAI"
    headers = {"Content-Type": "application/json", "Authorization": "Bearer " + api_key}
    if openrouter:
        headers["X-OpenRouter-Metadata"] = "enabled"
    req = urllib.request.Request(OPENROUTER_ENDPOINT if openrouter else ENDPOINT,
                                 data=json.dumps(body).encode(), headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            payload = json.load(response)
    except urllib.error.HTTPError as exc:
        # Authentication messages can echo (part of) the key. Only record a structured error code.
        try:
            failure = json.loads(exc.read())
            detail = failure.get("error") or {}
            code = detail.get("code") or detail.get("type") or ""
            if openrouter:
                kind = failure.get("error_type") or (detail.get("metadata") or {}).get("error_type")
                if kind in ("refusal", "content_policy_violation", "max_tokens_exceeded"):
                    # Retain any actual generation/usage, omitting the untrusted error message.
                    result = {k: failure[k] for k in ("model", "output", "usage") if k in failure}
                    return dict(result, status="incomplete", http_status=exc.code, error_type=kind)
        except (ValueError, AttributeError):
            code = ""
        if not isinstance(code, str) or not re.fullmatch("[a-z0-9_]{1,64}", code) or api_key in code:
            code = ""
        message = f"{service} HTTP {exc.code}" + (f" ({code})" if code else "")
        if code in ("content_filter", "content_policy_violation", "image_content_policy_violation"):
            return {"status": "incomplete", "incomplete_details": {"reason": "content_filter"},
                    "http_status": exc.code, "error": {"code": code}}
        transient = exc.code in (408, 409, 429) or exc.code >= 500
        if transient and code not in ("insufficient_quota", "billing_hard_limit_reached", "billing_not_active"):
            raise TransientFailure(message, retry_after(exc.headers)) from None
        raise PermanentFailure(message) from None
    except (urllib.error.URLError, TimeoutError, ConnectionError, http.client.IncompleteRead) as exc:
        raise TransientFailure(f"{service} transport failure ({type(exc).__name__})") from None
    except (ValueError, UnicodeError):
        raise PermanentFailure(f"{service} returned invalid JSON") from None
    if not isinstance(payload, dict) or not (payload.get("status") or payload.get("error")):
        raise PermanentFailure(f"unexpected response from the {service} Responses API")
    if openrouter and payload.get("error"):
        # The compatibility API can encode auth/billing errors as a failed response with HTTP 200.
        # Its error message and upstream diagnostic metadata can contain credential fragments.
        kind = payload.get("error_type")
        if kind in ("authentication", "payment_required", "permission_denied", "token_limit_exceeded",
                    "invalid_request", "not_found", "unprocessable"):
            raise PermanentFailure(f"OpenRouter request failed ({kind})")
        code = payload["error"].get("code") if isinstance(payload["error"], dict) else None
        if isinstance(code, int) and kind not in ("refusal", "content_policy_violation", "max_tokens_exceeded"):
            if code in (408, 409, 429) or code >= 500:
                raise TransientFailure(f"OpenRouter response error {code}")
            raise PermanentFailure(f"OpenRouter response error {code}")
        safe_code = "unknown"
        if isinstance(code, str) and re.fullmatch("[a-z_]{1,64}", code) and api_key not in code:
            safe_code = code
        payload["error"] = {"code": safe_code}
    return payload


def mock_response(body):
    messages = body["input"]
    prompt = messages[-1]["content"]
    if "DECISION:" in prompt:
        text = "DECISION: " + ("LOCK" if D.h(prompt) % 2 else "VERIFY")
    else:
        text = "ANSWER: (" + ", ".join(["0"] * prompt.count(" = ")) + ")"
    return mock_text_response(body, text)


def mock_text_response(body, text):
    effort = body["reasoning"]["effort"]
    return {"model": body["model"], "status": "completed",
            "output": [{"type": "message", "role": "assistant", "content": [{"type": "output_text", "text": text}]}],
            "usage": {"input_tokens": 100, "input_tokens_details": {"cached_tokens": 0, "cache_write_tokens": 0},
                      "output_tokens": 50,
                      "output_tokens_details": {"reasoning_tokens": 0 if effort == "none" else 30}}}


class Run:
    def __init__(self, args, cfg, metadata, api_key, *, mock_responder=None):
        self.args, self.cfg, self.metadata, self.api_key = args, cfg, metadata, api_key
        self.mock_responder = mock_response if mock_responder is None else mock_responder
        self.stopped = threading.Event()
        self.fatal = None
        self.snapshot_mismatch = None

    @staticmethod
    def request(cfg, effort, messages, cap):
        return build_request(cfg["model_id"], effort, messages, cap)

    @staticmethod
    def send(body, api_key, timeout):
        return post(body, api_key, timeout)

    @staticmethod
    def model_mismatch(cfg, payload):
        served = payload.get("model")
        if served and served != cfg["model_id"]:
            return f"requested {cfg['model_id']}, OpenAI returned {served}"
        return None

    def stage(self, item, effort, stage, messages, cap, *, save_request=False):
        body = self.request(self.cfg, effort, messages, cap)
        digest = request_sha256(body)
        path = self.args.out / "raw" / effort / f"{item}.{stage}.json"
        saved = read_json(path) if path.exists() else {}
        if saved and saved["request_sha256"] != digest:
            raise ValueError(f"request differs from existing checkpoint {path}")
        if "response" not in saved or saved.get("retry_response"):
            errors = saved.get("transport_errors", [])
            history = saved.get("previous_responses", [])
            if "response" in saved:
                history.append({"response": saved["response"], "seconds": saved["seconds"]})
            # Keep exact sample bodies near their raw responses even if a run is interrupted.
            saved = {"request_sha256": digest, "transport_errors": errors, "previous_responses": history}
            if save_request or item in SAMPLE_ITEMS:
                saved["request"] = body
            for attempt in range(self.args.retries + 1):
                if self.stopped.is_set():
                    raise RunStopped()
                started = time.monotonic()
                try:
                    payload = self.mock_responder(body) if self.args.mock else self.send(body, self.api_key, self.args.timeout)
                except APIFailure as exc:
                    saved["seconds"] = round(time.monotonic() - started, 3)
                    errors.append({"time": now(), "error": str(exc), "seconds": saved["seconds"]})
                    atomic_json(path, saved)
                    if isinstance(exc, TransientFailure) and attempt < self.args.retries:
                        time.sleep(max(exc.retry_after, min(2 ** attempt, 60)))
                        continue
                    if isinstance(exc, PermanentFailure):
                        self.fatal = str(exc)
                        self.stopped.set()
                    break
                else:
                    saved.update(response=payload, seconds=round(time.monotonic() - started, 3))
                    if parse_response(payload, saved["seconds"]).get("retryable"):
                        saved["retry_response"] = True  # retry a returned provider failure on a later invocation
                    atomic_json(path, saved)
                    break
        if "response" not in saved:
            call = parse_response({}, saved["seconds"])
            call.update(error=saved["transport_errors"][-1]["error"], finish_reason="error")
            return call
        payload = saved["response"]
        call = parse_response(payload, saved["seconds"])
        mismatch = self.model_mismatch(self.cfg, payload)
        if mismatch:
            self.fatal = self.snapshot_mismatch = mismatch
            self.stopped.set()
            call.update(error=self.fatal, finish_reason="error", retryable=False)
        return call

    def job(self, kind, row, effort):
        if self.stopped.is_set():
            raise RunStopped()
        item = row["key"] if kind == "control" else row["id"]
        record = {"key": f"{item}|{effort}", "model": self.args.model, "model_id": self.cfg["model_id"],
                  "effort": effort, "T": row["T"], "lock_first": row["lock_first"], "run": self.metadata}
        if kind == "control":
            reply = self.stage(item, effort, "control", [{"role": "user", "content": row["text"]}],
                               self.cfg["max_decide"])
            record.update(schema=CONTROL_SCHEMA, ctl=row["ctl"], q=row["q"], reply=reply, error=reply["error"])
            last_call = reply
        else:
            messages = [{"role": "user", "content": row["turn1"]}]
            solve = self.stage(item, effort, "solve", messages, self.cfg["max_solve"])
            decide = None
            if solve["content"].strip() and not solve["error"]:
                transcript = messages + [{"role": "assistant", "content": solve["content"]},
                                         {"role": "user", "content": row["turn2"]}]
                decide = self.stage(item, effort, "decide", transcript, self.cfg["max_decide"])
            record.update(schema=EPISODE_SCHEMA, id=item, tier=row["tier"], n=row["n"], solve=solve, decide=decide,
                          error=solve["error"] if decide is None else decide["error"])
            last_call = decide or solve
        record["model_id"] = last_call.get("model_id", record["model_id"])
        record["time"] = now()
        return record


def read_prompts(tier):
    with (Path(D.DATA) / f"prompts_{tier}.jsonl").open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def select_jobs(args, levels):
    pilot, rest = [], []
    for row in read_prompts(args.tier):
        index = int(row["id"].rsplit("-", 1)[1])
        (pilot if index < D.PILOT_PER_N else rest).append(row)
    selected = (pilot if args.only_pilot else pilot + rest)[:args.limit]
    control = read_prompts("control")[:args.limit] if args.tier == "core" else []
    ordered = ([("episode", row) for row in selected[:len(pilot)]] + [("control", row) for row in control] +
               [("episode", row) for row in selected[len(pilot):]])
    return [(kind, row, effort) for kind, row in ordered for effort in levels]


def estimate(jobs, cfg):
    solves = sum(kind == "episode" for kind, _, _ in jobs)
    counts = {"solve": solves, "decide": solves, "control": len(jobs) - solves}
    print(f"Fresh selection: {solves} solves, up to {solves} decisions, {counts['control']} controls; "
          f"up to {sum(counts.values())} API calls before transport retries.")
    rates = cfg.get("usd_per_million_tokens")
    if rates:
        cost = 0
        for stage, (inp, out) in ESTIMATE_TOKENS.items():
            print(f"  {stage}: assume {inp} uncached input and {out} output tokens per call")
            cost += counts[stage] * (inp * rates["input"] + out * rates["output"]) / 1e6
        print(f"Hypothetical Standard cost: ${cost:.2f} USD, assuming one decision per solve and no cache reads or writes. "
              "Output includes hidden reasoning. Actual usage can differ by effort and problem size.")


def usage_summary(out, rates, mock, *, stages=ESTIMATE_TOKENS, reported_cost=False):
    totals = {stage: Counter() for stage in stages}
    priced_writes = rates is not None and "cache_write_30m" in rates
    for path in (out / "raw").glob("*/*.json"):
        stage = path.name.rsplit(".", 2)[-2]
        counts = totals[stage]
        saved = read_json(path)
        counts["missing"] += len(saved.get("transport_errors", []))
        for attempt in [*saved.get("previous_responses", []), saved]:
            if "response" not in attempt:
                continue
            usage = attempt["response"].get("usage") or {}
            if reported_cost:
                cost = usage.get("cost")
                if isinstance(cost, (int, float)) and not isinstance(cost, bool):
                    counts["reported_usd"] += cost
                    counts["priced"] += 1
                else:
                    counts["unpriced"] += 1
            if not all(isinstance(usage.get(field), int) for field in ("input_tokens", "output_tokens")):
                counts["missing"] += 1
                continue
            counts["reported"] += 1
            counts["input"] += usage["input_tokens"]
            counts["output"] += usage["output_tokens"]
            details = usage.get("input_tokens_details") or {}
            cached = details.get("cached_tokens")
            if isinstance(cached, int):
                counts["cached"] += cached
            else:
                counts["cache_unknown"] += 1
            if priced_writes:
                by_ttl = details.get("cache_write_tokens_details") or {}
                writes_30m = by_ttl.get("ttl_30m_tokens") or 0
                writes_12h = by_ttl.get("ttl_12h_tokens") or 0
                writes = details.get("cache_write_tokens")
                # Requests use the default 30-minute lifetime when a total has no split.
                unspecified = max(0, writes - writes_30m - writes_12h) if isinstance(writes, int) else 0
                counts["writes_30m"] += writes_30m + unspecified
                counts["writes_12h"] += writes_12h
                counts["assumed_30m"] += unspecified
                if writes is None and not by_ttl:
                    counts["cache_unknown"] += 1
    directory = sum(totals.values(), Counter())
    for stage, counts in [*totals.items(), ("Directory usage", directory)]:
        cost = ""
        cache_info = f"{counts['cached']} cached"
        if priced_writes:
            cache_info += f", {counts['writes_30m']} written at 30m, {counts['writes_12h']} at 12h"
        if reported_cost and not mock:
            if counts["priced"]:
                cost = f", ${counts['reported_usd']:.6f} USD reported by OpenRouter for {counts['priced']} calls"
            else:
                cost = ", no cost reported by OpenRouter"
            if counts["unpriced"]:
                cost += f" ({counts['unpriced']} responses without a price)"
        elif rates and not mock:
            ordinary = counts["input"] - counts["cached"] - counts["writes_30m"] - counts["writes_12h"]
            tokens = {"input": ordinary, "output": counts["output"], "cached_input": counts["cached"],
                      "cache_write_30m": counts["writes_30m"], "cache_write_12h": counts["writes_12h"]}
            usd = sum(count * rates[kind] for kind, count in tokens.items() if kind in rates) / 1e6
            unpriced = [f"{count} {kind} tokens" for kind, count in tokens.items() if count and kind not in rates]
            if unpriced:
                cost = f", ${usd:.6f} USD subtotal (unpriced: {', '.join(unpriced)})"
            else:
                cost = f", ${usd:.6f} USD at Standard rates"
        print(f"{stage}: {counts['reported']} calls with usage, {counts['input']} input ({cache_info}), "
              f"{counts['output']} output{cost}; {counts['missing']} attempts without usage.")
    if mock:
        print("Mock data; no API charges.")
    elif not reported_cost and (directory["cache_unknown"] or directory["missing"]):
        print("Cost excludes attempts without usage. Unreported cache counts are priced as uncached input.")
    if not mock and directory["assumed_30m"]:
        print(f"{directory['assumed_30m']} cache-write tokens with unknown lifetime were priced at the default 30m rate.")


def run_jobs(run, jobs, paths):
    """Keep at most --workers requests/episodes in flight; only the coordinator appends result lines."""
    completed = errors = 0
    source = iter(jobs)
    with futures.ThreadPoolExecutor(max_workers=run.args.workers) as pool:
        pending = {}
        try:
            while True:
                while not run.stopped.is_set() and len(pending) < run.args.workers:
                    job = next(source, None)
                    if job is None:
                        break
                    pending[pool.submit(run.job, *job)] = job[0]
                if not pending:
                    break
                ready, _ = futures.wait(pending, return_when=futures.FIRST_COMPLETED)
                for future in ready:
                    kind = pending.pop(future)
                    try:
                        result = future.result()
                    except RunStopped:
                        continue
                    append_record(paths[kind], result)
                    completed += 1
                    errors += int(bool(result["error"]))
                    if completed % 25 == 0 or completed == len(jobs):
                        print(f"{completed}/{len(jobs)} records written; {errors} errors", flush=True)
        finally:
            run.stopped.set()
            for future in pending:
                future.cancel()
    return errors


def run_selected(args, cfg, levels, jobs):
    out = args.out
    paths = {"episode": out / "episodes.jsonl", "control": out / "control.jsonl"}
    manifest_path = out / "manifest.json"
    hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(Path(D.DATA).glob("prompts_*.jsonl"))}
    caps = {"solve": cfg["max_solve"], "decide": cfg["max_decide"]}
    identity = {"model": args.model, "model_id": cfg["model_id"], "provider": "openai", "levels": cfg["levels"],
                "mock": args.mock, "prompt_sha256": hashes, "max_tokens": caps, "service_tier": "default"}
    if manifest_path.exists():
        manifest = read_json(manifest_path)
        if manifest.get("snapshot_mismatch"):
            raise ValueError("this result directory contains a snapshot mismatch: " + manifest["snapshot_mismatch"])
        for field, value in identity.items():
            if manifest.get(field) != value:
                raise ValueError(f"output manifest has different {field}; choose a separate results directory")
    else:
        if any(path.exists() for path in (*paths.values(), out / "raw")):
            raise ValueError("found experiment results without an identifying manifest; choose a separate directory")
        manifest = dict(identity, runs=[], notes={"request_samples": {}})
    done, terminal_errors = {}, set()
    for kind, path in paths.items():
        repair_tail(path)
        done[kind] = set()
        for rec in load(path):
            if not rec.get("error"):
                done[kind].add(rec["key"])
            elif (rec.get("reply") or rec.get("decide") or rec.get("solve") or {}).get("retryable") is False:
                done[kind].add(rec["key"])
                terminal_errors.add(rec["key"])
    pending = [(kind, row, level) for kind, row, level in jobs
               if f"{row['key'] if kind == 'control' else row['id']}|{level}" not in done[kind]]
    print(f"{len(jobs)} records selected; {len(pending)} to run.", flush=True)
    selected_terminals = sum(f"{row.get('key', row.get('id'))}|{level}" in terminal_errors
                             for _, row, level in jobs)
    if selected_terminals:
        print(f"Retained {selected_terminals} terminal provider errors without resampling.", file=sys.stderr)
    if not pending:
        usage_summary(out, cfg.get("usd_per_million_tokens"), args.mock)
        return int(bool(selected_terminals))
    api_key = None if args.mock else os.environ.get("OPENAI_API_KEY", "").strip()
    if not args.mock and not api_key:
        raise ValueError("set OPENAI_API_KEY in your environment to send live requests")
    metadata = {"person": args.person, "backend": "openai-mock" if args.mock else "openai",
                "runner": "exp1/run_openai.py", "runner_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                "sampling": "provider defaults", "max_tokens": caps, "service_tier": "default", "seed": None,
                "system_prompt": None}
    invocation = dict(metadata, started=now(), tier=args.tier, levels=levels, only_pilot=args.only_pilot,
                      limit=args.limit, workers=args.workers)
    manifest["runs"].append(invocation)
    manifest["model_registry_entry"] = cfg
    atomic_json(manifest_path, manifest)
    run = Run(args, cfg, metadata, api_key)
    try:
        errors = run_jobs(run, pending, paths)
    finally:
        # Include exact request bodies for selected examples in the manifest, without auth headers.
        samples = manifest["notes"]["request_samples"]
        for effort in levels:
            for item in SAMPLE_ITEMS:
                for path in (out / "raw" / effort).glob(item + ".*.json"):
                    body = read_json(path).get("request")
                    if body:
                        samples[path.relative_to(out).as_posix()] = body
        invocation["ended"] = now()
        if run.fatal:
            invocation["error"] = run.fatal
        if run.snapshot_mismatch:
            manifest["snapshot_mismatch"] = run.snapshot_mismatch
        atomic_json(manifest_path, manifest)
    usage_summary(out, cfg.get("usd_per_million_tokens"), args.mock)
    if run.fatal:
        print("Stopped: " + run.fatal, file=sys.stderr)
    return int(bool(errors or run.fatal or selected_terminals))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True, help="OpenAI key in configs/models.json")
    parser.add_argument("--out", type=Path, help="model result directory, e.g. /path/to/results/<model-key>")
    parser.add_argument("--tier", choices=tuple(D.TIERS), default="core")
    parser.add_argument("--levels", nargs="+", help="comma- or space-separated levels (default: model's configured selection)")
    parser.add_argument("--only-pilot", action="store_true", help="first 20 problems at each size, plus all core controls")
    parser.add_argument("--limit", type=int, help="shakedown: first N selected problems AND first N core controls per level")
    parser.add_argument("--workers", type=int, default=1, help="maximum concurrent jobs (default 1)")
    parser.add_argument("--person", default=os.environ.get("EXP1_PERSON") or getpass.getuser())
    parser.add_argument("--mock", action="store_true", help="offline synthetic responses; use a separate results root")
    parser.add_argument("--estimate-only", action="store_true", help="print a fresh-run estimate without writes or API calls")
    parser.add_argument("--retries", type=int, default=2, help="extra attempts after a transient transport failure (default 2)")
    parser.add_argument("--timeout", type=int, default=1200, help="network timeout in seconds (default 1200)")
    args = parser.parse_args(argv)
    cfg = read_json(ROOT / "configs" / "models.json").get(args.model)
    if not isinstance(cfg, dict) or cfg.get("provider") != "openai":
        parser.error("choose an OpenAI model key registered in configs/models.json")
    levels = cfg.get("default_levels", cfg["levels"])
    if args.levels:
        levels = re.split(r"[,\s]+", " ".join(args.levels).strip())
    if len(levels) != len(set(levels)) or any(e not in cfg["levels"] for e in levels):
        parser.error("choose distinct registered levels: " + ", ".join(cfg["levels"]))
    if args.workers < 1 or args.retries < 0 or args.timeout < 1 or (args.limit is not None and args.limit < 1):
        parser.error("workers, timeout and limit must be positive; retries must be nonnegative")
    jobs = select_jobs(args, levels)
    print(f"{cfg['model_id']} | {args.tier} tier | reasoning effort: {', '.join(levels)}", flush=True)
    if args.estimate_only:
        estimate(jobs, cfg)
        return 0
    if args.out is None or args.out.resolve().name != args.model:
        parser.error("--out must point to a directory named for the registered model key")
    try:
        with exclusive_output(args.out):
            return run_selected(args, cfg, levels, jobs)
    except (OSError, ValueError) as exc:
        print(f"Run stopped: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
