#!/usr/bin/env python3
"""The bet with accuracy held at zero: LOCK rate on the problems a model gets wrong at both compared levels.

  OVERCONF_OUT=... python3 -I experiments/hmmt-open-2026-12-09/always_wrong.py > experiments/hmmt-open-2026-12-09/always-wrong.md

On these problems the LOCK-implied overconfidence is 99 x LOCK rate + 0.5 in every cell, so a change between levels
is a change of the bet alone. The subset is chosen after the fact (wrong at both levels), per model. Paired on
problems with a decision in both cells; 95% CI by bootstrap over problems (B = 2000); fewer than 8 problems: not shown.
"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import contrasts as C  # noqa: E402
import summary_tables as S  # noqa: E402

B = 2000
lockrate = lambda rs: 100 * C.mean(r["decision"] == "LOCK" for r in rs)
cell = lambda rs, c: [r for r in rs if r["cell"] == c]


def paired(a, b, ids):
    a = {r["id"]: r for r in a if r["decision"] and r["id"] in ids}
    b = {r["id"]: r for r in b if r["decision"] and r["id"] in ids}
    k = sorted(set(a) & set(b))
    if len(k) < 8:
        return "%d | too few | –" % len(k)
    lo, hi = lockrate([a[i] for i in k]), lockrate([b[i] for i in k])
    rng, v = random.Random(0), []
    for _ in range(B):
        s = [rng.choice(k) for _ in k]
        v.append(lockrate([b[i] for i in s]) - lockrate([a[i] for i in s]))
    v.sort()
    return ("%d | %.0f%% → %.0f%% | %+.1f [%+.1f, %+.1f]" % (len(k), lo, hi, hi - lo, v[int(.025 * B)], v[int(.975 * B) - 1])).replace("-", "−")


def main():
    print("### Table 5 — accuracy held at zero, two turns: LOCK rate on the problems wrong at both solve levels (95% CI)\n")
    print("| Model | Wrong at both solve levels (of 93) | Change | Problems with a decision in both cells | LOCK rate | Change in LOCK rate, points [95% CI] |")
    print("|---|---|---|---|---|---|")
    for name, m, lo, hi in C.MODELS:
        rs = S.open_run("two", m)
        if not rs or not C.complete(rs):
            continue
        right = {}
        for r in rs:
            right.setdefault(r["id"], {})[r["solve_effort"]] = r["correct"]
        W = {i for i, d in right.items() if not d.get(lo) and not d.get(hi)}
        rows = [("solve %s → %s, decide %s" % (lo, hi, d), "%s / %s" % (lo, d), "%s / %s" % (hi, d)) for d in (lo, hi)]
        rows += [("decide %s → %s, after solve %s" % (lo, hi, s), "%s / %s" % (s, lo), "%s / %s" % (s, hi)) for s in (lo, hi)]
        for label, a, b in rows:
            print("| %s | %d | %s | %s |" % (name, len(W), label, paired(cell(rs, a), cell(rs, b), W)))

    print("\n### Table 6 — accuracy held at zero, single turn (and GPT-6 Luna in two turns): LOCK rate on the problems wrong at both compared levels (95% CI)\n")
    print("| Model, format | Levels compared | Wrong at both (of 93) | Problems with a decision at both | LOCK rate | Change in LOCK rate, points [95% CI] |")
    print("|---|---|---|---|---|---|")
    ryan, gwen = S.luna()
    runs = [("GPT-6 Luna, single turn", ryan, [("none", "low"), ("low", "high")], lambda e: e),
            ("GPT-6 Luna, two turns", gwen, [("none", "low"), ("low", "high")], lambda e: "%s / %s" % (e, e))]
    for name, m, lo, hi in C.MODELS:
        one = S.open_run("one", m)
        lv = S.cells(one)
        if lv:
            runs.append((name + ", single turn", one, ([(lv[0], lv[1])] if len(lv) == 3 else []) + [(lv[0], lv[-1])], lambda e: e))
    for name, rs, pairs, lab in runs:
        for a, b in pairs:
            A, Bc = cell(rs, lab(a)), cell(rs, lab(b))
            W = {r["id"] for r in A if not r["correct"]} & {r["id"] for r in Bc if not r["correct"]}
            print("| %s | %s → %s | %d | %s |" % (name, a, b, len(W), paired(A, Bc, W)))


if __name__ == "__main__":
    main()
