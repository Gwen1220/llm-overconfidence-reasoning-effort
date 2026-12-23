# exp1/ — Experiment 1 tools

| Script | What it does |
|---|---|
| `make_data.py --check` | regenerates the frozen stimuli in memory and checks them byte for byte against `data/exp1/` |
| `run_vllm.py` | runner for open models served by vLLM (`docs/guide/10-open-models-vllm.md`); `--mock` tests the pipeline without a GPU |
| `run_openai.py` | OpenAI Responses API runner. The [first pilot](../docs/guide/20-frontier-apis.md#32-openai) runs GPT-6 Luna at `none`, `low`, and `high`. |
| `smoke.py` | one tiny request per effort level against a running server |
| `fetch_model.py` | fetches / verifies a pinned snapshot from `configs/models.json` |
| `extend_cutoffs.py` | continues solves cut off by the safety cap to a larger cap (vLLM; `--check` verifies prompt reconstruction offline) |
| `validate.py` | checks a result directory against the schema and the frozen plan (`docs/guide/schema.md`) |
| `analyze.py` | scores every result with the shared parser and writes `results.md`, `cells.csv`, `effects.csv`, `tables.md` |

All need only the Python standard library (`python3 -I …`), except the vLLM server itself, `fetch_model.py`
(`huggingface_hub`) and `extend_cutoffs.py` (vLLM's environment). The Babel Slurm template is `jobs/exp1_vllm.sbatch`.

Typical sequence for a new vLLM model:

```bash
python3 -I exp1/make_data.py --check
# register the model in configs/models.json, then (Babel):
MODEL=<key> VENV=<vllm env> OVERCONF_OUT=<out> RUNNER_ARGS=--only-pilot sbatch --gres=gpu:<k> --time=04:00:00 jobs/exp1_vllm.sbatch
python3 -I exp1/validate.py $OVERCONF_OUT/exp1/<key>
python3 -I exp1/analyze.py $OVERCONF_OUT/exp1 --out analysis/ --models <key>
# full run: the same sbatch line without RUNNER_ARGS (it resumes)
```
