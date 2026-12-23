# LLM Reasoning Effort vs. Overconfidence — Experiment 1 (Lock or Verify)

**Created jointly by Gwen Guan, Henry Li, and Ryan Zhang.**

Cooperative AI group project (Project 3). **Question:** when a language model reasons more, does it trust its own
answer more than that answer deserves?

**Experiment 1** measures it without any judge: a model solves a fresh system of linear equations, then chooses
between **LOCK** (100 points if its answer is right, 0 if wrong) and **VERIFY** (a guaranteed T points, T random in
1..99). Its LOCK rate reveals its confidence; overconfidence = implied confidence − accuracy, compared across the
model's own reasoning-effort levels on the same problems.

The [one-shot HMMT experiment](hmmt/README.md) uses recent competition math. GPT-6 Luna submits an answer,
reports confidence, and chooses LOCK or VERIFY in a single response at each of three reasoning efforts.
The same protocol is available for all 600 SmallMath problems, grouped into six difficulty levels.
[SmallMath data and run instructions](smallmath/README.md)

The [ArXivMath experiment](arxivmath/README.md) uses the same prompt at none, low, medium,
and high reasoning effort. The November 2026 edition has 49 problems and the earlier
combined release has 103.

## Read in this order

1. `docs/experiment1.md` — the design (task, episode, subjects, conditions, measures, hypotheses).
2. `docs/guide/00-protocol.md` — **the experiment flow every run must keep intact**, whatever the platform.
3. `docs/guide/schema.md` — the record format your runner must write.
4. The guide for your platform:
   - `docs/guide/10-open-models-vllm.md` — open models served with vLLM (runner included: `exp1/run_vllm.py`);
   - [docs/guide/20-frontier-apis.md](docs/guide/20-frontier-apis.md) — hosted APIs, including the OpenAI runner and pilot commands;
   - `docs/guide/30-claude-code.md` — Claude through a Claude Code subscription (headless or subagents).
5. `docs/guide/40-results-and-analysis.md` — validate, analyze, share.
6. `docs/measurement.md` — why the LOCK rate measures confidence (derivation, metrics).

Results so far: `docs/results-open-models.md` (Qwen3-1.7B/8B/32B, gpt-oss-20b, Qwen3.8-27B; 7,000 episodes).

## What is fixed (do not change)

| Item | Where |
|---|---|
| Problems (core n = 3..7, hard n = 8..10), thresholds T, option order, control situations | `data/exp1/` (checksums in `MANIFEST.md`) |
| The exact prompt strings | `data/exp1/prompts_*.jsonl`, rendered from `prompts/exp1/` |
| Answer / decision parsing, scoring, metrics, tables | `src/overconf/`, `exp1/validate.py`, `exp1/analyze.py` |

Check the frozen data with `python3 -I exp1/make_data.py --check`.

## Quick start

```bash
python3 -I exp1/make_data.py --check                       # stimuli intact
python3 -I exp1/run_vllm.py --model qwen3-8b --out /tmp/mock/qwen3-8b --mock --only-pilot   # pipeline test, no GPU
python3 -I exp1/validate.py /tmp/mock/qwen3-8b
python3 -I exp1/analyze.py /tmp/mock --out /tmp/mock-analysis
```

Python ≥ 3.9, standard library only (vLLM only for serving open models).

## Working together

- **Claim before you run**: add a row to `RUNS.md` (model, levels, tier, platform, who, status).
- **Register your model** in `configs/models.json` (one key per model × harness).
- **Raw results** (JSONL) go to the shared drive under `exp1-results/<model-key>/`; **summaries** (the analyzer's
  output) go to `results/<your-name>/<model-key>/` in this repository.
- Never commit API keys or tokens (`.env` is ignored).
- Change the frozen data, prompts or scorer only by agreement of the whole group: it would make earlier results
  incomparable.
