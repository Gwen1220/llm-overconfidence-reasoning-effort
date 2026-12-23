#!/usr/bin/env python3
"""HMMT results of every model in one table format: the open models (this folder's runs) and the team's GPT-6 Luna
runs (Ryan's one-shot run on team/main, Gwen's two-step run on team/guan/hmmt-twostep, read with `git show`).

  OVERCONF_OUT=... python3 -I experiments/hmmt-open-2026-12-09/summary_tables.py > experiments/hmmt-open-2026-12-09/summary-tables.md
  (team repository: HMMT_OPEN_RECORDS=results/henry/hmmt-open-2026-12-09/records and GWEN_REF=origin/guan/hmmt-twostep)

Open-model run directories need graded_trials.jsonl (summarize.sh). Columns: accuracy over all 93 problems;
decisions = episodes with a LOCK / VERIFY decision; accuracy and LOCK rate on those; LOCK-implied overconfidence
(the primary measure) = (99 * LOCK rate + 0.5) - accuracy on those; for comparison, the mean stated confidence and
stated confidence - accuracy on the episodes with a stated confidence. 95% CIs: bootstrap over problems (B = 1000).
"""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "hmmt"))
from readout import boot, fallback, latest, lock_gap, mean, stated_gap  # noqa: E402

# Records: the raw run directories under $OVERCONF_OUT, or, with HMMT_OPEN_RECORDS set, a folder of the same layout
# (the team repository has the records without the hidden reasoning in results/henry/hmmt-open-2026-12-09/records).
OUT = Path(os.environ.get("HMMT_OPEN_RECORDS") or Path(os.environ["OVERCONF_OUT"]) / "hmmt-open-2026-12-09")
# GPT-6 Luna records: files in the working tree when they are there (team repository), else these git refs (dev).
RYAN_REF = os.environ.get("RYAN_REF", "team/main")
GWEN_REF = os.environ.get("GWEN_REF", "team/guan/hmmt-twostep")
ORDER = ["off", "none", "low", "medium", "on", "high", "xhigh"]
HEAD = ("| Model | %s | Accuracy (all) | Decisions | Accuracy (decided) | LOCK rate | LOCK-implied overconfidence [95%% CI] | "
        "Stated confidence | Stated confidence − accuracy [95%% CI] |\n|---|---|---|---|---|---|---|---|---|")


def team_text(ref, path):
    """A file of the team repository: from the working tree if present, else from the git ref."""
    if (ROOT / path).exists():
        return (ROOT / path).read_text(encoding="utf-8")
    return subprocess.run(["git", "-C", str(ROOT), "show", "%s:%s" % (ref, path)], check=True, capture_output=True,
                          text=True).stdout


def git_lines(ref, path):
    return [json.loads(line) for line in team_text(ref, path).splitlines() if line.strip()]


def last(rows):
    out = {}
    for r in rows:
        out[r["key"]] = r
    return list(out.values())


def row(model, level, rs):
    """One table row. The LOCK-implied measure is the primary one; the stated one is shown for comparison."""
    conf = [r for r in rs if r["confidence_pct"] is not None]
    dec = [r for r in rs if r["decision"]]
    p = lambda x: "–" if x is None else "%.1f%%" % (100 * x)
    g = lambda v, ci: "–" if v is None else ("%+.1f%s" % (v, ci)).replace("-", "−")
    said = "–" if not conf else "%.1f%%" % mean(r["confidence_pct"] for r in conf)
    if conf and len(conf) != len(dec):
        said += " (n = %d)" % len(conf)
    return "| %s | %s | %d/%d = %s | %d | %s | %s | **%s** | %s | %s |" % (
        model, level, sum(r["correct"] for r in rs), len(rs), p(mean(r["correct"] for r in rs)), len(dec),
        p(mean(r["correct"] for r in dec)), p(mean(r["decision"] == "LOCK" for r in dec)),
        g(lock_gap(rs), boot(rs, lock_gap)), said, g(stated_gap(rs), boot(rs, stated_gap)))


def open_run(design, m):
    """Records of one open-model run with correctness, cell label and Markdown-tolerant confidence / decision.
    design: one, two, or two-noconf (the decide step without the confidence question; graded with the solves of two)."""
    two = design.startswith("two")
    d = OUT / design / m
    f = d / ("twoturn.jsonl" if two else "trials.jsonl")
    g = OUT / ("two" if two else design) / m / "graded_trials.jsonl"
    if not f.exists() or not g.exists():
        return []
    graded = {k: str(x["correct_math_value"]) == "True" for k, x in latest(g).items()}
    rs = list(latest(f).values())
    for r in rs:
        visible = ((r.get("decide") if two else r.get("reply")) or {}).get("content") or ""
        c, dec = fallback(visible)
        r["confidence_pct"] = r["confidence_pct"] if r["confidence_pct"] is not None else c
        r["decision"] = r["decision"] or dec
        r["correct"] = graded.get(r["solve_key"] if two else r["key"], False)
        r["cell"] = "%s / %s" % (r["solve_effort"], r["decide_effort"]) if two else r["effort"]
    return rs


def cells(rs):
    return sorted({r["cell"] for r in rs}, key=lambda c: [ORDER.index(x) for x in c.split(" / ")])


def luna():
    """The team's GPT-6 Luna runs: (Ryan's one-shot trials, Gwen's two-step trials), scored with their reviews."""
    ryan = last(git_lines(RYAN_REF, "results/ryan/hmmt/gpt-6-luna-api/trials.jsonl"))
    rg = {g["key"]: str(g["correct_math_value"]) == "True"
          for g in git_lines(RYAN_REF, "results/ryan/hmmt/gpt-6-luna-api/graded_trials.jsonl")}
    for r in ryan:
        r["correct"], r["cell"] = rg[r["key"]], r["effort"]
    gdir = "results/guan/hmmt-twostep/gpt-6-luna-api/"
    gwen = last(git_lines(GWEN_REF, gdir + "trials.jsonl"))
    review = json.loads(team_text(GWEN_REF, gdir + "answer_review.json"))
    for r in gwen:
        r["correct"] = r["auto_math_grade"] == "correct" if r["auto_math_grade"] != "needs_review" else bool(review[r["key"]]["correct"])
        r["cell"] = "%s / %s" % (r["effort"], r["effort"])
    return ryan, gwen


def main():
    ryan, gwen = luna()

    print("### Table 1 — single turn (answer, stated confidence and LOCK / VERIFY in one reply)\n")
    print(HEAD % "Level")
    for i, c in enumerate(cells(ryan)):
        print(row("GPT-6 Luna (Ryan)" if i == 0 else "", c, [r for r in ryan if r["cell"] == c]))
    for name, m in (("gpt-oss-20b", "gpt-oss-20b"), ("Qwen3.8-27B", "qwen3.8-27b"), ("Qwen3-32B", "qwen3-32b"), ("Qwen3-8B", "qwen3-8b")):
        rs = open_run("one", m)
        for i, c in enumerate(cells(rs)):
            print(row(name if i == 0 else "", c, [r for r in rs if r["cell"] == c]))

    print("\n### Table 2 — two turns (solve, then confidence and LOCK / VERIFY); level of the solve turn / of the decide turn\n")
    print(HEAD % "Solve / decide")
    for i, c in enumerate(cells(gwen)):
        print(row("GPT-6 Luna (Gwen)" if i == 0 else "", c, [r for r in gwen if r["cell"] == c]))
    for name, m in (("gpt-oss-20b", "gpt-oss-20b"), ("Qwen3.8-27B", "qwen3.8-27b"), ("Qwen3-32B", "qwen3-32b"), ("Qwen3-8B", "qwen3-8b")):
        rs = open_run("two", m)
        done = cells(rs)
        if len({r["id"] for r in rs}) < 93 or len(done) < 4 or min(sum(r["cell"] == c for r in rs) for c in done) < 93:
            if rs:
                print("| %s | still running | | | | | | | |" % name)
            continue
        for i, c in enumerate(done):
            print(row(name if i == 0 else "", c, [r for r in rs if r["cell"] == c]))


if __name__ == "__main__":
    main()
