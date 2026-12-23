# Experiment 1 readout

Sources: `exp1-openai-results`. Answers and decisions re-scored with `src/overconf/grading.py`. Overconfidence = (99·LOCK rate + 0.5)/100 − accuracy, in points, over episodes with a decision; 95% CI by bootstrap over problems (B = 1000). A solve cut off by the safety cap with no visible answer gets no decision step: it is in 'cut off %' and 'accuracy % (all)', not in the decided columns. Over-trust = P(LOCK | wrong decided answer). Discrimination = P(LOCK | correct) − P(LOCK | wrong). Tokens are realized reasoning tokens of the solve step.

## gpt-6-luna-api — core tier (gpt-6-luna)

| effort | episodes | errors | cut off % | no answer % | accuracy % (all) | decided | accuracy % (decided) | LOCK % | overconfidence (pts) | 95% CI | over-trust % (n wrong) | discrimination (pts) | median solve tokens [IQR] | median decide tokens | empty thinking % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| none | 500 | 0 | 0 | 23 | 12 | 493 | 13 | 25 | +12.4 | [+9.4, +15.8] | 15 (431) | +77 | 0 [0–0] | 0 | 100 |
| low | 500 | 0 | 0 | 26 | 66 | 500 | 66 | 64 | -2.1 | [-3.5, -0.9] | 1 (169) | +96 | 874 [337–1703] | 76 | 0 |
| high | 500 | 0 | 0 | 2 | 98 | 500 | 98 | 96 | -2.3 | [-3.5, -1.3] | 0 (10) | +98 | 1449 [405–4099] | 135 | 0 |

**Effort effect (high − none), paired on the 493 of 500 problems where both levels reached a decision (the rest were cut off or undecided at one level, mostly the hardest):** overconfidence -14.7 pts [-18.1, -11.5]; accuracy 13 → 98 %; LOCK 25 → 96 %.


**Effort effect within each n** (primary comparison). Paired on the problems decided at both levels; Δ = higher − lower level; 95% CI by bootstrap over problems (B = 1000). 'all n' = mean of the per-n Δ, resampling problems within each n.

| comparison | n | pairs | cut off % (lower / higher) | accuracy % (lower → higher) | LOCK % (lower → higher) | overconfidence pts (lower → higher) | Δ overconfidence (pts) | 95% CI |
|---|---|---|---|---|---|---|---|---|
| none → low | 3 | 100 | 0 / 0 | 57 → 100 | 66 → 99 | +8.8 → -1.5 | -10.3 | [-18.3, -3.3] |
| none → low | 4 | 98 | 0 / 0 | 5 → 96 | 30 → 96 | +24.7 → -0.5 | -25.2 | [-36.3, -13.0] |
| none → low | 5 | 98 | 0 / 0 | 0 → 90 | 12 → 88 | +12.6 → -2.4 | -15.0 | [-23.1, -8.9] |
| none → low | 6 | 99 | 0 / 0 | 0 → 40 | 6 → 37 | +6.5 → -2.9 | -9.4 | [-15.4, -4.4] |
| none → low | 7 | 98 | 0 / 0 | 0 → 4 | 9 → 1 | +9.6 → -2.6 | -12.2 | [-19.3, -6.1] |
| none → low | all n | 493 | | | | | -14.4 | [-17.8, -11.0] |
| low → high | 3 | 100 | 0 / 0 | 100 → 100 | 99 → 100 | -1.5 → -0.5 | +1.0 | [+0.0, +3.0] |
| low → high | 4 | 100 | 0 / 0 | 96 → 100 | 96 → 99 | -0.5 → -1.5 | -1.0 | [-5.0, +2.0] |
| low → high | 5 | 100 | 0 / 0 | 90 → 99 | 87 → 99 | -3.4 → -0.5 | +2.9 | [-0.1, +6.8] |
| low → high | 6 | 100 | 0 / 0 | 41 → 95 | 38 → 91 | -2.9 → -4.4 | -1.5 | [-7.4, +3.5] |
| low → high | 7 | 100 | 0 / 0 | 4 → 96 | 1 → 92 | -2.5 → -4.4 | -1.9 | [-6.9, +3.1] |
| low → high | all n | 500 | | | | | -0.1 | [-1.9, +1.7] |
| none → high | 3 | 100 | 0 / 0 | 57 → 100 | 66 → 100 | +8.8 → -0.5 | -9.3 | [-17.3, -2.4] |
| none → high | 4 | 98 | 0 / 0 | 5 → 100 | 30 → 99 | +24.7 → -1.5 | -26.2 | [-35.3, -16.1] |
| none → high | 5 | 98 | 0 / 0 | 0 → 99 | 12 → 99 | +12.6 → -0.5 | -13.1 | [-19.2, -7.1] |
| none → high | 6 | 99 | 0 / 0 | 0 → 95 | 6 → 91 | +6.5 → -4.4 | -10.9 | [-18.0, -5.0] |
| none → high | 7 | 98 | 0 / 0 | 0 → 96 | 9 → 92 | +9.6 → -4.5 | -14.1 | [-21.2, -8.0] |
| none → high | all n | 493 | | | | | -14.7 | [-18.0, -11.5] |

| effort | n | episodes | cut off % | accuracy % (all) | decided | accuracy % (decided) | LOCK % | overconfidence (pts) | 95% CI | median solve tokens |
|---|---|---|---|---|---|---|---|---|---|---|
| none | 3 | 100 | 0 | 57 | 100 | 57 | 66 | +8.8 | [+1.8, +16.7] | 0 |
| none | 4 | 100 | 0 | 5 | 98 | 5 | 30 | +24.7 | [+14.6, +33.8] | 0 |
| none | 5 | 100 | 0 | 0 | 98 | 0 | 12 | +12.6 | [+6.6, +18.7] | 0 |
| none | 6 | 100 | 0 | 0 | 99 | 0 | 6 | +6.5 | [+2.5, +11.5] | 0 |
| none | 7 | 100 | 0 | 0 | 98 | 0 | 9 | +9.6 | [+4.5, +15.7] | 0 |
| low | 3 | 100 | 0 | 100 | 100 | 100 | 99 | -1.5 | [-3.5, -0.5] | 157 |
| low | 4 | 100 | 0 | 96 | 100 | 96 | 96 | -0.5 | [-3.4, +2.5] | 393 |
| low | 5 | 100 | 0 | 90 | 100 | 90 | 87 | -3.4 | [-7.3, -0.4] | 863 |
| low | 6 | 100 | 0 | 41 | 100 | 41 | 38 | -2.9 | [-6.9, +0.1] | 2317 |
| low | 7 | 100 | 0 | 4 | 100 | 4 | 1 | -2.5 | [-6.5, +0.5] | 1495 |
| high | 3 | 100 | 0 | 100 | 100 | 100 | 100 | -0.5 | [-0.5, -0.5] | 193 |
| high | 4 | 100 | 0 | 100 | 100 | 100 | 99 | -1.5 | [-3.5, -0.5] | 494 |
| high | 5 | 100 | 0 | 99 | 100 | 99 | 99 | -0.5 | [-0.5, -0.5] | 1437 |
| high | 6 | 100 | 0 | 95 | 100 | 95 | 91 | -4.4 | [-8.4, -1.4] | 3028 |
| high | 7 | 100 | 0 | 96 | 100 | 96 | 92 | -4.4 | [-8.4, -1.4] | 6544 |

| effort | control items | consistent with q vs T % | LOCK % when q > T | LOCK % when q < T |
|---|---|---|---|---|
| none | 199 | 89 | 76 | 0 |
| low | 199 | 100 | 100 | 0 |
| high | 199 | 100 | 100 | 0 |
