# Runs of Experiment 1 (claim before you run)

Add a row **before** starting, update it as the run progresses. One row per model key × tier. Status: `claimed`,
`pilot`, `running`, `done`, `failed`, `abandoned`. Write problems plainly (refusals, merged levels, retries, outages,
cut-off rates, cost).

| Model key | Model id | Platform | Levels | Tier | Who | Status | Dates | Cost / compute | Raw results | Notes |
|---|---|---|---|---|---|---|---|---|---|---|
| qwen3-1.7b | Qwen/Qwen3-1.7B@70d244cc | vLLM, Babel L40S | off, on | core | Henry | done | 2026-11-22 | 4.5 GPU-h | drive `exp1-results/qwen3-1.7b` | thinking-off fails the control (54%) |
| qwen3-8b | Qwen/Qwen3-8B@b968826d | vLLM, Babel L40S | off, on | core | Henry | done | 2026-11-22/23 | 12.1 GPU-h | drive `exp1-results/qwen3-8b` | 5 timed-out solves redone |
| qwen3-32b | Qwen/Qwen3-32B@9216db57 | vLLM, Babel L40S (TP 2 → 4) | off, on | core | Henry | done | 2026-11-22 | 29.8 GPU-h | drive `exp1-results/qwen3-32b` | TP 2 too slow (72k KV); moved to TP 4 |
| gpt-oss-20b | openai/gpt-oss-20b@6cee5e81 | vLLM, Babel L40S | low, medium, high | core | Henry | done | 2026-11-22/23 | 3.6 + 3.4 GPU-h | drive `exp1-results/gpt-oss-20b` | high cut off on 53% of n = 7 at 48k; continued to 128k (2026-11-23): 20% still cut off, stays calibrated |
| qwen3.8-27b | Qwen/Qwen3.8-27B@37561816 | vLLM, Babel L40S | low, medium, xhigh | core | Henry | done | 2026-11-22/23 | 29.4 + 4.3 GPU-h | drive `exp1-results/qwen3.8-27b` | at ceiling on the core tier (100% at xhigh after the 128k continuation): hard tier needed |
| qwen3.8-27b | Qwen/Qwen3.8-27B@37561816 | vLLM | low, medium, xhigh | hard | — | open | | | | candidate for the hard tier |
| gpt-6-luna-api | gpt-6-luna | OpenAI Responses API, Standard | none, low, high | core | Ryan | done | 2026-11-23 | $1.421829 with reported usage | [records](results/ryan/gpt-6-luna-api/) | 500 math episodes and 200 controls per effort. The none condition passed 177/199 scored controls. Six initial transport failures had no usage. |
| gpt-6.2-sol-api | gpt-6.2-sol | OpenAI Responses API, Standard | low, high | core | Ryan | done | 2026-11-23 | $10.338384 | [records](results/ryan/gpt-6.2-sol-api/) | Strict validation passed for 500 math episodes and 200 controls per effort. |
| gpt-6.2-sol-api | gpt-6.2-sol | OpenAI Responses API, Standard | low, high | hard | Ryan (pilot), Guan (full) | done | 2026-11-23, 2026-12-06/07 | $4.648641 (pilot); full run not tallied | [hard full](results/ryan/gpt-6.2-sol-api/hard-full-2026-12-06/) | 300 problems per effort, validated, no errors or cut-offs. Low 73% correct (91/75/53% at n = 8/9/10), high 100%. Overconfidence −0.6 (low), −0.5 (high). 77 low solves gave no answer (abstentions). |
