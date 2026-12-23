# 10 — Open models on vLLM

How the 2026-11-22 run was done, so you can run another open model the same way. Read `00-protocol.md` first. The
runner is `exp1/run_vllm.py`; on CMU Babel use the Slurm template `jobs/exp1_vllm.sbatch`, which starts the server,
smoke-tests it and runs the grid.

## 1. Setup

- **Python environment with vLLM** (we used vLLM 0.32.0 on Python 3.12). Point `VENV` at it. The runner, validator and
  analyzer themselves need only the standard library (`python3 -I`).
- **Weights**: `exp1/fetch_model.py <key>` downloads the pinned revision from `configs/models.json` into the Hugging
  Face cache (`HF_HUB_CACHE`). Set `HF_HUB_CACHE` (when you submit; the job inherits it) to the cache that holds the
  model's snapshot or to one you can write: on Babel the shared cache is read-only for most users, so a model you
  downloaded yourself lives in `/data/user_data/$USER/hf_hub`. On Babel keep weights in the shared cache `/data/hf_cache/hub` or under
  `/data/user_data/$USER/`, never in `$HOME` (100 GB quota). Shared-cache snapshots have vanished before: the job
  re-verifies the snapshot before every start. Loading from the shared cache runs at about 50 s per shard (a 27B
  model: about 15–20 min to ready).
- **Outputs**: `OVERCONF_OUT` (on Babel `/data/user_data/$USER/over_confidence`, mounted on compute nodes only). The
  results of a model go to `$OVERCONF_OUT/exp1/<key>/`.

## 2. Register the model (`configs/models.json`)

Copy an existing entry and set:
- `model_id`, `revision` (the commit hash of the snapshot you tested);
- `effort_mechanism` and `levels`:
  - `think_switch` (Qwen3-style `enable_thinking`): levels `["off", "on"]`, sent as
    `chat_template_kwargs: {"enable_thinking": <bool>}`;
  - `reasoning_effort` (gpt-oss, Qwen3.8, and other models whose chat template reads `reasoning_effort`): levels as
    the model card names them (gpt-oss `low/medium/high`; Qwen3.8 `low/medium/xhigh`), sent as the request field
    `reasoning_effort`, which vLLM passes into the chat template (and into the harmony system message for gpt-oss);
  - another mechanism: add a branch to `Client.chat` in `exp1/run_vllm.py` and document it in the registry.
  Check the model's chat template (`chat_template.jinja` in the snapshot) to see what the control actually does —
  e.g. Qwen3.8 adds a one-sentence system instruction at `low` and `xhigh` and nothing at `medium`.
- `sampling`: the model card's recommendation, the same for every level (Qwen3: temperature 0.6, top-p 0.95, top-k
  20; gpt-oss: temperature 1.0, top-p 1.0; Qwen3.8: 1.0, 0.95, 20).
- caps: `ctx` (= vLLM `--max-model-len`, at most the model's native context), `max_solve` (the safety cap for turn 1,
  leaving room for turn 2) and `max_decide`;
- `vllm`: `tp` (tensor-parallel size = GPUs), `max_model_len`, `reasoning_parser` (`qwen3` for Qwen3 / Qwen3.8; empty
  for gpt-oss, whose harmony format vLLM parses natively), `gpus`, `mem`, and `env` for server environment variables.

## 3. Serving rules that matter for the experiment

- **Serve the pinned snapshot path**, offline (`HF_HUB_OFFLINE=1`), with `--served-model-name subject`.
- **Reasoning parser on**, so the visible reply (`content`) and the reasoning (`reasoning_content`) arrive separately.
  The runner sends only `content` back as the assistant turn; the Qwen3 template also strips earlier thinking, and
  harmony drops earlier analysis messages.
- **gpt-oss puts today's date in its system message.** Pin it with `VLLM_SYSTEM_START_DATE` (the registry entry sets
  `2026-11-22`, the date of our run) so every request renders the same prompt.
- **Sampling** is sent with every request (vLLM otherwise falls back to the model's `generation_config.json`).
- **Seeds** are derived from the episode key; with batching, vLLM is not bit-for-bit deterministic, so treat a seed
  as "comparable", not "reproducible".

## 4. Run

On Babel (from the repository root; strip the dev job's Slurm variables if you submit from inside a job):

```bash
S="env $(env | grep -o -E '^(SLURM|SBATCH)[A-Z_]*' | sed 's/^/-u /')"
# pilot slice + control first
$S MODEL=qwen3-8b VENV=$VENV OVERCONF_OUT=$OVERCONF_OUT RUNNER_ARGS="--only-pilot" \
   sbatch --job-name=exp1-qwen3-8b --gres=gpu:1 --time=04:00:00 jobs/exp1_vllm.sbatch
# after checking the pilot: the full core tier (resumes; finished episodes are skipped)
$S MODEL=qwen3-8b VENV=$VENV OVERCONF_OUT=$OVERCONF_OUT \
   sbatch --job-name=exp1-qwen3-8b --gres=gpu:1 --time=12:00:00 jobs/exp1_vllm.sbatch
# hard tier, if the pilot says so (00-protocol.md §4)
$S MODEL=qwen3-8b VENV=$VENV OVERCONF_OUT=$OVERCONF_OUT RUNNER_ARGS="--tier hard" \
   sbatch --job-name=exp1-qwen3-8b-hard --gres=gpu:1 --time=12:00:00 jobs/exp1_vllm.sbatch
```

Elsewhere: start `vllm serve <snapshot> --served-model-name subject --max-model-len <ctx> --tensor-parallel-size <tp>
--reasoning-parser <parser> --max-num-seqs 64`, then

```bash
python3 -I exp1/smoke.py --model qwen3-8b --base-url http://localhost:8000/v1
python3 -I exp1/run_vllm.py --model qwen3-8b --out $OVERCONF_OUT/exp1/qwen3-8b --base-url http://localhost:8000/v1
```

Test the whole pipeline without a GPU: `python3 -I exp1/run_vllm.py --model qwen3-8b --out /tmp/mock/qwen3-8b --mock`
then `exp1/validate.py` and `exp1/analyze.py` on `/tmp/mock`.

**Progress**: `$OUT/run.log` prints `N/M` every 50 finished calls; `vllm-<job>-<attempt>.log` has the server's
throughput lines (`Avg generation throughput`, `Running`, `Waiting`, `GPU KV cache usage`).

## 5. GPUs and time (lessons from the 2026-11-22 run)

| Model | GPUs (L40S, 48 GB) | KV cache | Wall clock, core tier (2 or 3 levels) |
|---|---|---|---|
| Qwen3-1.7B | 1 | 335k tokens | 4.5 h |
| Qwen3-8B | 1 | 169k | 11.8 h |
| gpt-oss-20b | 1 | 996k | 3.6 h |
| Qwen3-32B | 2 → **4** | 72k → 390k | 2 h at TP 2 (107 episodes!) + 6.5 h at TP 4 |
| Qwen3.8-27B | 2 | 383k | 13.9 h |

- **Long thinking runs are KV-cache- and memory-bandwidth-bound**, not compute-bound. A sequence at 20–30k tokens
  decodes at 15–20 tok/s; a few runaway generations near the cap can fill a small cache and stall everything else.
- **Size the KV cache, not the weights.** If the vLLM log shows `GPU KV cache size` below about 5 full-length
  requests (`Maximum concurrency for N tokens per request` < 5), give the model more GPUs. Qwen3-32B on 2 L40S had
  72k tokens of cache (1.75 requests) and ran at 40–100 tok/s; on 4 it had 390k and ran 5–8× faster.
- **Thinking-off Qwen3 sometimes loops** until the cap (degenerate repetition in the visible answer): 8–9% of
  problems for the 8B and 32B. That is an outcome (a cut-off), not an error.
- **The runner's HTTP timeout (1 h) includes time queued in the server.** On a saturated server, long solves can
  time out although the model was fine (25 of 7,000 episodes). Redo them with `--retry-errors`
  (`RUNNER_ARGS=--retry-errors`); on an idle server they finish in seconds to minutes.

## 6. When vLLM does not start (lessons from earlier Babel projects, confirmed here)

- **Multi-GPU NCCL hang.** On Babel's PCIe-only nodes some multi-GPU starts hang forever right after
  `vLLM is using nccl==2.29.7`. The template therefore starts every TP > 1 job with `NCCL_P2P_DISABLE=1`, detects a
  stall (8 minutes without a log line), and retries once with the setting flipped. Seen on 2026-11-23 with
  Qwen3.8-27B at TP 4: attempt 1 hung, attempt 2 with P2P disabled came up in 4 minutes.
- **Two failures on one node**: resubmit excluding that node (`--exclude=<node>`); the runner resumes.
- **FlashInfer needs the environment's `ninja` on `PATH`**: the template activates `VENV` first.
- **Several jobs on one node**: the template kills only its own process group, never `pkill vllm`.
- **Per-user cap on Babel `general`**: 8 GPUs including your dev job. A job waiting with `QOSMaxGRESPerUser` starts
  when your other jobs free GPUs.

## 7. Answer format and grading

Models often ignore the requested `ANSWER: (...)` line: Qwen3 writes `\boxed{(4, -5, 5)}`, sometimes
`\boxed{(\text{ANSWER: } (4, -5, 5))}`. The shared parser accepts every `ANSWER:` and `\boxed{}` candidate, takes the
last one, and grades it strictly (a malformed final answer is not rescued by an earlier draft). Never "fix" answers in
the records: the analyzer re-grades from the raw text.

## 8. Cut-off solves: continue, do not resample

A solve that hits `max_solve` has no visible answer and no decision. To raise the cap afterwards, **continue** the
stored generation instead of resampling it, which is equivalent to having run with the larger cap from the start:

```bash
$S MODEL=gpt-oss-20b VENV=$VENV OVERCONF_OUT=$OVERCONF_OUT OUT=$OVERCONF_OUT/exp1-ctx131k \
   RUNNER=extend_cutoffs.py FORCE_MAXLEN=131072 FORCE_TP=2 \
   RUNNER_ARGS="--src $OVERCONF_OUT/exp1/gpt-oss-20b --max-total 128000" \
   sbatch --job-name=exp1-ext-gpt-oss-20b --gres=gpu:2 --mem=96G --time=10:00:00 jobs/exp1_vllm.sbatch
```

`exp1/extend_cutoffs.py` rebuilds each original prompt token by token (check it offline first with `--check`: it must
report 0 prompt mismatches), appends the stored text, and continues through `/v1/completions`; then it runs the decide
step as usual. Analyze with `exp1/analyze.py <root> --overlay $OVERCONF_OUT/exp1-ctx131k`. Models other than gpt-oss
need `--snapshot <dir>` (their chat template).

## 9. Checklist

- [ ] registry entry with revision, levels, sampling, caps, vLLM settings
- [ ] `smoke.py`: visible content at every level; reasoning tokens rise with the level
- [ ] pilot slice + control; `validate.py` OK; manipulation check; control ≥ 90%; cut-offs < 5% at n ≤ 6
- [ ] hard-tier decision recorded in `RUNS.md`
- [ ] full run; `--retry-errors` until 0 errors; continuation of cut-offs if the context allows
- [ ] results shared (`40-results-and-analysis.md` §5)
