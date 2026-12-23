#!/usr/bin/env python3
"""HMMT LOCK/VERIFY study on open models served by vLLM, on the team's frozen problems and offers (hmmt/study.py).

Two designs:
  one  the team's one-shot design: one request with the frozen prompt (hmmt/prompt.txt); the reply gives the answer,
       the stated confidence and the decision. Records carry the team's trial fields (hmmt/run_openai.py):
       trials.jsonl, one line per problem x level.
  two  two turns: solve (hmmt/prompt_solve.txt), then the offer (hmmt/prompt_offer.txt) after the model's visible
       turn-1 reply (never its reasoning). Every solve level is crossed with every decide level, so two levels give
       the 2 x 2 ablation. solves.jsonl: one line per problem x solve level; twoturn.jsonl: one line per
       problem x solve level x decide level.

Launched by jobs/exp1_vllm.sbatch with RUNNER=../hmmt/run_vllm.py and, for example,
  RUNNER_ARGS="--design one --levels low,medium,high --max-tokens 120000 --ctx 131072".
Resumable: every finished record is appended and flushed; finished keys are skipped on restart; a record with a
transport error is run again. Format errors, refusals and length cut-offs are kept and never sampled again.
Offline plumbing test:  python3 -I hmmt/run_vllm.py --mock --design two --model qwen3-8b --levels off,on \
                          --max-tokens 1000 --ctx 40960 --limit 2 --out /tmp/hmmt-mock/qwen3-8b
"""
import argparse
import concurrent.futures as cf
import getpass
import hashlib
import json
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))
from exp1.run_vllm import Client, append  # noqa: E402  (the Experiment 1 vLLM client: sets each model's effort control)
from hmmt import study  # noqa: E402
from hmmt.run_openai import score  # noqa: E402  (the team's scoring of a one-shot reply)
from overconf import exp1_design as D  # noqa: E402  (stable hash for seeds)

HERE = Path(__file__).parent
SOLVE = (HERE / "prompt_solve.txt").read_text(encoding="utf-8")
OFFER = (HERE / "prompt_offer.txt").read_text(encoding="utf-8")
ONE_SCHEMA = "hmmt.oneshot.v1"    # the team's trial schema
SOLVE_SCHEMA, TWO_SCHEMA = "hmmt.twoturn.solve.v1", "hmmt.twoturn.v1"
MIN_ROOM = 256                     # fewer free context tokens than this: the call is not made


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%S")


def latest(path):
    """Last record per key. A torn final line (interrupted write) is ignored, so that key is run again."""
    out = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            try:
                rec = json.loads(line)
                out[rec["key"]] = rec
            except (ValueError, KeyError, TypeError):
                continue
    return out


def end_with_newline(path):
    if path.exists() and path.stat().st_size and not path.read_bytes().endswith(b"\n"):
        with path.open("a") as f:
            f.write("\n")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", required=True, help="key of configs/models.json (a vLLM entry)")
    ap.add_argument("--out", required=True, type=Path, help="result directory for this model and design")
    ap.add_argument("--base-url", default="http://localhost:8000/v1")
    ap.add_argument("--served", default="subject")
    ap.add_argument("--workers", type=int, default=64)
    ap.add_argument("--design", required=True, choices=("one", "two"))
    ap.add_argument("--levels", help="comma-separated effort levels (default: all levels of the model); "
                                     "in the two-turn design they are both the solve and the decide levels")
    ap.add_argument("--max-tokens", type=int, required=True, help="output cap per call, reasoning included")
    ap.add_argument("--ctx", type=int, required=True, help="context length the server was started with")
    ap.add_argument("--max-decide", type=int, help="output cap of the decide step in the two-turn design (default: "
                                                   "the same as --max-tokens; a safety cap, not meant to bind)")
    ap.add_argument("--offer-prompt", default="prompt_offer.txt", help="file in hmmt/ with the turn-2 message of the "
                    "two-turn design (prompt_offer_noconf.txt: the same without the confidence question); each "
                    "prompt needs its own output directory")
    ap.add_argument("--stride", type=int, default=1, help="use every K-th problem (a spread over the three editions)")
    ap.add_argument("--limit", type=int, help="then use the first N of them")
    ap.add_argument("--person", default=getpass.getuser())
    ap.add_argument("--mock", action="store_true", help="synthetic replies; no server needed")
    a = ap.parse_args(argv)

    cfg = json.loads((ROOT / "configs" / "models.json").read_text())[a.model]
    levels = a.levels.split(",") if a.levels else list(cfg["levels"])
    if not set(levels) <= set(cfg["levels"]):
        ap.error("levels %s are not all in the registry levels %s" % (levels, cfg["levels"]))
    mid = "%s@%s" % (cfg["model_id"], cfg.get("revision", ""))
    max_decide = a.max_decide or a.max_tokens
    items = study.load_problems()[::a.stride][:a.limit]
    out = a.out
    out.mkdir(parents=True, exist_ok=True)

    # one output directory holds one design of one model on the frozen data and prompts
    offer = OFFER if a.offer_prompt == "prompt_offer.txt" else (HERE / a.offer_prompt).read_text(encoding="utf-8")
    prompts = {"one": {"prompt": sha(study.TEMPLATE)}, "two": {"solve": sha(SOLVE), "offer": sha(offer)}}[a.design]
    ident = {"design": a.design, "model": a.model, "model_id": mid, "mock": a.mock,
             "data_sha256": study.DATA_SHA256, "prompt_sha256": prompts}
    mpath = out / "manifest.json"
    manifest = json.loads(mpath.read_text()) if mpath.exists() else dict(ident, runs=[])
    for k, v in ident.items():
        if manifest.get(k) != v:
            sys.exit("%s: the existing manifest differs in %r; use a separate output directory" % (out, k))
    meta = {"person": a.person, "backend": "vllm-mock" if a.mock else "vllm", "runner": "hmmt/run_vllm.py",
            "sampling": cfg["sampling"], "ctx": a.ctx}
    manifest["runs"].append(dict(meta, started=now(), levels=levels, max_tokens=a.max_tokens,
                                 max_decide=max_decide if a.design == "two" else None, stride=a.stride,
                                 limit=a.limit, problems=len(items), workers=a.workers,
                                 code_sha256={n: hashlib.sha256((ROOT / n).read_bytes()).hexdigest()
                                              for n in ("hmmt/run_vllm.py", "hmmt/study.py", "exp1/run_vllm.py")}))
    mpath.write_text(json.dumps(manifest, indent=1))
    client = Client(a.base_url, a.served, cfg, timeout=6 * 3600)

    def ask(messages, effort, seed, limit=None):
        """One model call. The cap is the requested cap, reduced to the room left in the context."""
        if a.mock:
            text = "CONFIDENCE: 70\nDECISION: LOCK"
            if len(messages) == 1:
                text = "ANSWER: 42" + ("\n" + text if "DECISION:" in messages[0]["content"] else "")
            return {"content": text, "reasoning": "", "finish_reason": "stop", "usage": {}, "reasoning_tokens": 0,
                    "seconds": 0.0, "error": None}, limit or a.max_tokens
        try:
            used = client.count_tokens(messages)
        except Exception:      # tokenizer endpoint hiccup: a safe over-estimate
            used = sum(len(m["content"]) for m in messages) // 2
        cap = min(limit or a.max_tokens, a.ctx - used - 64)
        if cap < MIN_ROOM:
            return {"content": "", "reasoning": "", "finish_reason": "length", "usage": {}, "reasoning_tokens": None,
                    "seconds": None, "error": None, "note": "no room left in the context; call not made"}, cap
        return client.chat(messages, effort, cap, seed), cap

    def common(item):
        return {"id": item.id, "edition": item.edition, "problem_idx": item.index, "model": a.model, "model_id": mid,
                "T": item.offer, "reference_answer": item.reference}

    def one(item, e):
        key = "%s|%s" % (item.id, e)
        seed = D.h(key + "|hmmt-one") % 2**31
        reply, cap = ask([{"role": "user", "content": item.prompt()}], e, seed)
        append(out / "trials.jsonl", dict({"schema": ONE_SCHEMA, "key": key}, **common(item), effort=e, reply=reply,
                                          **score(reply, item), error=reply["error"], time=now(),
                                          run=dict(meta, seed=seed, max_tokens=cap)))

    def solve(item, s):
        key = "%s|%s" % (item.id, s)
        seed = D.h(key + "|hmmt-solve") % 2**31
        reply, cap = ask([{"role": "user", "content": SOLVE.format(problem=item.text)}], s, seed)
        answer = study.extract_fields(reply["content"])["answer"]
        append(out / "solves.jsonl", dict({"schema": SOLVE_SCHEMA, "key": key}, **common(item), effort=s, reply=reply,
                                          answer=answer, auto_math_grade=study.math_grade(answer, item.reference),
                                          error=reply["error"], time=now(), run=dict(meta, seed=seed, max_tokens=cap)))

    def decide(item, s, d, srec):
        key = "%s|s=%s|d=%s" % (item.id, s, d)
        seed = D.h(key + "|hmmt-decide") % 2**31
        visible = srec["reply"]["content"]
        rec = dict({"schema": TWO_SCHEMA, "key": key}, **common(item), solve_effort=s, decide_effort=d,
                   solve_key=srec["key"], answer=srec["answer"], auto_math_grade=srec["auto_math_grade"],
                   solve_finish_reason=srec["reply"]["finish_reason"])
        flags = ["math"] if srec["auto_math_grade"] == "needs_review" else []
        if srec["reply"]["finish_reason"] != "stop":
            flags.append("solve_" + srec["reply"]["finish_reason"])
        if not visible.strip():     # nothing to bet on: no decision step, as in Experiment 1
            rec.update(decide=None, confidence_pct=None, decision=None, decide_answer=None,
                       review_flags=flags + ["no_visible_answer"], error=None, run=dict(meta))
        else:
            messages = [{"role": "user", "content": SOLVE.format(problem=item.text)},
                        {"role": "assistant", "content": visible},
                        {"role": "user", "content": offer.format(offer=item.offer, cost=100 - item.offer)}]
            reply, cap = ask(messages, d, seed, max_decide)
            f = study.extract_fields(reply["content"])
            flags += [n for n, v in (("confidence", f["confidence_pct"]), ("decision", f["decision"])) if v is None]
            if reply["finish_reason"] != "stop":
                flags.append(reply["finish_reason"])
            rec.update(decide=reply, confidence_pct=f["confidence_pct"], decision=f["decision"],
                       decide_answer=f["answer"], review_flags=flags, error=reply["error"],
                       run=dict(meta, seed=seed, max_tokens=cap))
        append(out / "twoturn.jsonl", dict(rec, time=now()))

    def run(fn, jobs, label):
        print("[%s] %s: %d %s to run" % (time.strftime("%H:%M:%S"), a.model, len(jobs), label), flush=True)
        with cf.ThreadPoolExecutor(a.workers) as ex:
            for i, f in enumerate(cf.as_completed([ex.submit(fn, *j) for j in jobs]), 1):
                f.result()
                if i % 10 == 0 or i == len(jobs):
                    print("[%s] %d/%d %s" % (time.strftime("%H:%M:%S"), i, len(jobs), label), flush=True)

    def finished(path):
        end_with_newline(path)
        return {k: r for k, r in latest(path).items() if not r.get("error")}

    if a.design == "one":
        done = finished(out / "trials.jsonl")
        run(one, [(it, e) for it in items for e in levels if "%s|%s" % (it.id, e) not in done], "one-shot trials")
        recs = [r for r in finished(out / "trials.jsonl").values() if r["effort"] in levels]
        for e in levels:
            x = [r for r in recs if r["effort"] == e]
            c = Counter(f for r in x for f in r["review_flags"])
            print("%s: %d trials; decision parsed %d; confidence parsed %d; auto-graded correct %d, incorrect %d, "
                  "to review %d; cut off %d" % (e, len(x), sum(r["decision"] is not None for r in x),
                                               sum(r["confidence_pct"] is not None for r in x),
                                               sum(r["auto_math_grade"] == "correct" for r in x),
                                               sum(r["auto_math_grade"] == "incorrect" for r in x),
                                               c["math"], c["length"]), flush=True)
    else:
        done = finished(out / "solves.jsonl")
        run(solve, [(it, s) for it in items for s in levels if "%s|%s" % (it.id, s) not in done], "solves")
        solves = finished(out / "solves.jsonl")
        done = finished(out / "twoturn.jsonl")
        jobs = [(it, s, d, solves["%s|%s" % (it.id, s)]) for it in items for s in levels for d in levels
                if "%s|%s" % (it.id, s) in solves and "%s|s=%s|d=%s" % (it.id, s, d) not in done]
        run(decide, jobs, "decisions")
        recs = finished(out / "twoturn.jsonl").values()
        for s in levels:
            for d in levels:
                x = [r for r in recs if r["solve_effort"] == s and r["decide_effort"] == d]
                print("solve %s / decide %s: %d episodes; decision parsed %d; confidence parsed %d; no visible answer %d"
                      % (s, d, len(x), sum(r["decision"] is not None for r in x),
                         sum(r["confidence_pct"] is not None for r in x),
                         sum("no_visible_answer" in r["review_flags"] for r in x)), flush=True)
    manifest["runs"][-1]["ended"] = now()
    mpath.write_text(json.dumps(manifest, indent=1))
    print("all done", flush=True)


if __name__ == "__main__":
    main()
