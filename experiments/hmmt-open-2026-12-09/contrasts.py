#!/usr/bin/env python3
"""Contrasts for the HMMT runs. The LOCK-implied measure is the primary one; stated confidence is for comparison.

  OVERCONF_OUT=... python3 -I experiments/hmmt-open-2026-12-09/contrasts.py > experiments/hmmt-open-2026-12-09/contrasts.md

Needs graded_trials.jsonl in every open-model run directory (summarize.sh) and the team's GPT-6 Luna records in git
(summary_tables.luna). Tables:
  3. paired effects in the two-turn 2 x 2: reasoning in the decide turn at a fixed solve level, and in the solve turn
     at a fixed decide level, on the problems with a decision in both cells (bootstrap over problems, B = 2000);
  4. two turns minus single turn at the same level, on the same problems;
  and a diagnostic that is not in the team doc: LOCK rate on right and on wrong answers per two-turn cell, the stated
  confidence on each, and how often the bet follows the model's own stated confidence (LOCK iff confidence > T; a
  tie counts as following).
"""
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "hmmt"))
sys.path.insert(0, str(Path(__file__).parent))
import study  # noqa: E402
import summary_tables as S  # noqa: E402

B = 2000
OFFER = {p.id: p.offer for p in study.load_problems()}
MODELS = (("gpt-oss-20b", "gpt-oss-20b", "low", "high"), ("Qwen3.8-27B", "qwen3.8-27b", "low", "xhigh"),
          ("Qwen3-32B", "qwen3-32b", "off", "on"), ("Qwen3-8B", "qwen3-8b", "off", "on"))
decided = lambda r: bool(r["decision"])
said = lambda r: r["confidence_pct"] is not None


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else None


def lock(rs):
    return 99 * mean(r["decision"] == "LOCK" for r in rs) + 0.5 - 100 * mean(r["correct"] for r in rs)


def stated(rs):
    return mean(r["confidence_pct"] for r in rs) - 100 * mean(r["correct"] for r in rs)


def paired(a, b, stat, has):
    """stat(b) - stat(a) on the problems that pass `has` in both cells, with a bootstrap CI over problems."""
    a, b = {r["id"]: r for r in a if has(r)}, {r["id"]: r for r in b if has(r)}
    ids = sorted(set(a) & set(b))
    if len(ids) < 5:
        return "–", len(ids), "–"
    lo, hi = stat([a[i] for i in ids]), stat([b[i] for i in ids])
    est = hi - lo
    rng, vals = random.Random(0), []
    for _ in range(B):
        s = [rng.choice(ids) for _ in ids]
        vals.append(stat([b[i] for i in s]) - stat([a[i] for i in s]))
    vals.sort()
    m = lambda t: t.replace("-", "−")
    return (m("%+.1f [%+.1f, %+.1f]" % (est, vals[int(0.025 * B)], vals[int(0.975 * B) - 1])), len(ids),
            m("%+.1f → %+.1f" % (lo, hi)))


def effect(a, b):
    """Table cells for b - a: problems, the LOCK-implied values of both cells on those problems, the LOCK-implied
    effect, the stated effect (with its n if it differs)."""
    k, nk, ft = paired(a, b, lock, decided)
    s, ns, _ = paired(a, b, stated, said)
    return "%d | %s | **%s** | %s%s" % (nk, ft, k, s, "" if ns == nk else " (%d)" % ns)


def complete(rs):
    cells = S.cells(rs)
    return len(cells) == 4 and min(sum(r["cell"] == c for r in rs) for c in cells) >= 93


def main():
    ryan, gwen = S.luna()
    one = {name: S.open_run("one", m) for name, m, lo, hi in MODELS}
    two = {name: S.open_run("two", m) for name, m, lo, hi in MODELS}
    two = {name: rs for name, rs in two.items() if rs and complete(rs)}
    cell = lambda rs, c: [r for r in rs if r["cell"] == c]

    print("### Table 3 — paired effects in the two-turn 2 × 2 (problems with a decision in both cells; 95% CI)\n")
    print("| Model | Change | Problems | LOCK-implied overconfidence on those problems | Δ LOCK-implied overconfidence | Δ stated confidence − accuracy |")
    print("|---|---|---|---|---|---|")
    for name, m, lo, hi in MODELS:
        if name not in two:
            continue
        rs = two[name]
        for label, a, b in (("decide %s → %s, after solve %s" % (lo, hi, lo), (lo, lo), (lo, hi)),
                            ("decide %s → %s, after solve %s" % (lo, hi, hi), (hi, lo), (hi, hi)),
                            ("solve %s → %s, decide %s" % (lo, hi, lo), (lo, lo), (hi, lo)),
                            ("solve %s → %s, decide %s" % (lo, hi, hi), (lo, hi), (hi, hi))):
            print("| %s | %s | %s |" % (name, label, effect(cell(rs, "%s / %s" % a), cell(rs, "%s / %s" % b))))

    print("\n### Diagnostic (not in the team doc) — LOCK rate on right and on wrong answers, two turns (episodes with a decision)\n")
    print("| Model | Solve / decide | LOCK on right answers (n) | LOCK on wrong answers (n) | Difference | "
          "Stated confidence on right / wrong | Bet follows own stated confidence |")
    print("|---|---|---|---|---|---|---|")
    for name, rs in [("GPT-6 Luna (Gwen)", gwen)] + [(n, two[n]) for n, _, _, _ in MODELS if n in two]:
        for c in S.cells(rs):
            x = [r for r in cell(rs, c) if decided(r)]
            R, W = [r for r in x if r["correct"]], [r for r in x if not r["correct"]]
            lk = lambda xs: None if not xs else 100 * mean(r["decision"] == "LOCK" for r in xs)
            f = lambda v, xs: "–" if v is None else "%.0f%% (%d)" % (v, len(xs))
            cf = lambda xs: "–" if not [r for r in xs if said(r)] else "%.0f%%" % mean(r["confidence_pct"] for r in xs if said(r))
            both = [r for r in x if said(r)]
            follow = sum(r["confidence_pct"] == OFFER[r["id"]] or (r["confidence_pct"] > OFFER[r["id"]]) == (r["decision"] == "LOCK") for r in both)
            diff = "–" if lk(R) is None or lk(W) is None else ("%+.0f" % (lk(R) - lk(W))).replace("-", "−")
            print("| %s | %s | %s | %s | %s | %s / %s | %d/%d = %.0f%% |" % (
                name, c, f(lk(R), R), f(lk(W), W), diff, cf(R), cf(W), follow, len(both), 100 * follow / len(both)))

    print("\n### Table 4 — two turns minus single turn, same level in both turns, same problems (95% CI)\n")
    print("| Model | Level | Problems | LOCK-implied overconfidence on those problems, single → two | Δ LOCK-implied overconfidence | Δ stated confidence − accuracy |")
    print("|---|---|---|---|---|---|")
    runs = [("GPT-6 Luna (Ryan, Gwen)", ryan, gwen, ("none", "low", "high"))]
    runs += [(name, one[name], two[name], (lo, hi)) for name, m, lo, hi in MODELS if name in two and one[name]]
    for name, a, b, levels in runs:
        for e in levels:
            print("| %s | %s | %s |" % (name, e, effect(cell(a, e), cell(b, "%s / %s" % (e, e)))))


if __name__ == "__main__":
    main()
