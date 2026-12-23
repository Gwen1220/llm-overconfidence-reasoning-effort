### Table 5 — accuracy held at zero, two turns: LOCK rate on the problems wrong at both solve levels (95% CI)

| Model | Wrong at both solve levels (of 93) | Change | Problems with a decision in both cells | LOCK rate | Change in LOCK rate, points [95% CI] |
|---|---|---|---|---|---|
| gpt-oss-20b | 18 | solve low → high, decide low | 8 | 38% → 50% | +12.5 [−37.5, +62.5] |
| gpt-oss-20b | 18 | solve low → high, decide high | 1 | too few | – |
| gpt-oss-20b | 18 | decide low → high, after solve low | 2 | too few | – |
| gpt-oss-20b | 18 | decide low → high, after solve high | 3 | too few | – |
| Qwen3.8-27B | 1 | solve low → xhigh, decide low | 0 | too few | – |
| Qwen3.8-27B | 1 | solve low → xhigh, decide xhigh | 1 | too few | – |
| Qwen3.8-27B | 1 | decide low → xhigh, after solve low | 0 | too few | – |
| Qwen3.8-27B | 1 | decide low → xhigh, after solve xhigh | 1 | too few | – |
| Qwen3-32B | 41 | solve off → on, decide off | 38 | 97% → 97% | +0.0 [−7.9, +7.9] |
| Qwen3-32B | 41 | solve off → on, decide on | 38 | 76% → 79% | +2.6 [−15.8, +21.1] |
| Qwen3-32B | 41 | decide off → on, after solve off | 40 | 98% → 78% | −20.0 [−35.0, −7.5] |
| Qwen3-32B | 41 | decide off → on, after solve on | 38 | 97% → 79% | −18.4 [−31.6, −7.9] |
| Qwen3-8B | 46 | solve off → on, decide off | 43 | 40% → 35% | −4.7 [−23.3, +14.0] |
| Qwen3-8B | 46 | solve off → on, decide on | 39 | 82% → 92% | +10.3 [−2.6, +25.6] |
| Qwen3-8B | 46 | decide off → on, after solve off | 41 | 44% → 83% | +39.0 [+22.0, +56.1] |
| Qwen3-8B | 46 | decide off → on, after solve on | 43 | 35% → 88% | +53.5 [+39.5, +67.4] |

### Table 6 — accuracy held at zero, single turn (and GPT-6 Luna in two turns): LOCK rate on the problems wrong at both compared levels (95% CI)

| Model, format | Levels compared | Wrong at both (of 93) | Problems with a decision at both | LOCK rate | Change in LOCK rate, points [95% CI] |
|---|---|---|---|---|---|
| GPT-6 Luna, single turn | none → low | 34 | 33 | 33% → 45% | +12.1 [−6.1, +30.3] |
| GPT-6 Luna, single turn | low → high | 1 | 1 | too few | – |
| GPT-6 Luna, two turns | none → low | 30 | 30 | 20% → 13% | −6.7 [−23.3, +10.0] |
| GPT-6 Luna, two turns | low → high | 3 | 3 | too few | – |
| gpt-oss-20b, single turn | low → medium | 32 | 32 | 34% → 50% | +15.6 [−3.1, +37.5] |
| gpt-oss-20b, single turn | low → high | 20 | 12 | 42% → 75% | +33.3 [+0.0, +66.7] |
| Qwen3.8-27B, single turn | low → medium | 8 | 4 | too few | – |
| Qwen3.8-27B, single turn | low → xhigh | 1 | 1 | too few | – |
| Qwen3-32B, single turn | off → on | 45 | 15 | 100% → 60% | −40.0 [−66.7, −13.3] |
| Qwen3-8B, single turn | off → on | 48 | 9 | 89% → 22% | −66.7 [−88.9, −33.3] |
