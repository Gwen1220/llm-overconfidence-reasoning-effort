# HMMT on open models — 2026-12-09

**Question.** The team moved the Lock-or-Verify study from linear systems to competition math (HMMT, 93 problems,
`hmmt/README.md`). Same measurement, two changes: the questions, and the prompt also asks for a stated confidence
(`CONFIDENCE: <0–100>`). This folder runs it on the open models, in two designs:

- **Single turn** (`--design one`): the team's frozen one-shot prompt (`hmmt/prompt.txt`). One reply gives the answer,
  the stated confidence and LOCK / VERIFY. Records have the team's trial fields, so they pool with the API runs.
- **Two turns, 2 × 2** (`--design two`): turn 1 solves (`hmmt/prompt_solve.txt`); turn 2 is the offer
  (`hmmt/prompt_offer.txt`) after the visible turn-1 reply. Every solve level is crossed with every decide level
  (lowest and highest level of each model), to separate the effect of reasoning in each step.
  **The two-turn prompt files are drafts** (option lines copied from the team's one-shot prompt); the team has to agree
  on them before the full run, because the API runs must use the same text.

Problems, offers T and the answer key are the team's frozen snapshot (`data/hmmt/matharena.json`, checked by SHA-256).
Runner: `hmmt/run_vllm.py` (uses the Experiment 1 vLLM client and job script). One sample per problem and level.
Output caps are safety caps: 120,000 tokens at a 131k context (gpt-oss-20b, Qwen3.8-27B), 40,000 at Qwen3's 40,960
context; the decide step of the two-turn design has the same cap as the solve step (LOG Step 39).
Grading: `hmmt/study.py` settles exact and rational matches; other answers are flagged for review (not done yet).

## Run (Babel, from the repository root)

```bash
S="env $(env | grep -o -E '^(SLURM|SBATCH)[A-Z_]*' | sed 's/^/-u /')"; O=$OVERCONF_OUT; R=../hmmt/run_vllm.py; B=$O/hmmt-open-2026-12-09
# pilot: --stride 9 = 11 problems spread over the three editions; drop it for all 93 (finished keys are skipped)
$S MODEL=gpt-oss-20b VENV=$VENV OVERCONF_OUT=$O OUT=$B/one RUNNER=$R FORCE_MAXLEN=131072 HF_HUB_CACHE=/data/user_data/$USER/hf_hub \
  RUNNER_ARGS="--design one --levels low,medium,high --max-tokens 120000 --ctx 131072 --stride 9" \
  sbatch --job-name=hmmt-one-gpt-oss-20b --gres=gpu:1 --mem=64G --time=02:00:00 jobs/exp1_vllm.sbatch
$S MODEL=gpt-oss-20b VENV=$VENV OVERCONF_OUT=$O OUT=$B/two RUNNER=$R FORCE_MAXLEN=131072 HF_HUB_CACHE=/data/user_data/$USER/hf_hub \
  RUNNER_ARGS="--design two --levels low,high --max-tokens 120000 --ctx 131072 --stride 9" \
  sbatch --job-name=hmmt-two-gpt-oss-20b --gres=gpu:1 --mem=64G --time=03:00:00 jobs/exp1_vllm.sbatch
$S MODEL=qwen3-8b VENV=$VENV OVERCONF_OUT=$O OUT=$B/one RUNNER=$R HF_HUB_CACHE=/data/user_data/$USER/hf_hub \
  RUNNER_ARGS="--design one --levels off,on --max-tokens 40000 --ctx 40960 --stride 9" \
  sbatch --job-name=hmmt-one-qwen3-8b --gres=gpu:1 --mem=64G --time=02:00:00 jobs/exp1_vllm.sbatch
```

Output: `$OVERCONF_OUT/hmmt-open-2026-12-09/{one,two}/<model>/` (`trials.jsonl`; or `solves.jsonl` and `twoturn.jsonl`;
`manifest.json`; `run.log`). Offline test: `python3 -I hmmt/run_vllm.py --mock --design two --model qwen3-8b --levels
off,on --max-tokens 1000 --ctx 40960 --limit 2 --out /tmp/hmmt-mock/qwen3-8b`.

## Full grid

```bash
OVERCONF_OUT=... VENV=... bash experiments/hmmt-open-2026-12-09/submit_grid.sh            # all 8 jobs
OVERCONF_OUT=... VENV=... bash experiments/hmmt-open-2026-12-09/submit_grid.sh 'two-qwen3-8b'  # a subset (resumes)
python3 -I hmmt/readout.py $OVERCONF_OUT/hmmt-open-2026-12-09/one/gpt-oss-20b                 # readout of one run
```

## Status
- 2026-12-09: pilot jobs 11453927 (gpt-oss-20b, single turn), 11453928 (gpt-oss-20b, two-turn 2 × 2),
  11453929 (Qwen3-8B, single turn). Results: LOG.
- 2026-12-09: pilots done (LOG Step 38). Full grid submitted: single turn 11454130 (Qwen3-8B), 11454131 (Qwen3-32B),
  11454148 (gpt-oss-20b), 11454146 (Qwen3.8-27B); two-turn 11454318 (Qwen3-8B; replaces 11454144), 11454145
  (Qwen3-32B), 11454149 (gpt-oss-20b), 11454147 (Qwen3.8-27B).
- 2026-12-09, later: the two-turn offer text was revised once (LOG Step 40; first version in `prompt_offer_v1.txt`,
  its pilot output in `$OVERCONF_OUT/hmmt-open-2026-12-09/two-offer-v1/`). Two-turn jobs now: 11454466 (gpt-oss-20b
  re-test on 11 problems), then 11454676 (gpt-oss-20b), 11454673 (Qwen3-8B), 11454674 (Qwen3-32B), 11454675
  (Qwen3.8-27B). Known limits: with thinking on, the Qwen3 models often skip the bet in the single-turn prompt; at
  decide level high, gpt-oss-20b often re-solves and replies with a solution instead of the bet. Every cell is
  reported with its number of decisions.
- 2026-12-09, night: all runs except Qwen3.8-27B two-turn are finished and graded (LOG Steps 42–44).
  `summarize.sh` → `results.md`; `summary_tables.py` → `summary-tables.md` (open models and the team's GPT-6 Luna runs
  in one format); `contrasts.py` → `contrasts.md` (paired effects, right / wrong answers, format effect). Team
  summary: `docs/hmmt-findings-2026-12-09.md`, rebuilt with
  `cat summary-tables.md contrasts.md > all.md; python3 -I ../single-turn-pilot-2026-11-23/fill_doc.py summary-doc-template.md all.md ../../docs/hmmt-findings-2026-12-09.md`.
- 2026-12-09, late: the tables and the team summary lead with the LOCK-implied measure (LOG Step 46). Prepared and
  not run: the decide step without the confidence question (`hmmt/prompt_offer_noconf.txt`, `submit_noconf.sh`,
  output `two-noconf/<model>/`), to test whether stating a confidence changes the bet.
- 2026-12-10: `build_doc.sh` regenerates all tables (`summary_tables.py`, `contrasts.py`, `always_wrong.py`,
  `noconf_tables.py`) and the team doc. Qwen3-8B without the confidence question is done (LOG Step 49); the other
  three models are running.
- 2026-12-10: prepared for the team repository (LOG Step 50). `export_records.py` writes a compact copy of the
  finished records (no hidden reasoning) for the team drive; with `HMMT_OPEN_RECORDS=<that folder>` the table scripts
  and `build_doc.sh` run without the raw run directories.
- 2026-12-10, 03:00: every run is finished (8 grid runs, 4 runs without the confidence question; LOG Steps 52–54).
  `check_doc.py` checks the numbers quoted in the team doc against its tables.
