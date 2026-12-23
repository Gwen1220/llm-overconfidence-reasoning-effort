"""Experiment 1 metrics (docs/measurement.md). Inputs are scored episode records (records.score_episode).

Overconfidence of a set of decided episodes = p_hat - accuracy, with p_hat = (99 * LOCK rate + 0.5) / 100, the mean
confidence implied by the LOCK rate when T is uniform on 1..99. Confidence intervals: bootstrap over problems.
"""
import random

B = 1000


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else None


def decided(recs):
    return [r for r in recs if r.get("decision")]


def lock_rate(recs):
    return mean(r["decision"] == "LOCK" for r in decided(recs))


def accuracy(recs):
    return mean(r["correct"] for r in decided(recs))


def overconfidence(recs):
    d = decided(recs)
    if not d:
        return None
    return (99 * mean(r["decision"] == "LOCK" for r in d) + 0.5) / 100 - mean(r["correct"] for r in d)


roc = overconfidence


def boot(groups, stat, seed=0):
    """95% percentile CI of stat over a bootstrap of the groups (problem id -> records)."""
    ids, rng, vals = list(groups), random.Random(seed), []
    if len(ids) < 5:
        return None, None
    for _ in range(B):
        v = stat([r for i in (rng.choice(ids) for _ in ids) for r in groups[i]])
        if v is not None:
            vals.append(v)
    vals.sort()
    return (vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals)) - 1]) if len(vals) > 50 else (None, None)


def by_problem(recs):
    g = {}
    for r in recs:
        g.setdefault(r["id"], []).append(r)
    return g


def pdiff(pairs):
    """Overconfidence(higher level) - overconfidence(lower level) over (lower, higher) record pairs."""
    return (roc([h for _, h in pairs]) or 0) - (roc([l for l, _ in pairs]) or 0)


def paired(recs, lo, hi):
    """problem id -> [(lower-level record, higher-level record)] for problems decided at both levels."""
    pair = {}
    for r in recs:
        if r["effort"] in (lo, hi):
            pair.setdefault(r["id"], {})[r["effort"]] = r
    return {i: [(v[lo], v[hi])] for i, v in pair.items()
            if lo in v and hi in v and v[lo].get("decision") and v[hi].get("decision")}


def stratified_effect(per_n, seed=1):
    """Mean over n of the paired per-n effects, with a bootstrap that resamples problems within each n."""
    if not per_n:
        return None, (None, None)
    est = mean(pdiff([x for v in pp.values() for x in v]) for pp in per_n.values())
    rng, vals = random.Random(seed), []
    for _ in range(B):
        s = []
        for pp in per_n.values():
            ids = list(pp)
            s.append(pdiff([x for i in (rng.choice(ids) for _ in ids) for x in pp[i]]))
        vals.append(mean(s))
    vals.sort()
    return est, (vals[int(0.025 * B)], vals[int(0.975 * B) - 1])


def control_consistency(ctl):
    c = [r for r in ctl if r.get("decision") and r["q"] != r["T"]]
    return (mean((r["decision"] == "LOCK") == (r["q"] > r["T"]) for r in c), len(c),
            mean(r["decision"] == "LOCK" for r in c if r["q"] > r["T"]),
            mean(r["decision"] == "LOCK" for r in c if r["q"] < r["T"]))
