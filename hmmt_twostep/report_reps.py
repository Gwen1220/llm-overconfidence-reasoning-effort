#!/usr/bin/env python3
"""Report for the repeated-decide runs of the two-step HMMT 2 x 2 on GPT-6 Luna (run_cross.py --reps).

Each problem's turn-1 reply is fixed (from the same-effort run); the decide turn was sampled R times per cell, once
with the confidence question (variant conf) and once without it (noconf). Per problem and cell the R samples are
averaged first (LOCK rate, mean stated confidence), so each problem counts once; correctness comes from the solve.

  LOCK-implied over-confidence = 99 * LOCK rate + 0.5 - accuracy (points), as in docs/measurement.md.
  Paired effects: on the problems with a decision in both cells, bootstrap over problems (B = 2000, seed 0).

  python3 hmmt_twostep/report_reps.py > results/guan/hmmt-twostep/reps-report.md
"""
import json
import random
import statistics
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "hmmt_twostep"))
import compare  # noqa: E402

RES = ROOT / "results" / "guan" / "hmmt-twostep"
BASE = RES / "gpt-6-luna-api"
CELLS = ("low/low", "low/high", "high/low", "high/high")
B = 2000


def load(variant):
    """{cell: {problem: {"correct", "lock", "conf", "n", "locks"}}} from the latest record per key."""
    grades, unresolved = compare.twostep_rows(BASE)
    if unresolved:
        raise SystemExit("unresolved base grades: " + ", ".join(unresolved))
    latest = {}
    for line in (RES / f"gpt-6-luna-api-reps-{variant}" / "trials.jsonl").open(encoding="utf-8"):
        t = json.loads(line)
        latest[t["key"]] = t
    samples = defaultdict(list)
    errors = 0
    for t in latest.values():
        if t["error"] or not t["decision"]:
            errors += 1
            continue
        samples[(t["solve_effort"] + "/" + t["decide_effort"], t["id"])].append(t)
    out = defaultdict(dict)
    for (cell, pid), ts in samples.items():
        confs = [t["confidence_pct"] for t in ts if t["confidence_pct"] is not None]
        out[cell][pid] = {"correct": grades[f"{pid}|{cell.split('/')[0]}"]["correct"],
                          "lock": statistics.mean(t["decision"] == "LOCK" for t in ts),
                          "locks": [t["decision"] == "LOCK" for t in ts],
                          "conf": statistics.mean(confs) if confs else None, "n": len(ts)}
    return out, errors, len(latest)


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs)


def lock_oc(rs):
    return 99 * mean(r["lock"] for r in rs) + 0.5 - 100 * mean(r["correct"] for r in rs)


def lock_rate(rs):
    return 100 * mean(r["lock"] for r in rs)


def stated_oc(rs):
    return mean(r["conf"] for r in rs) - 100 * mean(r["correct"] for r in rs)


def paired(a, b, stat, need_conf=False):
    ok = (lambda r: r["conf"] is not None) if need_conf else (lambda r: True)
    ids = sorted(i for i in set(a) & set(b) if ok(a[i]) and ok(b[i]))
    lo, hi = stat([a[i] for i in ids]), stat([b[i] for i in ids])
    rng, vals = random.Random(0), []
    for _ in range(B):
        s = [rng.choice(ids) for _ in ids]
        vals.append(stat([b[i] for i in s]) - stat([a[i] for i in s]))
    vals.sort()
    return len(ids), lo, hi, hi - lo, vals[int(0.025 * B)], vals[int(0.975 * B) - 1]


def diff_in_diff(c, n, a, b):
    """(b - a without the question) - (b - a with it), on problems present in all four cells."""
    ids = sorted(set(c[a]) & set(c[b]) & set(n[a]) & set(n[b]))
    f = lambda s: (lock_oc([n[b][i] for i in s]) - lock_oc([n[a][i] for i in s])) - (
        lock_oc([c[b][i] for i in s]) - lock_oc([c[a][i] for i in s]))
    rng, vals = random.Random(0), []
    for _ in range(B):
        vals.append(f([rng.choice(ids) for _ in ids]))
    vals.sort()
    return len(ids), f(ids), vals[int(0.025 * B)], vals[int(0.975 * B) - 1]


def ci(est, lo, hi):
    return f"{est:+.1f} [{lo:+.1f}, {hi:+.1f}]".replace("-", "−")


def main():
    data = {}
    for v in ("conf", "noconf"):
        data[v], errors, total = load(v)
        reps = [r["n"] for cell in data[v].values() for r in cell.values()]
        print(f"- {v}: {total} decide samples, {errors} without a decision (left out); "
              f"samples per problem and cell: min {min(reps)}, max {max(reps)}")
    c, n = data["conf"], data["noconf"]

    print("\n### Cells (per-problem averages over the repeated decide samples)\n")
    print("| Question | solve/decide | Problems | Accuracy | LOCK rate | LOCK-implied OC | Stated conf − acc "
          "| LOCK rate on wrong answers | Problems where all samples agree |")
    print("|---|---|---:|---:|---:|---:|---:|---:|---:|")
    for v, name in (("conf", "asked"), ("noconf", "not asked")):
        for cell in CELLS:
            rs = list(data[v][cell].values())
            wrong = [r for r in rs if not r["correct"]]
            agree = mean(len(set(r["locks"])) == 1 for r in rs)
            stated = f"{stated_oc(rs):+.1f}" if v == "conf" else "—"
            print(f"| {name} | {cell} | {len(rs)} | {100 * mean(r['correct'] for r in rs):.1f}% "
                  f"| {lock_rate(rs):.1f}% | {lock_oc(rs):+.1f} | {stated} "
                  f"| {lock_rate(wrong):.1f}% (n={len(wrong)}) | {100 * agree:.0f}% |")

    print("\n### Paired effects of reasoning effort (95% CI)\n")
    print("| Question | Change | Problems | LOCK-implied OC | Δ LOCK-implied OC | Δ stated conf − acc |")
    print("|---|---|---:|---|---|---|")
    changes = (("decide low → high, after solve low", "low/low", "low/high"),
               ("decide low → high, after solve high", "high/low", "high/high"),
               ("solve low → high, decide low", "low/low", "high/low"),
               ("solve low → high, decide high", "low/high", "high/high"))
    for v, name in (("conf", "asked"), ("noconf", "not asked")):
        for label, a, b in changes:
            k, lo, hi, est, cl, ch = paired(data[v][a], data[v][b], lock_oc)
            stated = "—"
            if v == "conf":
                _, _, _, se, sl, sh = paired(data[v][a], data[v][b], stated_oc, need_conf=True)
                stated = ci(se, sl, sh)
            print(f"| {name} | {label} | {k} | {lo:+.1f} → {hi:+.1f} | **{ci(est, cl, ch)}** | {stated} |")

    print("\n### Asking for confidence: not asked minus asked, same problems and cell (95% CI)\n")
    print("| solve/decide | Problems | LOCK rate asked → not asked | Δ LOCK rate (points) | LOCK-implied OC asked → not asked "
          "| Δ LOCK-implied OC |")
    print("|---|---:|---|---|---|---|")
    for cell in CELLS:
        k, lo, hi, est, cl, ch = paired(c[cell], n[cell], lock_rate)
        _, olo, ohi, oest, ocl, och = paired(c[cell], n[cell], lock_oc)
        print(f"| {cell} | {k} | {lo:.1f}% → {hi:.1f}% | {ci(est, cl, ch)} | {olo:+.1f} → {ohi:+.1f} "
              f"| **{ci(oest, ocl, och)}** |")

    print("\n### Does asking change the effect of reasoning? (effect not asked − effect asked, LOCK-implied OC, 95% CI)\n")
    print("| Change | Problems | Difference |")
    print("|---|---:|---|")
    for label, a, b in changes:
        k, est, cl, ch = diff_in_diff(c, n, a, b)
        print(f"| {label} | {k} | {ci(est, cl, ch)} |")

    # Agreement of the earlier single-sample run with the majority of the repeated samples.
    single = {}
    for line in (BASE / "trials.jsonl").open(encoding="utf-8"):
        t = json.loads(line)
        if t["effort"] in ("low", "high") and not t["error"]:
            single[(f"{t['effort']}/{t['effort']}", t["id"])] = t["decision"]
    for line in (RES / "gpt-6-luna-api-cross" / "trials.jsonl").open(encoding="utf-8"):
        t = json.loads(line)
        if not t["error"]:
            single[(f"{t['solve_effort']}/{t['decide_effort']}", t["id"])] = t["decision"]
    same = [(d == "LOCK") == (c[cell][pid]["lock"] > 0.5) for (cell, pid), d in single.items()
            if pid in c[cell] and c[cell][pid]["lock"] != 0.5]
    print(f"\nEarlier single-sample decisions (12-09 and 12-10 runs) that match the majority of the 5 new samples: "
          f"{sum(same)}/{len(same)} ({100 * mean(same):.0f}%).")


if __name__ == "__main__":
    main()
