# Ryan’s OpenAI results

## Experiment 1

Ryan ran GPT-6 Luna and GPT-6.2 Sol on the frozen Experiment 1 problems on November 23, 2026. Both stages of each math episode used the same explicit reasoning effort.

| Model | Efforts | Core math episodes | Core controls | Hard math episodes | Archived API responses |
|---|---|---:|---:|---:|---:|
| [GPT-6 Luna](gpt-6-luna-api/results.md) | none, low, high | 1,500 | 600 | — | 3,600 |
| [GPT-6.2 Sol](gpt-6.2-sol-api/results.md) | low, high | 1,000 | 400 | 600 | 3,600 |

The reports at the top of each model directory cover all 500 core problems per selected effort. The core pilot used the first 20 problems at each of five sizes and all 200 controls per effort. The Sol hard pilot used 20 problems each at 8, 9, and 10 variables and reused the core controls. [Luna core pilot](gpt-6-luna-api/pilot-2026-11-23/results.md) · [Sol core pilot](gpt-6.2-sol-api/pilot-2026-11-23/results.md) · [Sol hard pilot](gpt-6.2-sol-api/hard-pilot-2026-11-23/results.md)

Each model directory contains the run manifest, math episodes, control records and individual API responses under `raw/<effort>/`. The archive retains visible replies, reported token usage, reasoning-token counts, request hashes, sampled request bodies and recorded transport errors. The publication omits the provider’s opaque `encrypted_content` fields. The runner reads `OPENAI_API_KEY` from the process environment.

Run these checks from the repository root to validate the published records offline.

```bash
python3 -I exp1/make_data.py --check
python3 -I exp1/validate.py results/ryan/gpt-6-luna-api --tier core
python3 -I exp1/validate.py results/ryan/gpt-6.2-sol-api --tier core --strict
python3 -I exp1/validate.py results/ryan/gpt-6.2-sol-api --tier hard
```

Luna’s validator also displays registered efforts outside the study selection. Guan ran the remaining 240 hard problems per Sol effort on 2026-12-06/07, completing the full hard tier (300 per effort). [Sol full hard tier](gpt-6.2-sol-api/hard-full-2026-12-06/README.md)

## One-shot HMMT

Luna answered 93 HMMT problems at each of three efforts. The report compares accuracy with self-reported confidence and links the original replies and reviewed grades. [HMMT results](hmmt/gpt-6-luna-api/README.md)
