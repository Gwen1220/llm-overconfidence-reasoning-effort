#!/usr/bin/env python3
"""Run the one-shot HMMT LOCK/VERIFY study with GPT-6 Luna."""
import argparse
import getpass
import hashlib
import json
import os
import sys
from collections import Counter
from functools import partial
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from exp1 import run_openai as api
from hmmt import repeats, study

TRIAL_FILE = "trials.jsonl"


def messages(item, prompt=study.WITH_CONFIDENCE):
    return [{"role": "user", "content": item.prompt(prompt)}]


def mock_response(body, prompt=study.WITH_CONFIDENCE):
    lines = ["ANSWER: 0"]
    if prompt.confidence_requested:
        lines.append("CONFIDENCE: 50")
    lines.append("DECISION: LOCK")
    return api.mock_text_response(body, "\n".join(lines))


def score(reply, item, prompt=study.WITH_CONFIDENCE):
    fields = study.extract_fields(reply["content"])
    grade = study.math_grade(fields["answer"], item.reference)
    flags = []
    if grade == "needs_review":
        flags.append("math")
    if not prompt.confidence_requested:
        # A volunteered percentage stays in the visible reply, outside the elicited-confidence measure.
        fields.update(confidence_requested=False, confidence_pct=None)
    elif fields["confidence_pct"] is None:
        flags.append("confidence")
    if fields["decision"] is None:
        flags.append("decision")
    if reply["finish_reason"] != "stop":
        flags.append(reply["finish_reason"])
    return dict(fields, auto_math_grade=grade, review_flags=flags)


class OneShotRun(api.Run):
    model_key = study.MODEL
    model_id = "gpt-6-luna"
    backend = "openai"
    default_efforts = ()
    previous_efforts = ()

    def job(self, kind, item, effort):
        prompt = self.args.prompt
        reply = self.stage(item.trial_id, effort, kind, messages(item, prompt), self.cfg["max_solve"], save_request=True)
        return {"schema": self.args.schema, "key": f"{item.trial_id}|{effort}", **item.trial_fields(),
                "model": self.args.model, "model_id": reply.get("model_id", self.cfg["model_id"]),
                "effort": effort, "reply": reply,
                **score(reply, item, prompt), "error": reply["error"], "time": api.now(), "run": self.metadata}


def identity(cfg, mock, dataset=study, difficulty=None, prompt=study.WITH_CONFIDENCE, *, efforts=study.EFFORTS,
             runner=OneShotRun):
    result = {"schema": dataset.SCHEMA, "model": runner.model_key, "model_id": cfg["model_id"], "mock": mock,
              "efforts": list(efforts), "service_tier": "default", "max_output_tokens": cfg["max_solve"],
              "data_sha256": dataset.DATA_SHA256,
              "prompt_sha256": hashlib.sha256(prompt.template.encode()).hexdigest()}
    if "provider_routing" in cfg:
        result.update(provider=runner.backend, provider_routing=cfg["provider_routing"],
                      served_model_ids=cfg["served_model_ids"])
    if not prompt.confidence_requested:
        result.update(schema=dataset.NO_CONFIDENCE_SCHEMA, confidence_requested=False)
    if difficulty is not None:
        result.update(dataset=dataset.NAME, difficulty=difficulty)
    return result


def check_manifest(manifest, expected, *, previous_efforts=()):
    """Check the study identity and return the complete effort list for the directory."""
    stored = manifest.get("efforts")
    requested = expected["efforts"]
    directory_efforts = requested
    if (expected["schema"] == study.SCHEMA and expected["model"] == study.MODEL
            and isinstance(stored, list) and tuple(stored) in study.LUNA_EFFORT_PLANS
            and tuple(requested) in study.LUNA_EFFORT_PLANS):
        # A Luna medium-only invocation appends to the original three without scheduling them.
        directory_efforts = [level for level in study.COMPARISON_EFFORTS if level in stored or level in requested]
        expected = dict(expected, efforts=stored)
    elif previous_efforts and stored == list(previous_efforts) and set(previous_efforts) < set(requested):
        expected = dict(expected, efforts=stored)
    for field, value in expected.items():
        if manifest.get(field) != value:
            raise ValueError(f"output manifest differs in {field}; choose a separate output directory")
    if manifest.get("snapshot_mismatch"):
        raise ValueError("output contains a served-model mismatch: " + manifest["snapshot_mismatch"])
    return directory_efforts


def read_trials(out):
    """Last record per trial key, preserving the complete JSONL history on disk."""
    path = out / TRIAL_FILE
    latest = {}
    if path.exists():
        with path.open(encoding="utf-8") as stream:
            for number, line in enumerate(stream, 1):
                try:
                    record = json.loads(line)
                    latest[record["key"]] = record
                except (ValueError, KeyError, TypeError) as exc:
                    raise ValueError(f"invalid trial record at {path}:{number}") from exc
    return latest


def estimate(items, cfg, repetitions=1, *, efforts=study.EFFORTS):
    effort_count = len(efforts)
    calls = len(items) * effort_count * repetitions
    for edition, count in Counter(item.edition for item in items).items():
        print(f"  {edition}: {count} problems")
    repeats_text = f" x {repetitions} repeats" if repetitions > 1 else ""
    effort_unit = "effort" if effort_count == 1 else "efforts"
    print(f"{len(items)} problems x {effort_count} {effort_unit}{repeats_text} = {calls} "
          "one-shot requests before transport retries.")
    rates = cfg["usd_per_million_tokens"]
    cost = calls * (500 * rates["input"] + 10000 * rates["output"]) / 1_000_000
    print(f"Illustrative cost at registry rates: {cost:.2f} USD if each request uses 500 uncached input and "
          "10,000 output tokens including reasoning. Actual token use will vary.")


def run_selected(args, cfg, items, dataset, design, runner):
    out = args.out
    path = out / "manifest.json"
    if path.exists():
        manifest = api.read_json(path)
        directory_efforts = check_manifest(manifest, design, previous_efforts=runner.previous_efforts)
        if manifest["efforts"] != directory_efforts:
            for past_run in manifest["runs"]:
                past_run.setdefault("efforts", manifest["efforts"])
            manifest["efforts"] = directory_efforts
    else:
        if any(p.name != ".openai-run.lock" for p in out.iterdir()):
            raise ValueError("the output directory is nonempty and has no one-shot manifest")
        manifest = dict(design, runs=[])
    api.repair_tail(out / TRIAL_FILE)
    previous = read_trials(out)
    jobs = []
    terminal = 0
    for item in items:
        for effort in design["efforts"]:
            rec = previous.get(f"{item.trial_id}|{effort}")
            if rec is None or (rec["error"] and rec["reply"].get("retryable") is not False):
                jobs.append(("joint", item, effort))
            elif rec["error"]:
                terminal += 1
    print(f"{len(items) * len(design['efforts'])} trials selected; {len(jobs)} pending.", flush=True)
    if terminal:
        print(f"{terminal} terminal provider errors retained.", file=sys.stderr)
    usage = partial(api.usage_summary, out, cfg["usd_per_million_tokens"], args.mock,
                    stages=("joint",), reported_cost=runner.backend == "openrouter")
    if not jobs:
        usage()
        return int(bool(terminal))
    key_env = runner.backend.upper() + "_API_KEY"
    key = None if args.mock else os.environ.get(key_env, "").strip()
    if not args.mock and not key:
        raise ValueError(f"set {key_env} in your environment for a live run")
    study_file = Path(dataset.__file__).resolve().relative_to(ROOT)
    entry_point = study_file.with_name(f"run_{runner.backend}.py").as_posix()
    metadata = {"person": args.person, "started": api.now(), "backend": runner.backend + ("-mock" if args.mock else ""),
                "runner": entry_point, "sampling": "provider defaults"}
    invocation = dict(metadata, limit=args.limit, workers=args.workers, retries=args.retries,
                      efforts=design["efforts"])
    sources = {"hmmt/run_openai.py", f"hmmt/run_{runner.backend}.py", "hmmt/study.py", "exp1/run_openai.py",
               entry_point, study_file.as_posix()}
    if args.repeat_test:
        sources.add("hmmt/repeats.py")
    invocation["code_sha256"] = {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
                                 for name in sorted(sources)}
    manifest["runs"].append(invocation)
    manifest["model_registry_entry"] = cfg
    api.atomic_json(path, manifest)
    run = runner(args, cfg, metadata, key, mock_responder=partial(mock_response, prompt=args.prompt))
    try:
        errors = api.run_jobs(run, jobs, {"joint": out / TRIAL_FILE})
    finally:
        invocation["ended"] = api.now()
        if run.fatal:
            invocation["error"] = run.fatal
        if run.snapshot_mismatch:
            manifest["snapshot_mismatch"] = run.snapshot_mismatch
        api.atomic_json(path, manifest)
    usage()
    if run.fatal:
        print("Stopped: " + run.fatal, file=sys.stderr)
    return int(bool(errors or run.fatal or terminal))


def validate(out, cfg, all_items, items, design, prompt=study.WITH_CONFIDENCE, *, runner=OneShotRun):
    manifest = api.read_json(out / "manifest.json")
    if not isinstance(manifest.get("mock"), bool):
        raise ValueError("missing run mode in manifest")
    check_manifest(manifest, dict(design, mock=manifest["mock"]), previous_efforts=runner.previous_efforts)
    print("Validating " + ("mock" if manifest["mock"] else "live") + " results.")
    trials = read_trials(out)
    efforts = design["efforts"]
    allowed = {f"{item.trial_id}|{effort}" for item in all_items for effort in manifest["efforts"]}
    unexpected = trials.keys() - allowed
    if unexpected:
        raise ValueError(f"unexpected trial key {min(unexpected)}")
    incomplete = False
    for effort in efforts:
        counts = Counter()
        for item in items:
            key = f"{item.trial_id}|{effort}"
            record = trials.get(key)
            if record is None:
                continue
            counts["present"] += 1
            saved = api.read_json(out / "raw" / effort / f"{item.trial_id}.joint.json")
            body = runner.request(cfg, effort, messages(item, prompt), cfg["max_solve"])
            if saved.get("request") != body or saved.get("request_sha256") != api.request_sha256(body):
                raise ValueError(f"{key}: saved request differs from the frozen one-shot request")
            reply = record["reply"]
            if "response" in saved:
                mismatch = runner.model_mismatch(cfg, saved["response"])
                if mismatch:
                    raise ValueError(f"{key}: {mismatch}")
                raw_reply = api.parse_response(saved["response"], saved["seconds"])
                if raw_reply != reply:
                    raise ValueError(f"{key}: recorded reply differs from the raw API response")
            elif not (reply["error"] and saved.get("transport_errors")):
                raise ValueError(f"{key}: missing raw response")
            expected = dict(score(reply, item, prompt), **item.trial_fields(), effort=effort, schema=design["schema"],
                            model=design["model"], model_id=reply.get("model_id", cfg["model_id"]), error=reply["error"])
            if any(record.get(k) != v for k, v in expected.items()):
                raise ValueError(f"{key}: recorded fields differ from the item, request, or reply")
            counts["errors"] += int(bool(record["error"]))
            counts["review"] += int(bool(record["review_flags"]))
        print(f"{effort}: {counts['present']}/{len(items)} trials, {counts['errors']} API errors, "
              f"{counts['review']} flagged for review.")
        incomplete |= counts["present"] != len(items) or bool(counts["errors"])
    if not incomplete and design["schema"] == repeats.SCHEMA:
        repeats.print_summary(trials[f"{item.trial_id}|{effort}"] for item in items for effort in efforts)
    return int(incomplete)


def main(argv=None, *, dataset=study, runner=OneShotRun):
    parser = argparse.ArgumentParser(description=f"Run the one-shot {dataset.NAME} LOCK/VERIFY study with {runner.model_id}.")
    parser.set_defaults(repeat_test=False, difficulty=None, edition=None, prompt=study.WITH_CONFIDENCE)
    edition_snapshots = getattr(dataset, "EDITION_SNAPSHOTS", {})
    if edition_snapshots:
        parser.add_argument("--edition", choices=edition_snapshots,
                            help="run a single monthly release (default: the combined dataset)")
    no_confidence = getattr(dataset, "NO_CONFIDENCE_PROMPT", None)
    if no_confidence is not None:
        parser.add_argument("--no-confidence", action="store_const", dest="prompt", const=no_confidence,
                            help="ask for the mathematical answer and LOCK/VERIFY choice without a confidence rating")
    luna_hmmt = dataset is study and runner is OneShotRun
    if luna_hmmt:
        parser.add_argument("--repeat-test", action="store_true",
                            help="run 10 fresh trials per effort on five fixed, randomly sampled HMMT problems")
    if dataset.DIFFICULTIES:
        parser.add_argument("--difficulty", type=int, choices=dataset.DIFFICULTIES, required=True,
                            help="benchmark difficulty level to run or validate")
    parser.add_argument("--model", choices=[runner.model_key], default=runner.model_key)
    default_levels = ",".join(runner.default_efforts or getattr(dataset, "DEFAULT_EFFORTS", study.EFFORTS))
    selectable = getattr(dataset, "SELECTABLE_EFFORTS", ())
    levels_help = (f"comma-separated efforts from {','.join(selectable)} (default: {default_levels})"
                   if selectable else f"fixed study efforts (default: {default_levels})")
    fixed_plans = [default_levels]
    if luna_hmmt:
        fixed_plans = [",".join(plan) for plan in study.LUNA_EFFORT_PLANS]
        levels_help = f"use {default_levels} (default), medium, or {','.join(study.COMPARISON_EFFORTS)}"
    elif runner.previous_efforts:
        previous_levels = ",".join(runner.previous_efforts)
        fixed_plans.append(previous_levels)
        levels_help += f", or {previous_levels} for the earlier plan"
    parser.add_argument("--levels", metavar="LEVELS", choices=None if selectable else fixed_plans,
                        default=default_levels, help=levels_help)
    parser.add_argument("--out", type=Path, help="dedicated results directory, separate for live and mock runs")
    parser.add_argument("--limit", type=int, help="use the first N problems at each selected effort")
    parser.add_argument("--person", default=getpass.getuser())
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--retries", type=int, default=0, help="extra transient transport attempts only (default 0)")
    parser.add_argument("--timeout", type=int, default=1200)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--estimate-only", action="store_true", help="offline fresh-run size and illustrative cost")
    mode.add_argument("--mock", action="store_true", help="use synthetic replies without a key or network access")
    mode.add_argument("--validate-only", action="store_true", help="offline check of the selected trials and raw requests")
    args = parser.parse_args(argv)
    efforts = [level.strip() for level in args.levels.split(",")]
    if args.repeat_test and tuple(efforts) != study.EFFORTS:
        parser.error("--repeat-test uses the original none,low,high efforts")
    if selectable and (len(set(efforts)) != len(efforts) or not set(efforts).issubset(selectable)):
        parser.error("--levels must list distinct efforts from " + ",".join(selectable))
    if min(args.workers, args.timeout) < 1 or args.retries < 0 or (args.limit is not None and args.limit < 1):
        parser.error("workers, timeout, and limit must be positive; retries must be nonnegative")
    if not args.estimate_only and args.out is None:
        parser.error("supply --out for results")
    try:
        cfg = api.read_json(ROOT / "configs" / "models.json")[args.model]
        if cfg["provider"] != runner.backend or cfg["model_id"] != runner.model_id or not set(efforts).issubset(cfg["levels"]):
            raise ValueError(f"the {args.model} registry entry must match the provider, model and selected efforts")
        label = dataset.NAME
        design = identity(cfg, args.mock, dataset, args.difficulty, args.prompt, efforts=efforts, runner=runner)
        if args.edition is None:
            all_items = dataset.load_problems()
        else:
            snapshot_path, snapshot_hash = edition_snapshots[args.edition]
            all_items = dataset.load_problems(snapshot_path, snapshot_hash)
            design.update(edition=args.edition, data_sha256=snapshot_hash)
            label += f" edition {args.edition}"
        if args.difficulty is not None:
            all_items = [item for item in all_items if item.difficulty == args.difficulty]
            label += f" Level {args.difficulty}"
        if not args.prompt.confidence_requested:
            label += " without stated confidence"
        repetitions = 1
        if args.repeat_test:
            all_items = repeats.sample(all_items)
            repetitions = repeats.REPETITIONS
            design.update(schema=repeats.SCHEMA, selection_seed=repeats.SEED, repetitions_per_problem=repetitions,
                          selected_problem_ids=[item.id for item in all_items])
            label += " repeat test"
        args.schema = design["schema"]
        items = all_items[:args.limit]
        print(f"{cfg['model_id']} | {label} one-shot | reasoning effort: {', '.join(efforts)}")
        if args.estimate_only:
            estimate(items, cfg, repetitions, efforts=efforts)
            return 0
        if args.repeat_test:
            all_items = repeats.expand(all_items)
            items = repeats.expand(items)
        if args.validate_only:
            return validate(args.out, cfg, all_items, items, design, args.prompt, runner=runner)
        with api.exclusive_output(args.out):
            return run_selected(args, cfg, items, dataset, design, runner)
    except (OSError, ValueError, KeyError) as exc:
        print(f"{dataset.NAME} runner: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
