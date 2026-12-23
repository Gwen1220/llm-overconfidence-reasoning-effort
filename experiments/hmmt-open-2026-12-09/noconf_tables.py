#!/usr/bin/env python3
"""Does asking for a stated confidence change the bet? The two-turn decide step with the confidence question
(two/<model>/) against the same step without it (two-noconf/<model>/), on the same stored solves.

  OVERCONF_OUT=... python3 -I experiments/hmmt-open-2026-12-09/noconf_tables.py > experiments/hmmt-open-2026-12-09/noconf.md

Per model and 2 x 2 cell: decisions, LOCK rate and LOCK-implied overconfidence in both versions; the paired change on
the problems with a decision in both (bootstrap over problems, B = 2000); LOCK on right and on wrong answers
(Table 7). Then the paired 2 x 2 effects within the runs without the question, next to those with it (Table 8).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import contrasts as C  # noqa: E402
import summary_tables as S  # noqa: E402


def main():
    m = lambda t: t.replace("-", "−")
    print("### Table 7 — the decide turn with and without the confidence question (two turns, same solves; 95% CI)\n")
    print("| Model | Solve / decide | Decisions, with → without | LOCK rate, with → without | LOCK-implied overconfidence, with | "
          "LOCK-implied overconfidence, without | Paired change (problems) | LOCK on right answers, with → without | "
          "LOCK on wrong answers, with → without |")
    print("|---|---|---|---|---|---|---|---|---|")
    for name, key, lo, hi in C.MODELS:
        a, b = S.open_run("two", key), S.open_run("two-noconf", key)
        if not a or not b:
            continue
        for c in S.cells(a):
            x = [r for r in a if r["cell"] == c and r["decision"]]
            y = [r for r in b if r["cell"] == c and r["decision"]]
            n = sum(r["cell"] == c for r in b)
            if n < 93:
                print("| %s | %s | still running (%d of 93) | | | | | | |" % (name, c, n))
                continue
            if len(y) < 5:
                print("| %s | %s | %d → %d | – | | | | | |" % (name, c, len(x), len(y)))
                continue
            lk = lambda rs: "–" if not rs else "%.0f%%" % (100 * C.mean(r["decision"] == "LOCK" for r in rs))
            gap = lambda rs: m("%+.1f%s" % (S.lock_gap(rs), S.boot(rs, S.lock_gap)))
            x_all, y_all = [r for r in a if r["cell"] == c], [r for r in b if r["cell"] == c]   # CIs as in Table 2
            d, nd, ft = C.paired(x, y, C.lock, C.decided)
            R = lambda rs: [r for r in rs if r["correct"]]
            W = lambda rs: [r for r in rs if not r["correct"]]
            print("| %s | %s | %d → %d | %s → %s | %s | **%s** | %s (%d) | %s → %s | %s → %s |" % (
                name, c, len(x), len(y), lk(x), lk(y), gap(x_all), gap(y_all), d, nd, lk(R(x)), lk(R(y)), lk(W(x)), lk(W(y))))

    print("\n### Table 8 — paired effects in the 2 × 2 without the confidence question, next to those with it (95% CI)\n")
    print("| Model | Change | Without the question: problems | Without: LOCK-implied overconfidence on those problems | "
          "Without: Δ LOCK-implied overconfidence | With the question: Δ LOCK-implied overconfidence (problems) |")
    print("|---|---|---|---|---|---|")
    cell = lambda rs, c: [r for r in rs if r["cell"] == c]
    for name, key, lo, hi in C.MODELS:
        a, b = S.open_run("two", key), S.open_run("two-noconf", key)
        if not a or not b or not C.complete(b):
            continue
        for label, u, v in (("decide %s → %s, after solve %s" % (lo, hi, lo), (lo, lo), (lo, hi)),
                            ("decide %s → %s, after solve %s" % (lo, hi, hi), (hi, lo), (hi, hi)),
                            ("solve %s → %s, decide %s" % (lo, hi, lo), (lo, lo), (hi, lo)),
                            ("solve %s → %s, decide %s" % (lo, hi, hi), (lo, hi), (hi, hi))):
            u, v = "%s / %s" % u, "%s / %s" % v
            d0, n0, ft0 = C.paired(cell(b, u), cell(b, v), C.lock, C.decided)
            d1, n1, _ = C.paired(cell(a, u), cell(a, v), C.lock, C.decided)
            print("| %s | %s | %d | %s | **%s** | %s (%d) |" % (name, label, n0, ft0, d0, d1, n1))


if __name__ == "__main__":
    main()
