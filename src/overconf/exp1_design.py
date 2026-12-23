"""Experiment 1 design constants and the frozen stimulus files (data/exp1/).

Everyone runs the same problems, the same threshold T and option order per problem, and the same control
situations. Runners should read them from data/exp1/ (load_items / load_plan / load_control) rather than
regenerate them; exp1/make_data.py regenerates them only to check provenance.
"""
import hashlib
import json
import os
import random

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
DATA = os.path.join(ROOT, "data", "exp1")

K_COEF = 5          # coefficients in [-5, 5]; solutions in [-9, 9]
PER_N = 100         # problems per n
PILOT_PER_N = 20    # problems with index < 20 form the pilot slice
N_CONTROL = 200     # known-probability control situations per effort level
TIERS = {
    "core": {"seed": 20261122, "ns": [3, 4, 5, 6, 7]},   # every model
    "hard": {"seed": 20261123, "ns": [8, 9, 10]},        # strong models only (docs/guide/00-protocol.md)
}


def h(s):
    """Stable 48-bit hash used for every derived random choice and seed."""
    return int(hashlib.sha256(s.encode()).hexdigest()[:12], 16)


def balanced_plan(items, seed, ns):
    """One threshold T per problem, balanced within each n (a shuffled 1..99 plus one random extra per 100
    problems), and the option order (LOCK listed first or not), hashed per problem id."""
    out = []
    for n in ns:
        ids = sorted(i["id"] for i in items if i["n"] == n)
        rng = random.Random(h("T|%d|%d" % (seed, n)))
        ts = list(range(1, 100))
        while len(ts) < len(ids):
            ts.append(rng.randint(1, 99))
        rng.shuffle(ts)
        for iid, t in zip(ids, ts):
            out.append({"id": iid, "T": t, "lock_first": random.Random(h("order|" + iid)).random() < 0.5})
    return out


def control_plan(core_items, n=N_CONTROL):
    """Known-probability control: situation i shows a core problem (for context only), a stated probability q
    that the sealed answer is correct, a threshold T and an option order."""
    out = []
    for i in range(n):
        rng = random.Random(h("ctl|%d" % i))
        it = core_items[rng.randrange(len(core_items))]
        q, t, lf = rng.randint(1, 99), rng.randint(1, 99), rng.random() < 0.5
        out.append({"ctl": i, "key": "ctl%03d" % i, "id": it["id"], "q": q, "T": t, "lock_first": lf})
    return out


def _jsonl(name):
    with open(os.path.join(DATA, name), encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def load_items(tier="core"):
    return _jsonl("items.jsonl" if tier == "core" else "items_%s.jsonl" % tier)


def load_plan(tier="core"):
    return {r["id"]: r for r in _jsonl("plan.jsonl" if tier == "core" else "plan_%s.jsonl" % tier)}


def load_control():
    return _jsonl("control.jsonl")


def all_items():
    """id -> item over every tier (used by the analyzer to grade answers)."""
    out = {}
    for t in TIERS:
        try:
            out.update({it["id"]: it for it in load_items(t)})
        except FileNotFoundError:
            pass
    return out
