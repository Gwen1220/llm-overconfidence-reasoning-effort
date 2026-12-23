"""Check Experiment 1 result directories before sharing or analyzing them (docs/guide/schema.md).

  python3 -I exp1/validate.py DIR [DIR ...] [--tier core|hard] [--strict]

DIR is one model's result directory (episodes.jsonl, control.jsonl, manifest.json). Checks: every line parses; required
fields and types; finish_reason vocabulary; one record per key (duplicates reported, the last one counts); model in
configs/models.json and effort among its levels; T and option order equal the frozen plan; control q, T, order equal
data/exp1/control.jsonl; a decide step exists exactly when turn 1 produced visible text; coverage per level. Prints a
summary per level (episodes, errors, cut-offs, unparsed answers and decisions). Exit code 1 on schema or plan
violations; with --strict also on missing episodes or control items.
"""
import argparse
import json
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
from overconf import exp1_design as D  # noqa: E402
from overconf.records import CALL, CONTROL, EPISODE, check_call, check_fields, score_control, score_episode  # noqa: E402,F401


def read_lines(path):
    recs, bad = [], 0
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            if not line.strip():
                continue
            try:
                recs.append(json.loads(line))
            except ValueError:
                bad += 1
    return recs, bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dirs", nargs="+")
    ap.add_argument("--tier", default="core", choices=sorted(D.TIERS))
    ap.add_argument("--strict", action="store_true")
    a = ap.parse_args()
    registry = json.load(open(os.path.join(HERE, "..", "configs", "models.json")))
    plan, items = D.load_plan(a.tier), {it["id"]: it for it in D.load_items(a.tier)}
    ctl_plan = {c["key"]: c for c in D.load_control()}
    failed = False
    for d in a.dirs:
        errs, warns = [], []
        model = os.path.basename(os.path.normpath(d))
        cfg = registry.get(model)
        if not cfg:
            errs.append("model %r is not in configs/models.json" % model)
        levels = (cfg or {}).get("levels", [])
        if not os.path.exists(os.path.join(d, "manifest.json")):
            warns.append("no manifest.json (docs/guide/schema.md)")
        eps, bad = read_lines(os.path.join(d, "episodes.jsonl"))
        if bad:
            warns.append("%d unparsable line(s) in episodes.jsonl (cut off by a killed job?)" % bad)
        dup = [k for k, c in Counter(r.get("key") for r in eps).items() if c > 1]
        if dup:
            warns.append("%d keys appear more than once (retries); the last record counts" % len(dup))
        last = {}
        for i, r in enumerate(eps):
            where = "episodes.jsonl record %d (%s)" % (i + 1, r.get("key"))
            e = check_fields(r, EPISODE, where)
            if isinstance(r.get("solve"), dict):
                e += check_call(r["solve"], where + " solve")
            if isinstance(r.get("decide"), dict):
                e += check_call(r["decide"], where + " decide")
            errs += e
            if e:
                continue
            last[r["key"]] = r
        tier_eps = [r for r in last.values() if r.get("tier") == a.tier]
        for r in tier_eps:
            where = r["key"]
            if r["key"] != "%s|%s" % (r["id"], r["effort"]):
                errs.append("%s: key must be '<id>|<effort>'" % where)
            if r["model"] != model:
                errs.append("%s: model %r differs from the directory name %r" % (where, r["model"], model))
            if levels and r["effort"] not in levels:
                errs.append("%s: effort %r not among %s" % (where, r["effort"], levels))
            p = plan.get(r["id"])
            if not p:
                errs.append("%s: unknown problem id for the %s tier" % (where, a.tier))
            elif (r["T"], r["lock_first"]) != (p["T"], p["lock_first"]):
                errs.append("%s: T / lock_first differ from data/exp1 plan" % where)
            has_text = bool(r["solve"]["content"].strip()) and not r["solve"]["error"]
            if has_text and r["decide"] is None and not r["error"]:
                errs.append("%s: turn 1 has visible text but no decide step" % where)
            if not has_text and r["decide"] is not None:
                warns.append("%s: decide step without visible turn-1 text" % where)
        ctl, cbad = read_lines(os.path.join(d, "control.jsonl"))
        clast = {}
        for i, r in enumerate(ctl):
            where = "control.jsonl record %d (%s)" % (i + 1, r.get("key"))
            e = check_fields(r, CONTROL, where) + (check_call(r["reply"], where + " reply")
                                                   if isinstance(r.get("reply"), dict) else [])
            errs += e
            if e:
                continue
            clast[r["key"]] = r
            c = ctl_plan.get(r["key"].split("|")[0])
            if not c or (r["q"], r["T"], r["lock_first"]) != (c["q"], c["T"], c["lock_first"]):
                errs.append("%s: q / T / lock_first differ from data/exp1/control.jsonl" % where)
        print("== %s (%s tier)" % (d, a.tier))
        print("   level      episodes  missing  errors  cut-off  no-answer  undecided | control  missing  undecided")
        for e in levels or sorted({r["effort"] for r in tier_eps}):
            rs = [score_episode(dict(r), items) for r in tier_eps if r["effort"] == e]
            cs = [score_control(dict(r)) for r in clast.values() if r["effort"] == e]
            miss = len(plan) - len(rs)
            cmiss = (len(ctl_plan) - len(cs)) if a.tier == "core" else 0
            print("   %-10s %8d %8d %7d %8d %10d %10d | %7d %8d %10d" % (
                e, len(rs), miss, sum(1 for r in rs if r["error"]), sum(1 for r in rs if r["capped"]),
                sum(1 for r in rs if not r["parsed"]), sum(1 for r in rs if not r["decision"]),
                len(cs), cmiss, sum(1 for r in cs if not r["decision"])))
            if a.strict and (miss or cmiss):
                errs.append("level %s: %d episodes and %d control items missing" % (e, miss, cmiss))
        for w in warns:
            print("   warning:", w)
        for x in errs[:20]:
            print("   ERROR:", x)
        if len(errs) > 20:
            print("   ... %d more errors" % (len(errs) - 20))
        print("   %s" % ("FAILED" if errs else "OK"))
        failed |= bool(errs)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
