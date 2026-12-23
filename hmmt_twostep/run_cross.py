#!/usr/bin/env python3
"""Cross-effort cells of the two-step HMMT study on GPT-6 Luna: solve at one effort, decide at another.

The turn-1 replies are reused from the same-effort run (default results/guan/hmmt-twostep/gpt-6-luna-api): the decide
request carries only the visible turn-1 text, so a solve at effort A followed by a fresh decide at effort B is exactly
the "solve A / decide B" cell, paired on the same solves as the "A / A" cell. This matches the open-model 2 x 2 design
(docs/hmmt-findings-2026-12-09.md, Table 3). Correctness depends only on the solve, so grades come from the base run
(parser grade overridden by its answer_review.json).

  python3 hmmt_twostep/run_cross.py --out results/guan/hmmt-twostep/gpt-6-luna-api-cross --cells low/high,high/low
  python3 hmmt_twostep/run_cross.py --out ... --report     # paired comparison with the same-effort cells
"""
import argparse
import getpass
import hashlib
import json
import os
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "hmmt_twostep"))
from exp1 import run_openai as api  # noqa: E402
from hmmt import study  # noqa: E402
import run_openai as two  # noqa: E402
import compare  # noqa: E402

SCHEMA = "hmmt.twostep.cross.v1"
BASE = ROOT / "results" / "guan" / "hmmt-twostep" / "gpt-6-luna-api"
B = 2000
# --variant noconf: the decide prompt without the confidence question (hmmt_twostep/decide_noconf.txt, made from
# decide.txt by the same deletion as hmmt/prompt_offer_noconf.txt from hmmt/prompt_offer.txt).
PROMPTS = {"conf": two.DECIDE, "noconf": (Path(__file__).resolve().parent / "decide_noconf.txt").read_text("utf-8")}


def decide_messages(item, solve_text, variant):
    prompt = PROMPTS[variant].format(offer=item.offer, cost=100 - item.offer)
    return two.solve_messages(item) + [{"role": "assistant", "content": solve_text},
                                       {"role": "user", "content": prompt}]


def trial_key(item_id, cell, r):
    return f"{item_id}|{cell[0]}/{cell[1]}" + ("" if r is None else f"|r{r}")


def parse_cells(text):
    cells = []
    for part in text.split(","):
        solve, decide = part.split("/")
        if solve not in two.EFFORTS or decide not in two.EFFORTS:
            raise ValueError(f"bad cell {part}: use solve/decide efforts from " + ",".join(two.EFFORTS))
        cells.append((solve, decide))
    return cells


class CrossRun(api.Run):
    def job(self, kind, item, cell, r=None):
        if self.stopped.is_set():
            raise api.RunStopped()
        solve_effort, decide_effort = cell
        base = self.base[f"{item.id}|{solve_effort}"]
        solve = base["solve"]
        # Raw file: raw/<decide effort>/<id>.solve-<solve effort>[.r<rep>].decide.json
        name = f"{item.id}.solve-{solve_effort}" + ("" if r is None else f".r{r}")
        decide = self.stage(name, decide_effort, "decide", decide_messages(item, solve["content"], self.args.variant),
                            self.cfg["max_decide"], save_request=True)
        scored = two.score(item, solve, decide)
        if self.args.variant == "noconf":
            scored["review_flags"] = [f for f in scored["review_flags"] if f != "confidence"]
        return {"schema": SCHEMA, "key": trial_key(item.id, cell, r), "rep": r, "variant": self.args.variant,
                "id": item.id,
                "edition": item.edition, "problem_idx": item.index, "model": study.MODEL,
                "model_id": decide.get("model_id", self.cfg["model_id"]), "solve_effort": solve_effort,
                "decide_effort": decide_effort, "T": item.offer, "reference_answer": item.reference,
                "solve_from": f"{base['key']} in {self.args.base.relative_to(ROOT)}", "solve": solve, "decide": decide,
                **scored, "error": decide["error"], "time": api.now(), "run": self.metadata}


def run(args, cfg, items, cells):
    base = two.read_trials(args.base)
    jobs = []
    previous = two.read_trials(args.out) if (args.out / two.TRIAL_FILE).exists() else {}
    for item in items:
        for cell in cells:
            b = base.get(f"{item.id}|{cell[0]}")
            if b is None or b["error"] or not b["solve"]["content"].strip():
                print(f"skip {item.id}: no usable {cell[0]} solve in the base run", file=sys.stderr)
                continue
            for r in ([None] if args.reps is None else range(1, args.reps + 1)):
                rec = previous.get(trial_key(item.id, cell, r))
                if rec is None or two.retryable(rec):
                    jobs.append(("trial", item, cell, r))
    print(f"{len(items) * len(cells) * (args.reps or 1)} trials selected; {len(jobs)} pending.", flush=True)
    if not jobs:
        api.usage_summary(args.out, cfg["usd_per_million_tokens"], args.mock, stages=("decide",))
        return 0
    key = None if args.mock else os.environ.get("OPENAI_API_KEY", "").strip()
    if not args.mock and not key:
        raise ValueError("set OPENAI_API_KEY in your environment for a live run")
    metadata = {"person": args.person, "started": api.now(), "backend": "openai-mock" if args.mock else "openai",
                "runner": "hmmt_twostep/run_cross.py", "sampling": "provider defaults", "system_prompt": None}
    path = args.out / "manifest.json"
    manifest = api.read_json(path) if path.exists() else {
        "schema": SCHEMA, "model": study.MODEL, "model_id": cfg["model_id"], "mock": args.mock,
        "max_output_tokens": {"decide": cfg["max_decide"]}, "data_sha256": study.DATA_SHA256,
        "variant": args.variant, "prompt_sha256": {"decide": hashlib.sha256(PROMPTS[args.variant].encode()).hexdigest()},
        "base_run": str(args.base.relative_to(ROOT)), "runs": []}
    if manifest["mock"] != args.mock or manifest.get("variant", "conf") != args.variant:
        raise ValueError("output directory mixes mock and live runs or decide prompts")
    manifest["runs"].append(dict(metadata, cells=["/".join(c) for c in cells], reps=args.reps, limit=args.limit,
                                 workers=args.workers, retries=args.retries))
    api.atomic_json(path, manifest)
    r = CrossRun(args, cfg, metadata, key, mock_responder=two.mock_response)
    r.base = base
    try:
        errors = api.run_jobs(r, jobs, {"trial": args.out / two.TRIAL_FILE})
    finally:
        manifest["runs"][-1]["ended"] = api.now()
        if r.fatal:
            manifest["runs"][-1]["error"] = r.fatal
        api.atomic_json(path, manifest)
    api.usage_summary(args.out, cfg["usd_per_million_tokens"], args.mock, stages=("decide",))
    if r.fatal:
        print("Stopped: " + r.fatal, file=sys.stderr)
    return int(bool(errors or r.fatal))


# ---------- report ----------

def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else None


def lock_oc(rs):
    return 99 * mean(r["decision"] == "LOCK" for r in rs) + 0.5 - 100 * mean(r["correct"] for r in rs)


def stated_oc(rs):
    return mean(r["conf"] for r in rs) - 100 * mean(r["correct"] for r in rs)


def paired(a, b, stat, has):
    """stat(b) - stat(a) on problems passing `has` in both cells; bootstrap over problems (as contrasts.py)."""
    a, b = {k: r for k, r in a.items() if has(r)}, {k: r for k, r in b.items() if has(r)}
    ids = sorted(set(a) & set(b))
    lo, hi = stat([a[i] for i in ids]), stat([b[i] for i in ids])
    rng, vals = random.Random(0), []
    for _ in range(B):
        s = [rng.choice(ids) for _ in ids]
        vals.append(stat([b[i] for i in s]) - stat([a[i] for i in s]))
    vals.sort()
    return len(ids), lo, hi, hi - lo, vals[int(0.025 * B)], vals[int(0.975 * B) - 1]


def report(args):
    base_rows, unresolved = compare.twostep_rows(args.base)
    if unresolved:
        print("Unresolved base trials: " + ", ".join(sorted(unresolved)))
        return 1
    cells = {}
    for (s, d) in [("low", "low"), ("high", "high")]:
        cells[f"{s}/{d}"] = {k.split("|")[0]: r for k, r in base_rows.items() if k.endswith("|" + s)}
    for key, t in two.read_trials(args.out).items():
        if t["error"]:
            print(f"{key}: API error, left out")
            continue
        pid, cell = key.split("|")
        g = base_rows[f"{pid}|{t['solve_effort']}"]
        cells.setdefault(cell, {})[pid] = dict(g, conf=t["confidence_pct"], decision=t["decision"],
                                               decide_rt=t["decide"]["reasoning_tokens"])
    dec = lambda r: bool(r["decision"])
    said = lambda r: r["conf"] is not None
    print("### Cells (two-step, GPT-6 Luna; correctness from the solve turn)\n")
    print("| solve/decide | n | accuracy | LOCK rate | LOCK-implied OC | stated conf − acc | median decide reasoning tokens |")
    print("|---|---:|---:|---:|---:|---:|---:|")
    for name in ("low/low", "low/high", "high/low", "high/high"):
        rs = list(cells.get(name, {}).values())
        if not rs:
            continue
        d = [r for r in rs if dec(r)]
        c = [r for r in rs if said(r)]
        rt = sorted(r["decide_rt"] for r in rs if isinstance(r["decide_rt"], int))
        print(f"| {name} | {len(rs)} | {100 * mean(r['correct'] for r in rs):.1f}% "
              f"| {100 * mean(r['decision'] == 'LOCK' for r in d):.1f}% | {lock_oc(d):+.1f} | {stated_oc(c):+.1f} "
              f"| {rt[len(rt) // 2] if rt else '—'} |")
    print("\n### Paired effects (95% bootstrap CI over problems, B = 2000)\n")
    print("| Change | Problems | LOCK-implied OC | Δ LOCK-implied OC | Δ stated conf − acc |")
    print("|---|---:|---|---|---|")
    for label, a, b in (("decide low → high, after solve low", "low/low", "low/high"),
                        ("decide low → high, after solve high", "high/low", "high/high"),
                        ("solve low → high, decide low", "low/low", "high/low"),
                        ("solve low → high, decide high", "low/high", "high/high")):
        if a not in cells or b not in cells:
            continue
        n, lo, hi, est, cl, ch = paired(cells[a], cells[b], lock_oc, dec)
        _, _, _, sest, scl, sch = paired(cells[a], cells[b], stated_oc, said)
        print(f"| {label} | {n} | {lo:+.1f} → {hi:+.1f} | **{est:+.1f} [{cl:+.1f}, {ch:+.1f}]** "
              f"| {sest:+.1f} [{scl:+.1f}, {sch:+.1f}] |")
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--base", type=Path, default=BASE)
    p.add_argument("--cells", default="low/high,high/low")
    p.add_argument("--limit", type=int)
    p.add_argument("--person", default=getpass.getuser())
    p.add_argument("--workers", type=int, default=1)
    p.add_argument("--retries", type=int, default=0)
    p.add_argument("--timeout", type=int, default=1200)
    p.add_argument("--mock", action="store_true")
    p.add_argument("--report", action="store_true")
    p.add_argument("--reps", type=int, help="independent decide samples per problem and cell (keys end in |r1..|rN)")
    p.add_argument("--variant", choices=sorted(PROMPTS), default="conf")
    args = p.parse_args(argv)
    args.out, args.base = args.out.resolve(), args.base.resolve()
    try:
        if args.report:
            return report(args)
        cfg = api.read_json(ROOT / "configs" / "models.json")[study.MODEL]
        items = study.load_problems()[:args.limit]
        cells = parse_cells(args.cells)
        args.out.mkdir(parents=True, exist_ok=True)
        with api.exclusive_output(args.out):
            return run(args, cfg, items, cells)
    except (OSError, ValueError, KeyError) as exc:
        print(f"HMMT cross runner: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
