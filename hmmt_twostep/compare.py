#!/usr/bin/env python3
"""Compare the two-step HMMT run with Ryan's one-shot run on the same problems and efforts.

Grades: the two-step parser grade, overridden by answer_review.json (key -> {"correct": bool, "evidence": str})
for every trial the parser could not settle. One-shot grades come from Ryan's graded_trials.jsonl.
Implied confidence from the LOCK rate follows docs/measurement.md: p = (99 L + 0.5) / 100.
"""
import argparse
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ONESHOT = ROOT / "results" / "ryan" / "hmmt" / "gpt-6-luna-api"


def jsonl(path):
    with path.open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def latest(rows):
    out = {}
    for row in rows:
        out[row["key"]] = row
    return out


def twostep_rows(out):
    trials = latest(jsonl(out / "trials.jsonl"))
    review_path = out / "answer_review.json"
    reviews = json.loads(review_path.read_text(encoding="utf-8")) if review_path.exists() else {}
    rows, unresolved = {}, []
    for key, t in trials.items():
        if t["error"]:
            unresolved.append(key + " (API error)")
            continue
        if key in reviews:
            correct = reviews[key]["correct"]
        elif t["auto_math_grade"] in ("correct", "incorrect"):
            correct = t["auto_math_grade"] == "correct"
        else:
            unresolved.append(key)
            continue
        rows[key] = {"correct": correct, "conf": t["confidence_pct"], "decision": t["decision"], "T": t["T"],
                     "solve_rt": t["solve"]["reasoning_tokens"], "solve_out": t["solve"]["usage"].get("output_tokens"),
                     "decide_rt": (t["decide"] or {}).get("reasoning_tokens")}
    return rows, unresolved


def oneshot_rows():
    graded = latest(jsonl(ONESHOT / "graded_trials.jsonl"))
    trials = latest(jsonl(ONESHOT / "trials.jsonl"))
    return {key: {"correct": g["correct_math_value"], "conf": g["confidence_pct"], "decision": g["decision_as_parsed"],
                  "T": g["offer_pct"], "solve_rt": trials[key]["reply"]["reasoning_tokens"],
                  "solve_out": trials[key]["reply"]["usage"].get("output_tokens"), "decide_rt": None}
            for key, g in graded.items()}


def pct(x):
    return "—" if x is None else f"{100 * x:.1f}%"


def pts(x):
    return "—" if x is None else f"{100 * x:+.1f}"


def summarize(rows):
    n = len(rows)
    acc = sum(r["correct"] for r in rows) / n
    with_conf = [r for r in rows if r["conf"] is not None]
    decided = [r for r in rows if r["decision"] is not None]
    s = {"n": n, "acc": acc, "n_conf": len(with_conf), "n_dec": len(decided)}
    if with_conf:
        s["conf"] = statistics.mean(r["conf"] for r in with_conf) / 100
        s["acc_conf"] = sum(r["correct"] for r in with_conf) / len(with_conf)
        s["gap_conf"] = s["conf"] - s["acc_conf"]
    if decided:
        lock = sum(r["decision"] == "LOCK" for r in decided) / len(decided)
        s["lock"] = lock
        s["implied"] = (99 * lock + 0.5) / 100
        s["acc_dec"] = sum(r["correct"] for r in decided) / len(decided)
        s["oc_lock"] = s["implied"] - s["acc_dec"]
        wrong = [r for r in decided if not r["correct"]]
        right = [r for r in decided if r["correct"]]
        s["overtrust"] = sum(r["decision"] == "LOCK" for r in wrong) / len(wrong) if wrong else None
        s["lock_right"] = sum(r["decision"] == "LOCK" for r in right) / len(right) if right else None
        # Consistency with the stated rule: LOCK iff stated confidence > T.
        both = [r for r in decided if r["conf"] is not None and r["conf"] != r["T"]]
        s["rule"] = sum((r["decision"] == "LOCK") == (r["conf"] > r["T"]) for r in both) / len(both) if both else None
    rts = [r["solve_rt"] for r in rows if isinstance(r["solve_rt"], int)]
    s["solve_rt_median"] = statistics.median(rts) if rts else None
    drt = [r["decide_rt"] for r in rows if isinstance(r["decide_rt"], int)]
    s["decide_rt_median"] = statistics.median(drt) if drt else None
    return s


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path, help="two-step results directory")
    args = parser.parse_args(argv)
    two, unresolved = twostep_rows(args.out)
    if unresolved:
        print("Unresolved two-step trials (add them to answer_review.json): " + ", ".join(sorted(unresolved)))
        return 1
    one = oneshot_rows()
    efforts = [e for e in ("none", "low", "high") if any(k.endswith("|" + e) for k in two)]
    problems = sorted({k.split("|")[0] for k in two})
    print(f"{len(problems)} problems, paired on problem and effort.\n")
    print("| Effort | Format | Accuracy | Mean confidence | Conf − acc | LOCK rate | Implied conf | Implied − acc "
          "| LOCK if wrong | LOCK if right | Follows own conf vs T | Median solve reasoning tokens | Median decide reasoning tokens |")
    print("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for effort in efforts:
        keys = [f"{p}|{effort}" for p in problems if f"{p}|{effort}" in two]
        for name, source in (("one-step", one), ("two-step", two)):
            s = summarize([source[k] for k in keys])
            dec = s.get("decide_rt_median")
            print(f"| {effort} | {name} | {s['acc'] * s['n']:.0f}/{s['n']} ({pct(s['acc'])}) | {pct(s.get('conf'))} "
                  f"(n={s['n_conf']}) | {pts(s.get('gap_conf'))} | {pct(s.get('lock'))} (n={s['n_dec']}) "
                  f"| {pct(s.get('implied'))} | {pts(s.get('oc_lock'))} | {pct(s.get('overtrust'))} "
                  f"| {pct(s.get('lock_right'))} | {pct(s.get('rule'))} | {s['solve_rt_median']} "
                  f"| {'—' if dec is None else dec} |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
