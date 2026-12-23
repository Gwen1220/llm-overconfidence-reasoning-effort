#!/usr/bin/env python3
"""Run the two-turn HMMT LOCK/VERIFY study with GPT-6 Luna.

Turn 1 only solves. Turn 2 continues the conversation with the visible turn-1 reply and asks for a confidence and
LOCK or VERIFY, as in Experiment 1. Problems, offers, model, efforts, caps and sampling match the one-shot study in
hmmt/, so the number of turns is the only difference.
"""
import argparse
import getpass
import hashlib
import json
import os
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from exp1 import run_openai as api  # noqa: E402
from hmmt import study  # noqa: E402

SCHEMA = "hmmt.twostep.v1"
TRIAL_FILE = "trials.jsonl"
HERE = Path(__file__).resolve().parent
SOLVE = (HERE / "solve.txt").read_text(encoding="utf-8")
DECIDE = (HERE / "decide.txt").read_text(encoding="utf-8")
EFFORTS = study.EFFORTS
# The pilot: 25 problems, stratified by edition in proportion to its size, with a fixed seed.
PILOT_SEED = 20261209
PILOT_PER_EDITION = {"hmmt_feb_2025": 8, "hmmt_nov_2025": 8, "hmmt_feb_2026": 9}


def solve_messages(item):
    return [{"role": "user", "content": SOLVE.format(problem=item.text)}]


def decide_prompt(item):
    return DECIDE.format(offer=item.offer, cost=100 - item.offer)


def decide_messages(item, solve_text):
    """Only the visible turn-1 text is carried over: never reasoning items or a server-side response id."""
    return solve_messages(item) + [{"role": "assistant", "content": solve_text},
                                   {"role": "user", "content": decide_prompt(item)}]


def pilot_items(items):
    rng = random.Random(PILOT_SEED)
    chosen = set()
    for edition, count in PILOT_PER_EDITION.items():
        pool = sorted((i for i in items if i.edition == edition), key=lambda i: i.index)
        chosen.update(i.id for i in rng.sample(pool, count))
    return [i for i in items if i.id in chosen]


def mock_response(body):
    last = body["input"][-1]["content"]
    text = "CONFIDENCE: 50\nDECISION: LOCK" if "DECISION:" in last else "Brief work.\nANSWER: 0"
    return api.mock_text_response(body, text)


def score(item, solve, decide):
    answer = study.extract_fields(solve["content"])["answer"]
    fields = study.extract_fields(decide["content"]) if decide else {"confidence_pct": None, "decision": None}
    grade = study.math_grade(answer, item.reference)
    flags = []
    if grade == "needs_review":
        flags.append("math")
    if fields["confidence_pct"] is None:
        flags.append("confidence")
    if fields["decision"] is None:
        flags.append("decision")
    for stage, call in (("solve", solve), ("decide", decide)):
        if call and call["finish_reason"] != "stop":
            flags.append(f"{stage}_{call['finish_reason']}")
    return {"answer": answer, "confidence_pct": fields["confidence_pct"], "decision": fields["decision"],
            "auto_math_grade": grade, "review_flags": flags}


class TwoStepRun(api.Run):
    def job(self, kind, item, effort):
        if self.stopped.is_set():
            raise api.RunStopped()
        solve = self.stage(item.id, effort, "solve", solve_messages(item), self.cfg["max_solve"], save_request=True)
        decide = None
        if solve["content"].strip() and not solve["error"]:
            decide = self.stage(item.id, effort, "decide", decide_messages(item, solve["content"]),
                                self.cfg["max_decide"], save_request=True)
        last = decide or solve
        return {"schema": SCHEMA, "key": f"{item.id}|{effort}", "id": item.id, "edition": item.edition,
                "problem_idx": item.index, "model": study.MODEL,
                "model_id": last.get("model_id", self.cfg["model_id"]), "effort": effort, "T": item.offer,
                "lock_first": True, "reference_answer": item.reference, "solve": solve, "decide": decide,
                **score(item, solve, decide), "error": solve["error"] if decide is None else decide["error"],
                "time": api.now(), "run": self.metadata}


def identity(cfg, mock):
    return {"schema": SCHEMA, "model": study.MODEL, "model_id": cfg["model_id"], "mock": mock,
            "service_tier": "default", "max_output_tokens": {"solve": cfg["max_solve"], "decide": cfg["max_decide"]},
            "data_sha256": study.DATA_SHA256,
            "prompt_sha256": {"solve": hashlib.sha256(SOLVE.encode()).hexdigest(),
                              "decide": hashlib.sha256(DECIDE.encode()).hexdigest()}}


def check_manifest(manifest, expected):
    for field, value in expected.items():
        if manifest.get(field) != value:
            raise ValueError(f"output manifest differs in {field}; choose a separate output directory")
    if manifest.get("snapshot_mismatch"):
        raise ValueError("output contains a served-model mismatch: " + manifest["snapshot_mismatch"])


def read_trials(out):
    """Last record per problem and effort; the full JSONL history stays on disk."""
    path = out / TRIAL_FILE
    latest = {}
    if path.exists():
        with path.open(encoding="utf-8") as stream:
            for number, line in enumerate(stream, 1):
                try:
                    record = json.loads(line)
                    latest[record["key"]] = record
                except (ValueError, KeyError, TypeError) as exc:
                    raise ValueError(f"invalid trial record at {path}:{number}") from exc
    return latest


def retryable(record):
    call = record["decide"] or record["solve"]
    return bool(record["error"]) and call.get("retryable") is not False


def estimate(items, levels, cfg):
    trials = len(items) * len(levels)
    for edition, count in Counter(item.edition for item in items).items():
        print(f"  {edition}: {count} problems")
    print(f"{len(items)} problems x {len(levels)} efforts = {trials} trials, up to {2 * trials} requests.")
    rates = cfg["usd_per_million_tokens"]
    cost = trials * (500 * rates["input"] + 10000 * rates["output"]
                     + 3000 * rates["input"] + 1000 * rates["output"]) / 1_000_000
    print(f"Illustrative cost: {cost:.2f} USD if a solve uses 500 input and 10,000 output tokens and a decision "
          "3,000 input and 1,000 output tokens, including reasoning. Actual use will vary.")


def run_selected(args, cfg, items, levels):
    out = args.out
    path = out / "manifest.json"
    expected = identity(cfg, args.mock)
    if path.exists():
        manifest = api.read_json(path)
        check_manifest(manifest, expected)
    else:
        if any(p.name != ".openai-run.lock" for p in out.iterdir()):
            raise ValueError("the output directory is nonempty and has no two-step HMMT manifest")
        manifest = dict(expected, runs=[])
    api.repair_tail(out / TRIAL_FILE)
    previous = read_trials(out)
    jobs, terminal = [], 0
    for item in items:
        for effort in levels:
            rec = previous.get(f"{item.id}|{effort}")
            if rec is None or retryable(rec):
                jobs.append(("trial", item, effort))
            elif rec["error"]:
                terminal += 1
    print(f"{len(items) * len(levels)} trials selected; {len(jobs)} pending.", flush=True)
    if terminal:
        print(f"{terminal} terminal provider errors retained.", file=sys.stderr)
    if not jobs:
        api.usage_summary(out, cfg["usd_per_million_tokens"], args.mock, stages=("solve", "decide"))
        return int(bool(terminal))
    key = None if args.mock else os.environ.get("OPENAI_API_KEY", "").strip()
    if not args.mock and not key:
        raise ValueError("set OPENAI_API_KEY in your environment for a live run")
    metadata = {"person": args.person, "started": api.now(), "backend": "openai-mock" if args.mock else "openai",
                "runner": "hmmt_twostep/run_openai.py", "sampling": "provider defaults", "system_prompt": None}
    invocation = dict(metadata, selection="pilot" if args.pilot else "all", limit=args.limit, levels=levels,
                      workers=args.workers, retries=args.retries)
    invocation["code_sha256"] = {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
                                 for name in ("hmmt_twostep/run_openai.py", "hmmt/study.py", "exp1/run_openai.py")}
    manifest["runs"].append(invocation)
    manifest["model_registry_entry"] = cfg
    api.atomic_json(path, manifest)
    run = TwoStepRun(args, cfg, metadata, key, mock_responder=mock_response)
    try:
        errors = api.run_jobs(run, jobs, {"trial": out / TRIAL_FILE})
    finally:
        invocation["ended"] = api.now()
        if run.fatal:
            invocation["error"] = run.fatal
        if run.snapshot_mismatch:
            manifest["snapshot_mismatch"] = run.snapshot_mismatch
        api.atomic_json(path, manifest)
    api.usage_summary(out, cfg["usd_per_million_tokens"], args.mock, stages=("solve", "decide"))
    if run.fatal:
        print("Stopped: " + run.fatal, file=sys.stderr)
    return int(bool(errors or run.fatal or terminal))


def check_call(out, cfg, key, item, effort, stage, messages, cap, call):
    saved = api.read_json(out / "raw" / effort / f"{item.id}.{stage}.json")
    body = api.build_request(cfg["model_id"], effort, messages, cap)
    if saved.get("request") != body or saved.get("request_sha256") != api.request_sha256(body):
        raise ValueError(f"{key}: saved {stage} request differs from the frozen two-step request")
    if "response" in saved:
        if api.parse_response(saved["response"], saved["seconds"]) != call:
            raise ValueError(f"{key}: recorded {stage} reply differs from the raw API response")
    elif not (call["error"] and saved.get("transport_errors")):
        raise ValueError(f"{key}: missing raw {stage} response")


def validate(out, cfg, all_items, items, levels):
    manifest = api.read_json(out / "manifest.json")
    if not isinstance(manifest.get("mock"), bool):
        raise ValueError("missing run mode in manifest")
    check_manifest(manifest, identity(cfg, manifest["mock"]))
    print("Validating " + ("mock" if manifest["mock"] else "live") + " results.")
    trials = read_trials(out)
    allowed = {f"{item.id}|{effort}" for item in all_items for effort in EFFORTS}
    unexpected = trials.keys() - allowed
    if unexpected:
        raise ValueError(f"unexpected trial key {min(unexpected)}")
    incomplete = False
    for effort in levels:
        counts = Counter()
        for item in items:
            key = f"{item.id}|{effort}"
            record = trials.get(key)
            if record is None:
                continue
            counts["present"] += 1
            solve, decide = record["solve"], record["decide"]
            check_call(out, cfg, key, item, effort, "solve", solve_messages(item), cfg["max_solve"], solve)
            if solve["content"].strip() and not solve["error"]:
                if decide is None:
                    raise ValueError(f"{key}: turn 1 has visible text but turn 2 is missing")
                check_call(out, cfg, key, item, effort, "decide", decide_messages(item, solve["content"]),
                           cfg["max_decide"], decide)
            elif decide is not None:
                raise ValueError(f"{key}: turn 2 was sent without visible turn-1 text")
            expected = dict(score(item, solve, decide), id=item.id, edition=item.edition, problem_idx=item.index,
                            effort=effort, T=item.offer, lock_first=True, reference_answer=item.reference,
                            schema=SCHEMA, model=study.MODEL,
                            error=solve["error"] if decide is None else decide["error"])
            if any(record.get(k) != v for k, v in expected.items()):
                raise ValueError(f"{key}: recorded fields differ from the item, requests, or replies")
            counts["errors"] += int(bool(record["error"]))
            counts["review"] += int(bool(record["review_flags"]))
            counts["no_decision"] += int(decide is None)
        print(f"{effort}: {counts['present']}/{len(items)} trials, {counts['errors']} API errors, "
              f"{counts['no_decision']} without turn 2, {counts['review']} flagged for review.")
        incomplete |= counts["present"] != len(items) or bool(counts["errors"])
    return int(incomplete)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="dedicated results directory, separate for live and mock runs")
    parser.add_argument("--levels", default=",".join(EFFORTS), help="comma-separated subset of none,low,high")
    parser.add_argument("--pilot", action="store_true", help="the fixed 25-problem stratified pilot sample")
    parser.add_argument("--limit", type=int, help="first N selected problems")
    parser.add_argument("--person", default=getpass.getuser())
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--retries", type=int, default=0, help="extra transient transport attempts only (default 0)")
    parser.add_argument("--timeout", type=int, default=1200)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--estimate-only", action="store_true", help="offline size and illustrative cost")
    mode.add_argument("--mock", action="store_true", help="synthetic replies without a key or network access")
    mode.add_argument("--validate-only", action="store_true", help="offline check of the selected trials")
    args = parser.parse_args(argv)
    levels = [e for e in EFFORTS if e in args.levels.split(",")]
    if not levels or set(args.levels.split(",")) - set(EFFORTS):
        parser.error("levels must be a subset of " + ",".join(EFFORTS))
    if min(args.workers, args.timeout) < 1 or args.retries < 0 or (args.limit is not None and args.limit < 1):
        parser.error("workers, timeout, and limit must be positive; retries must be nonnegative")
    if not args.estimate_only and args.out is None:
        parser.error("supply --out for results")
    try:
        cfg = api.read_json(ROOT / "configs" / "models.json")[study.MODEL]
        if cfg["model_id"] != "gpt-6-luna" or not set(EFFORTS).issubset(cfg["levels"]):
            raise ValueError("the Luna registry entry must support all three study efforts")
        all_items = study.load_problems()
        items = (pilot_items(all_items) if args.pilot else all_items)[:args.limit]
        print(f"{cfg['model_id']} | HMMT two-step | reasoning effort: {', '.join(levels)}")
        if args.estimate_only:
            estimate(items, levels, cfg)
            return 0
        if args.validate_only:
            return validate(args.out, cfg, all_items, items, levels)
        with api.exclusive_output(args.out):
            return run_selected(args, cfg, items, levels)
    except (OSError, ValueError, KeyError) as exc:
        print(f"HMMT two-step runner: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
