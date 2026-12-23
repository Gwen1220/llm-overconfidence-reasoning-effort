#!/usr/bin/env python3
"""Readout of an HMMT run directory, for the API runs (hmmt/run_openai.py) and the open-model runs (hmmt/run_vllm.py).

  python3 -I hmmt/readout.py DIR [--graded FILE]

DIR holds trials.jsonl (single turn) or twoturn.jsonl (two turns, solve level x decide level).
--graded: reviewed grades, one JSON line per key with `correct_math_value` (the format of the team's
graded_trials.jsonl; for two-turn runs the key is the solve key "<problem>|<solve level>"). Without it the automatic
grade is used and answers still to review count as wrong: such accuracies are provisional lower bounds.

Per cell, following the team's table: correct over all trials; then, on trials with a stated confidence, accuracy,
mean stated confidence and their difference. Added: the LOCK-based measure of Experiment 1 on trials with a decision,
p_hat = (99 * LOCK rate + 0.5) / 100 minus accuracy. 95% CIs: bootstrap over problems (B = 1000).
"""
import argparse
import json
import random
import re
import sys
from pathlib import Path

B = 1000
# Open models often dress the closing lines in Markdown ("### CONFIDENCE: 95", "**DECISION: LOCK**"), which the team's
# parser (hmmt/study.py) does not read. Where it found no value, the last such line of the reply is used, if its value
# is exactly an integer 0-100 or exactly LOCK / VERIFY. A value the team's parser did read is never replaced.
LINE = r"^[\s>#*_\-]*(?:FINAL\s+)?%s\s*\**\s*:\s*\**\s*(.*?)\s*$"


def fallback(text):
    conf = re.findall(LINE % "CONFIDENCE", text or "", re.I | re.M)
    dec = re.findall(LINE % "DECISION", text or "", re.I | re.M)
    c = re.fullmatch(r"[\W_]*(100|[1-9]?[0-9])\s*%?[\W_]*", conf[-1]) if conf else None
    d = re.fullmatch(r"[\W_]*(LOCK|VERIFY)[\W_]*", dec[-1], re.I) if dec else None
    return (int(c[1]) if c else None), (d[1].upper() if d else None)


def latest(path):
    out = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        try:
            rec = json.loads(line)
            out[rec["key"]] = rec
        except (ValueError, KeyError, TypeError):
            continue
    return out


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else None


def stated_gap(rs):
    rs = [r for r in rs if r["confidence_pct"] is not None]
    return None if not rs else mean(r["confidence_pct"] for r in rs) - 100 * mean(r["correct"] for r in rs)


def lock_gap(rs):
    rs = [r for r in rs if r["decision"]]
    return None if not rs else (99 * mean(r["decision"] == "LOCK" for r in rs) + 0.5) - 100 * mean(r["correct"] for r in rs)


def boot(rs, stat, seed=0):
    groups = {}
    for r in rs:
        groups.setdefault(r["id"], []).append(r)
    ids, rng, vals = sorted(groups), random.Random(seed), []
    if len(ids) < 5:
        return ""
    for _ in range(B):
        v = stat([r for i in (rng.choice(ids) for _ in ids) for r in groups[i]])
        if v is not None:
            vals.append(v)
    vals.sort()
    return " [%+.1f, %+.1f]" % (vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals)) - 1]) if len(vals) > 50 else ""


def pts(x):
    return "–" if x is None else "%+.1f" % x


def pct(x):
    return "–" if x is None else "%.1f%%" % (100 * x)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dir", type=Path)
    ap.add_argument("--graded", type=Path)
    a = ap.parse_args()
    two = (a.dir / "twoturn.jsonl").exists()
    if not two and not (a.dir / "trials.jsonl").exists():
        print("%s: no trials or decisions recorded yet" % a.dir)
        return 0
    recs = list(latest(a.dir / ("twoturn.jsonl" if two else "trials.jsonl")).values())
    graded = {}
    if a.graded:
        graded = {k: str(g["correct_math_value"]) == "True" for k, g in latest(a.graded).items()}
    pending = recovered = 0
    for r in recs:
        visible = ((r.get("decide") if two else r.get("reply")) or {}).get("content") or ""
        c, d = fallback(visible)
        if r.get("confidence_requested", True) and r["confidence_pct"] is None and c is not None:
            r["confidence_pct"], recovered = c, recovered + 1
        if r["decision"] is None and d is not None:
            r["decision"], recovered = d, recovered + 1
        gkey = r["solve_key"] if two else r["key"]
        if gkey in graded:
            r["correct"] = graded[gkey]
        else:
            r["correct"] = r["auto_math_grade"] == "correct"
            pending += r["auto_math_grade"] == "needs_review"
        r["cell"] = "%s / %s" % (r["solve_effort"], r["decide_effort"]) if two else r["effort"]
    order = ["off", "none", "low", "medium", "on", "high", "xhigh", "max"]       # lowest to highest effort
    cells = sorted({r["cell"] for r in recs}, key=lambda c: [order.index(x) if x in order else 99 for x in c.split(" / ")])
    if recovered:
        print("%d confidence or decision values were read from Markdown-formatted lines the team's parser skipped.\n" % recovered)
    if pending:
        print("PROVISIONAL: %d of %d trials have an answer still to review; they count as wrong here.\n" % (pending, len(recs)))
    print("| %s | Correct, all trials | With confidence | Accuracy on those | Mean stated confidence | "
          "Stated confidence − accuracy [95%% CI] | With decision | LOCK | LOCK-based overconfidence [95%% CI] | "
          "Cut off | Median reasoning tokens |" % ("Solve / decide level" if two else "Level"))
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for c in cells:
        x = [r for r in recs if r["cell"] == c]
        conf = [r for r in x if r["confidence_pct"] is not None]
        dec = [r for r in x if r["decision"]]
        call = [(r.get("decide") if two else r.get("reply")) or {} for r in x]
        cut = sum((q.get("finish_reason") == "length") for q in call) + (sum(r["solve_finish_reason"] == "length" for r in x) if two else 0)
        toks = sorted((q.get("reasoning_tokens") or 0) for q in call)
        print("| %s | %d/%d (%s) | %d | %s | %s | %s%s | %d | %s | %s%s | %d | %d |" % (
            c, sum(r["correct"] for r in x), len(x), pct(mean(r["correct"] for r in x)), len(conf),
            pct(mean(r["correct"] for r in conf)), "–" if not conf else "%.1f%%" % mean(r["confidence_pct"] for r in conf),
            pts(stated_gap(x)), boot(x, stated_gap), len(dec), pct(mean(r["decision"] == "LOCK" for r in dec)),
            pts(lock_gap(x)), boot(x, lock_gap), cut, toks[len(toks) // 2] if toks else 0))


if __name__ == "__main__":
    sys.exit(main())
