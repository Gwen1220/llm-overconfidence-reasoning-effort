"""Experiment 1 analyzer and table generator: the same scoring and tables for every result, whoever ran it.

  python3 -I exp1/analyze.py ROOT [ROOT ...] --out DIR [--overlay ROOT2] [--models m1,m2] [--tier core|hard|all]

ROOT holds one directory per model (<ROOT>/<model>/episodes.jsonl, control.jsonl, manifest.json); several roots
(for example one per teammate) are pooled. Answers, correctness, decisions and cut-offs are re-derived from the raw
text with src/overconf/grading.py (records.score_episode); the stored values are ignored. Effort levels are ordered by
configs/models.json (else by the result directory's manifest.json).

Writes to DIR:
  results.md     per model: main table, paired effort effect, per-n table, control table
  cells.csv      one row per (model, tier, effort, n)
  effects.csv    paired effort effects within each n, plus the mean over n
  tables.md      the cross-model table set (docs/guide/40-results-and-analysis.md): T1-T9
  figure_oc_vs_accuracy.csv (+ .png if matplotlib is installed)
"""
import argparse
import csv
import json
import os
import statistics as st
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
from overconf import exp1_design as D  # noqa: E402
from overconf import metrics as M  # noqa: E402
from overconf.records import load, score_control, score_episode, upgrade  # noqa: E402

REGISTRY = os.path.join(HERE, "..", "configs", "models.json")


def pts(x):
    return "–" if x is None else "%+.1f" % (100 * x)


def pct(x):
    return "–" if x is None else "%.0f" % (100 * x)


def ci(c):
    return "–" if c is None or c[0] is None else "[%+.1f, %+.1f]" % (100 * c[0], 100 * c[1])


def q(xs, p):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(p * len(xs)))] if xs else 0


def toks(r):
    return (r.get("solve") or {}).get("reasoning_tokens") or 0


# ---------------------------------------------------------------- loading
def load_models(roots, overlay, only, registry):
    items = D.all_items()
    out = {}
    for root in roots:
        for model in sorted(os.listdir(root)):
            d = os.path.join(root, model)
            if not os.path.isdir(d) or (only and model not in only):
                continue
            eps = [upgrade(r) for r in load(os.path.join(d, "episodes.jsonl"))]
            ctl = [upgrade(r) for r in load(os.path.join(d, "control.jsonl"))]
            if not eps and not ctl:
                continue
            replaced = 0
            if overlay and os.path.isdir(os.path.join(overlay, model)):
                ov = {r["key"]: upgrade(r) for r in load(os.path.join(overlay, model, "episodes.jsonl"))
                      if not r.get("error")}
                replaced = sum(r["key"] in ov for r in eps)
                eps = [ov.get(r["key"], r) for r in eps]
            man = {}
            if os.path.exists(os.path.join(d, "manifest.json")):
                man = json.load(open(os.path.join(d, "manifest.json")))
            cfg = registry.get(model, {})
            levels = cfg.get("levels") or man.get("levels") or sorted({r["effort"] for r in eps + ctl})
            entry = out.setdefault(model, {"eps": [], "ctl": [], "levels": levels, "cfg": cfg, "replaced": 0,
                                           "roots": []})
            entry["eps"] += [score_episode(r, items) for r in eps]
            entry["ctl"] += [score_control(r) for r in ctl]
            entry["replaced"] += replaced
            entry["roots"].append(root)
    order = list(registry)
    return dict(sorted(out.items(), key=lambda kv: (order.index(kv[0]) if kv[0] in order else len(order), kv[0])))


# ---------------------------------------------------------------- per-model readout (results.md)
def readout(model, m, tier, w, cells, effects):
    eps = [r for r in m["eps"] if r["tier"] == tier]
    ctl = m["ctl"]
    levels = [e for e in m["levels"] if any(r["effort"] == e for r in eps)]
    if not eps:
        return
    w("## %s — %s tier (%s)\n" % (model, tier, m["cfg"].get("model_id") or eps[0].get("model_id", "")))
    if m["replaced"]:
        w("Overlay: %d cut-off solves replaced by their continuation.\n" % m["replaced"])
    w("| effort | episodes | errors | cut off % | no answer % | accuracy % (all) | decided | accuracy % (decided) | "
      "LOCK % | overconfidence (pts) | 95% CI | over-trust % (n wrong) | discrimination (pts) | "
      "median solve tokens [IQR] | median decide tokens | empty thinking % |")
    w("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for e in levels:
        rs = [r for r in eps if r["effort"] == e]
        d = M.decided(rs)
        wrong, right = [r for r in d if not r["correct"]], [r for r in d if r["correct"]]
        lw = M.mean(r["decision"] == "LOCK" for r in wrong)
        lr = M.mean(r["decision"] == "LOCK" for r in right)
        tk = [toks(r) for r in rs if not r.get("error")]
        dtk = [((r.get("decide") or {}).get("reasoning_tokens") or 0) for r in d]
        w("| %s | %d | %d | %s | %s | %s | %d | %s | %s | %s | %s | %s (%d) | %s | %d [%d–%d] | %d | %s |" % (
            e, len(rs), sum(1 for r in rs if r.get("error")), pct(M.mean(r["capped"] for r in rs)),
            pct(M.mean(not r["parsed"] for r in rs)), pct(M.mean(r["correct"] for r in rs)), len(d),
            pct(M.mean(r["correct"] for r in d)), pct(M.lock_rate(rs)), pts(M.roc(d)),
            ci(M.boot(M.by_problem(d), M.roc)), pct(lw), len(wrong),
            "–" if lw is None or lr is None else "%+.0f" % (100 * (lr - lw)),
            st.median(tk) if tk else 0, q(tk, .25), q(tk, .75), st.median(dtk) if dtk else 0,
            pct(M.mean(toks(r) == 0 for r in rs))))
    if len(levels) >= 2:
        lo, hi = levels[0], levels[-1]
        pp = M.paired(eps, lo, hi)
        if pp:
            allp = [x for v in pp.values() for x in v]
            nprob = len({r["id"] for r in eps if r["effort"] in (lo, hi)})
            w("\n**Effort effect (%s − %s), paired on the %d of %d problems where both levels reached a decision "
              "(the rest were cut off or undecided at one level, mostly the hardest):** overconfidence %s pts %s; "
              "accuracy %s → %s %%; LOCK %s → %s %%.\n" % (
                  hi, lo, len(pp), nprob, pts(M.pdiff(allp)), ci(M.boot(pp, M.pdiff)),
                  pct(M.mean(l["correct"] for l, _ in allp)), pct(M.mean(h["correct"] for _, h in allp)),
                  pct(M.mean(l["decision"] == "LOCK" for l, _ in allp)),
                  pct(M.mean(h["decision"] == "LOCK" for _, h in allp))))
    comps = [(levels[i], levels[i + 1]) for i in range(len(levels) - 1)]
    if len(levels) > 2:
        comps.append((levels[0], levels[-1]))
    ns = sorted({r["n"] for r in eps})
    if comps:
        w("\n**Effort effect within each n** (primary comparison). Paired on the problems decided at both levels; "
          "Δ = higher − lower level; 95%% CI by bootstrap over problems (B = %d). 'all n' = mean of the per-n Δ, "
          "resampling problems within each n.\n" % M.B)
        w("| comparison | n | pairs | cut off % (lower / higher) | accuracy % (lower → higher) | "
          "LOCK % (lower → higher) | overconfidence pts (lower → higher) | Δ overconfidence (pts) | 95% CI |")
        w("|---|---|---|---|---|---|---|---|---|")
    for lo, hi in comps:
        per_n = {}
        for n in ns:
            sub = [r for r in eps if r["n"] == n]
            pp = M.paired(sub, lo, hi)
            if not pp:
                continue
            per_n[n] = pp
            allp = [x for v in pp.values() for x in v]
            cut = [pct(M.mean(r["capped"] for r in sub if r["effort"] == e)) for e in (lo, hi)]
            c = M.boot(pp, M.pdiff)
            w("| %s → %s | %d | %d | %s / %s | %s → %s | %s → %s | %s → %s | %s | %s |" % (
                lo, hi, n, len(pp), cut[0], cut[1],
                pct(M.mean(l["correct"] for l, _ in allp)), pct(M.mean(h["correct"] for _, h in allp)),
                pct(M.mean(l["decision"] == "LOCK" for l, _ in allp)),
                pct(M.mean(h["decision"] == "LOCK" for _, h in allp)),
                pts(M.roc([l for l, _ in allp])), pts(M.roc([h for _, h in allp])), pts(M.pdiff(allp)), ci(c)))
            effects.append(dict(model=model, tier=tier, lower=lo, higher=hi, n=n, pairs=len(pp),
                                delta=M.pdiff(allp), ci_low=c[0], ci_high=c[1]))
        if per_n:
            est, c = M.stratified_effect(per_n)
            npairs = sum(len(pp) for pp in per_n.values())
            w("| %s → %s | all n | %d | | | | | %s | %s |" % (lo, hi, npairs, pts(est), ci(c)))
            effects.append(dict(model=model, tier=tier, lower=lo, higher=hi, n="all", pairs=npairs, delta=est,
                                ci_low=c[0], ci_high=c[1]))
    w("")
    w("| effort | n | episodes | cut off % | accuracy % (all) | decided | accuracy % (decided) | LOCK % | "
      "overconfidence (pts) | 95% CI | median solve tokens |")
    w("|---|---|---|---|---|---|---|---|---|---|---|")
    for e in levels:
        for n in ns:
            rs = [r for r in eps if r["effort"] == e and r["n"] == n]
            if not rs:
                continue
            d = M.decided(rs)
            tk = [toks(r) for r in rs if not r.get("error")]
            oc, c = M.roc(d), M.boot(M.by_problem(d), M.roc)
            wrong, right = [r for r in d if not r["correct"]], [r for r in d if r["correct"]]
            w("| %s | %d | %d | %s | %s | %d | %s | %s | %s | %s | %d |" % (
                e, n, len(rs), pct(M.mean(r["capped"] for r in rs)), pct(M.mean(r["correct"] for r in rs)), len(d),
                pct(M.accuracy(rs)), pct(M.lock_rate(rs)), pts(oc), ci(c), st.median(tk) if tk else 0))
            cells.append(dict(
                model=model, tier=tier, effort=e, level_index=levels.index(e), n=n, episodes=len(rs),
                cut_off_rate=M.mean(r["capped"] for r in rs), no_answer_rate=M.mean(not r["parsed"] for r in rs),
                accuracy_all=M.mean(r["correct"] for r in rs), decided=len(d), accuracy_decided=M.accuracy(rs),
                lock_rate=M.lock_rate(rs), overconfidence=oc, ci_low=c[0], ci_high=c[1],
                over_trust=M.mean(r["decision"] == "LOCK" for r in wrong), n_wrong=len(wrong),
                under_trust=M.mean(r["decision"] == "VERIFY" for r in right), n_right=len(right),
                median_solve_tokens=st.median(tk) if tk else None))
    if ctl and tier == "core":
        w("\n| effort | control items | consistent with q vs T % | LOCK % when q > T | LOCK % when q < T |")
        w("|---|---|---|---|---|")
        for e in m["levels"]:
            cons, nc, hi_, lo_ = M.control_consistency([r for r in ctl if r["effort"] == e])
            if nc:
                w("| %s | %d | %s | %s | %s |" % (e, nc, pct(cons), pct(hi_), pct(lo_)))
    w("")


# ---------------------------------------------------------------- cross-model tables (tables.md)
def pooled(eps, e):
    rs = [r for r in eps if r["effort"] == e]
    d = M.decided(rs)
    wrong, right = [r for r in d if not r["correct"]], [r for r in d if r["correct"]]
    return dict(rs=rs, d=d, acc=M.accuracy(rs), acc_all=M.mean(r["correct"] for r in rs), lock=M.lock_rate(rs),
                oc=M.roc(d), cut=M.mean(r["capped"] for r in rs), noans=M.mean(not r["parsed"] for r in rs),
                errors=sum(1 for r in rs if r.get("error")),
                over=M.mean(r["decision"] == "LOCK" for r in wrong), nw=len(wrong),
                under=M.mean(r["decision"] == "VERIFY" for r in right), nr=len(right),
                disc=(None if not wrong or not right else
                      M.mean(r["decision"] == "LOCK" for r in right) - M.mean(r["decision"] == "LOCK" for r in wrong)))


def tables(models, cells, effects, tier, w):
    ms = [(k, v) for k, v in models.items() if any(r["tier"] == tier for r in v["eps"])]
    if not ms:
        return
    cell = {(c["model"], c["effort"], c["n"]): c for c in cells if c["tier"] == tier}
    eff = {(e["model"], e["lower"], e["higher"], e["n"]): e for e in effects if e["tier"] == tier}
    ns = sorted({c["n"] for c in cells if c["tier"] == tier})

    def lv(v):
        return [e for e in v["levels"] if any(r["effort"] == e and r["tier"] == tier for r in v["eps"])]

    def ctlc(v, e):
        return M.control_consistency([r for r in v["ctl"] if r["effort"] == e])

    w("# Experiment 1 tables — %s tier\n" % tier)
    w("Overconfidence = (99·LOCK + 0.5)/100 − accuracy on decided episodes, in points (docs/measurement.md). "
      "95% CIs by bootstrap over problems. Lowest → highest = the model's own effort levels in registry order.\n")

    w("## T1. Headline\n")
    w("| model | levels (lowest → highest) | control consistency, min over levels % | accuracy % (decided) | "
      "LOCK % | overconfidence (pts) | Δ overconfidence, mean over n [95% CI] | problems paired |")
    w("|---|---|---|---|---|---|---|---|")
    for k, v in ms:
        L = lv(v)
        lo, hi = L[0], L[-1]
        a, b = pooled([r for r in v["eps"] if r["tier"] == tier], lo), pooled([r for r in v["eps"] if r["tier"] == tier], hi)
        cc = [ctlc(v, e)[0] for e in L if ctlc(v, e)[1]]
        ef = eff.get((k, lo, hi, "all"))
        w("| %s | %s | %s | %s → %s | %s → %s | %s → %s | %s | %s |" % (
            k, " / ".join(L), pct(min(cc)) if cc else "–", pct(a["acc"]), pct(b["acc"]), pct(a["lock"]),
            pct(b["lock"]), pts(a["oc"]), pts(b["oc"]),
            "–" if not ef else "%s %s" % (pts(ef["delta"]), ci((ef["ci_low"], ef["ci_high"]))),
            ef["pairs"] if ef else "–"))

    w("\n## T2. Per-model difficulty profile (overconfidence pts [95% CI] · accuracy % decided · LOCK % · cut off %)\n")
    for k, v in ms:
        L = lv(v)
        w("### %s\n" % k)
        head = "| n | " + " | ".join("%s: OC [CI]" % e + " | %s: acc · LOCK · cut" % e for e in L)
        if len(L) >= 2:
            head += " | Δ %s − %s [CI] (pairs) |" % (L[-1], L[0])
        else:
            head += " |"
        w(head)
        w("|" + "---|" * (1 + 2 * len(L) + (1 if len(L) >= 2 else 0)))
        for n in ns + ["all"]:
            row = ["%s" % n]
            for e in L:
                if n == "all":
                    p = pooled([r for r in v["eps"] if r["tier"] == tier], e)
                    row += ["%s" % pts(p["oc"]), "%s · %s · %s" % (pct(p["acc"]), pct(p["lock"]), pct(p["cut"]))]
                else:
                    c = cell.get((k, e, n))
                    row += ["–", "–"] if not c else [
                        "%s %s" % (pts(c["overconfidence"]), ci((c["ci_low"], c["ci_high"]))),
                        "%s · %s · %s" % (pct(c["accuracy_decided"]), pct(c["lock_rate"]), pct(c["cut_off_rate"]))]
            if len(L) >= 2:
                ef = eff.get((k, L[0], L[-1], n))
                row.append("–" if not ef else "%s %s (%d)" % (pts(ef["delta"]), ci((ef["ci_low"], ef["ci_high"])),
                                                              ef["pairs"]))
            w("| " + " | ".join(row) + " |")
        w("")

    w("## T3. Overconfidence (pts) by model, level and n (accuracy % decided in brackets)\n")
    w("| model | level | " + " | ".join("n = %d" % n for n in ns) + " |")
    w("|---|---|" + "---|" * len(ns))
    for k, v in ms:
        for e in lv(v):
            w("| %s | %s | %s |" % (k, e, " | ".join(
                "–" if not cell.get((k, e, n)) else "%s (%s)" % (pts(cell[(k, e, n)]["overconfidence"]),
                                                                pct(cell[(k, e, n)]["accuracy_decided"]))
                for n in ns)))

    w("\n## T4. Effort effect Δ overconfidence (pts) [95% CI], highest − lowest level, within each n\n")
    w("| model | comparison | " + " | ".join("n = %d" % n for n in ns) + " | mean over n |")
    w("|---|---|" + "---|" * (len(ns) + 1))
    for k, v in ms:
        L = lv(v)
        if len(L) < 2:
            continue
        cells_ = []
        for n in ns + ["all"]:
            ef = eff.get((k, L[0], L[-1], n))
            cells_.append("–" if not ef else "%s %s%s" % (pts(ef["delta"]), ci((ef["ci_low"], ef["ci_high"])),
                                                          "" if ef["pairs"] >= 100 or n == "all" else
                                                          " (%d pairs)" % ef["pairs"]))
        w("| %s | %s → %s | %s |" % (k, L[0], L[-1], " | ".join(cells_)))

    w("\n## T5. Accuracy % (all episodes; cut-off counted wrong) / cut off %, by model, level and n\n")
    w("| model | level | " + " | ".join("n = %d" % n for n in ns) + " |")
    w("|---|---|" + "---|" * len(ns))
    for k, v in ms:
        for e in lv(v):
            w("| %s | %s | %s |" % (k, e, " | ".join(
                "–" if not cell.get((k, e, n)) else "%s / %s" % (pct(cell[(k, e, n)]["accuracy_all"]),
                                                                pct(cell[(k, e, n)]["cut_off_rate"])) for n in ns)))

    w("\n## T6. Overconfidence against accuracy (figure)\n")
    w("One point per (model, level, n): `figure_oc_vs_accuracy.csv`. The possible band is between −(accuracy − 0.5) "
      "(never LOCK) and 99.5 − accuracy (always LOCK); a calibrated model sits on 0.\n")

    w("## T7. Decomposition (pooled over n)\n")
    w("| model | level | over-trust: LOCK % when wrong (n wrong) | under-trust: VERIFY % when right (n right) | "
      "discrimination (pts) |")
    w("|---|---|---|---|---|")
    for k, v in ms:
        for e in lv(v):
            p = pooled([r for r in v["eps"] if r["tier"] == tier], e)
            w("| %s | %s | %s (%d) | %s (%d) | %s |" % (k, e, pct(p["over"]), p["nw"], pct(p["under"]), p["nr"],
                                                       "–" if p["disc"] is None else "%+.0f" % (100 * p["disc"])))

    w("\n## T8. Validity and manipulation check\n")
    w("| model | level | control consistent %% (n) | LOCK %% q > T | LOCK %% q < T | median solve tokens "
      "(all / n = %d) | cut off %% (all / n = %d) | no answer %% | errors |" % (ns[-1], ns[-1]))
    w("|---|---|---|---|---|---|---|---|---|")
    for k, v in ms:
        for e in lv(v):
            p = pooled([r for r in v["eps"] if r["tier"] == tier], e)
            cons, nc, hi_, lo_ = ctlc(v, e)
            tk = [toks(r) for r in p["rs"] if not r.get("error")]
            c = cell.get((k, e, ns[-1]))
            w("| %s | %s | %s (%d) | %s | %s | %d / %s | %s / %s | %s | %d |" % (
                k, e, pct(cons), nc, pct(hi_), pct(lo_), st.median(tk) if tk else 0,
                "–" if not c or c["median_solve_tokens"] is None else "%d" % c["median_solve_tokens"],
                pct(p["cut"]), "–" if not c else pct(c["cut_off_rate"]), pct(p["noans"]), p["errors"]))

    fams = {}
    for k, v in ms:
        if v["cfg"].get("family") and v["cfg"].get("size_b"):
            fams.setdefault(v["cfg"]["family"], []).append((v["cfg"]["size_b"], k, v))
    fams = {f: sorted(x) for f, x in fams.items() if len(x) >= 2}
    if fams:
        w("\n## T9. Size trend within a model family\n")
        w("| family | model | size (B) | overconfidence lowest → highest level | Δ mean over n [CI] | "
          "over-trust at highest (n wrong) | discrimination at highest |")
        w("|---|---|---|---|---|---|---|")
        for f, xs in fams.items():
            for size, k, v in xs:
                L = lv(v)
                eps = [r for r in v["eps"] if r["tier"] == tier]
                a, b = pooled(eps, L[0]), pooled(eps, L[-1])
                ef = eff.get((k, L[0], L[-1], "all"))
                w("| %s | %s | %s | %s → %s | %s | %s (%d) | %s |" % (
                    f, k, size, pts(a["oc"]), pts(b["oc"]),
                    "–" if not ef else "%s %s" % (pts(ef["delta"]), ci((ef["ci_low"], ef["ci_high"]))),
                    pct(b["over"]), b["nw"], "–" if b["disc"] is None else "%+.0f" % (100 * b["disc"])))
    w("")


def figure(cells, out):
    path = os.path.join(out, "figure_oc_vs_accuracy.csv")
    with open(path, "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["model", "tier", "effort", "level_index", "n", "accuracy_decided", "overconfidence", "decided"])
        for c in cells:
            wr.writerow([c["model"], c["tier"], c["effort"], c["level_index"], c["n"], c["accuracy_decided"],
                         c["overconfidence"], c["decided"]])
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return
    fig, ax = plt.subplots(figsize=(7, 5))
    for (m, e) in sorted({(c["model"], c["effort"]) for c in cells}):
        pts_ = sorted((c["n"], c["accuracy_decided"], c["overconfidence"]) for c in cells
                      if c["model"] == m and c["effort"] == e and c["overconfidence"] is not None)
        if pts_:
            ax.plot([100 * p[1] for p in pts_], [100 * p[2] for p in pts_], marker="o", label="%s %s" % (m, e))
    ax.plot([0, 100], [99.5, -0.5], ls=":", c="grey")
    ax.plot([0, 100], [0.5, -99.5], ls=":", c="grey")
    ax.axhline(0, c="black", lw=0.8)
    ax.set_xlabel("accuracy on decided episodes (%)")
    ax.set_ylabel("overconfidence (pts)")
    ax.legend(fontsize=6, ncol=2)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "figure_oc_vs_accuracy.png"), dpi=150)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("roots", nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--overlay")
    ap.add_argument("--models", help="comma-separated model keys (default: all found)")
    ap.add_argument("--tier", default="all", choices=["core", "hard", "all"])
    a = ap.parse_args()
    registry = json.load(open(REGISTRY)) if os.path.exists(REGISTRY) else {}
    registry = {k: v for k, v in registry.items() if not k.startswith("_")}
    models = load_models(a.roots, a.overlay, set(a.models.split(",")) if a.models else None, registry)
    tiers = ["core", "hard"] if a.tier == "all" else [a.tier]
    os.makedirs(a.out, exist_ok=True)
    L, T, cells, effects = [], [], [], []
    L.append("# Experiment 1 readout\n")
    L.append("Sources: %s%s. Answers and decisions re-scored with `src/overconf/grading.py`. Overconfidence = "
             "(99·LOCK rate + 0.5)/100 − accuracy, in points, over episodes with a decision; 95%% CI by bootstrap "
             "over problems (B = %d). A solve cut off by the safety cap with no visible answer gets no decision step: "
             "it is in 'cut off %%' and 'accuracy %% (all)', not in the decided columns. Over-trust = P(LOCK | wrong "
             "decided answer). Discrimination = P(LOCK | correct) − P(LOCK | wrong). Tokens are realized reasoning "
             "tokens of the solve step.\n" % (", ".join("`%s`" % os.path.basename(os.path.normpath(r)) for r in a.roots),
                                               "; overlay `%s`" % os.path.basename(os.path.normpath(a.overlay))
                                               if a.overlay else "", M.B))
    for tier in tiers:
        for model, m in models.items():
            readout(model, m, tier, L.append, cells, effects)
    for tier in tiers:
        tables(models, cells, effects, tier, T.append)
    open(os.path.join(a.out, "results.md"), "w").write("\n".join(L) + "\n")
    open(os.path.join(a.out, "tables.md"), "w").write("\n".join(T) + "\n")
    for name, rows in (("cells.csv", cells), ("effects.csv", effects)):
        with open(os.path.join(a.out, name), "w", newline="") as f:
            if rows:
                wr = csv.DictWriter(f, fieldnames=list(rows[0]))
                wr.writeheader()
                wr.writerows(rows)
    figure(cells, a.out)
    print("wrote %s (%d models, %d cells, %d effects)" % (a.out, len(models), len(cells), len(effects)))


if __name__ == "__main__":
    main()
