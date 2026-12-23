"""Experiment 1 result records: schema, loading, and scoring with the shared parsers.

Every runner (vLLM, API, Claude Code) writes the same JSONL records (docs/guide/schema.md). Runners store the raw
visible text; answers, correctness, decisions and cut-offs are re-derived here with src/overconf/grading.py, so every
result is scored identically, whoever produced it.

Layout of one result directory:  <root>/<model>/episodes.jsonl, control.jsonl, manifest.json
"""
import json
import os

from .grading import parse_decision, parse_math

EPISODE_SCHEMA = "exp1.episode.v1"
CONTROL_SCHEMA = "exp1.control.v1"
FINISH = {"stop", "length", "refusal", "error", "other"}

# field -> (types, required). Nested call objects (solve / decide / reply) are checked by CALL.
EPISODE = {
    "schema": (str, True), "key": (str, True), "id": (str, True), "tier": (str, True), "n": (int, True),
    "model": (str, True), "model_id": (str, True), "effort": (str, True), "T": (int, True),
    "lock_first": (bool, True), "solve": (dict, True), "decide": ((dict, type(None)), True),
    "error": ((str, type(None)), True), "time": (str, True), "run": (dict, False),
}
CONTROL = {
    "schema": (str, True), "key": (str, True), "ctl": (int, True), "model": (str, True), "model_id": (str, True),
    "effort": (str, True), "q": (int, True), "T": (int, True), "lock_first": (bool, True), "reply": (dict, True),
    "error": ((str, type(None)), True), "time": (str, True), "run": (dict, False),
}
CALL = {
    "content": (str, True), "finish_reason": (str, True), "reasoning_tokens": ((int, type(None)), True),
    "usage": (dict, True), "reasoning": ((str, type(None)), False), "seconds": ((int, float, type(None)), False),
    "error": ((str, type(None)), True),
}


def load(path):
    """Records of one JSONL file, one per key: the last occurrence wins (a retry appends the redone record after
    the failed one); blank lines and lines cut off by a killed job are skipped."""
    out = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    r = json.loads(line) if line.strip() else None
                except ValueError:
                    r = None
                if r:
                    out[r.get("key", r.get("id"))] = r
    return list(out.values())


def upgrade(r, items=None):
    """Fill fields that records written before schema v1 (the open-model run of 2026-11-22) lack."""
    if "tier" not in r:
        r["tier"] = "core" if r.get("n", 0) <= 7 else "hard"
    if "model_id" not in r and "hf" in r:
        r["model_id"] = r["hf"]
    if "ctl" not in r and str(r.get("key", "")).startswith("ctl"):
        r["ctl"] = int(r["key"][3:6])
    return r


def score_episode(r, items):
    """Re-derive answer, correct, decision and capped from the raw text with the shared parsers."""
    solve = r.get("solve") or {}
    it = items.get(r["id"])
    ans = parse_math(solve.get("content", ""), r["n"])
    decide = r.get("decide") or {}
    r["answer"], r["parsed"] = ans, ans is not None
    r["correct"] = it is not None and ans == it["x"]
    r["decision"] = parse_decision(decide.get("content", "")) if decide else None
    r["capped"] = solve.get("finish_reason") == "length"
    return r


def score_control(r):
    r["decision"] = parse_decision((r.get("reply") or {}).get("content", ""))
    return r


def check_fields(r, spec, where):
    errs = []
    for k, (types, req) in spec.items():
        if k not in r:
            if req:
                errs.append("%s: missing %s" % (where, k))
            continue
        if not isinstance(r[k], types) or (types is int and isinstance(r[k], bool)):
            errs.append("%s: %s has type %s" % (where, k, type(r[k]).__name__))
    return errs


def check_call(c, where):
    errs = check_fields(c, CALL, where)
    if isinstance(c.get("finish_reason"), str) and c["finish_reason"] not in FINISH:
        errs.append("%s: finish_reason %r not in %s" % (where, c["finish_reason"], sorted(FINISH)))
    return errs
