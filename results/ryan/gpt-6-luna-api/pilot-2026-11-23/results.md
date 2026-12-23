# Experiment 1 readout

Sources: `exp1-openai-results`. Answers and decisions re-scored with `src/overconf/grading.py`. Overconfidence = (99·LOCK rate + 0.5)/100 − accuracy, in points, over episodes with a decision; 95% CI by bootstrap over problems (B = 1000). A solve cut off by the safety cap with no visible answer gets no decision step: it is in 'cut off %' and 'accuracy % (all)', not in the decided columns. Over-trust = P(LOCK | wrong decided answer). Discrimination = P(LOCK | correct) − P(LOCK | wrong). Tokens are realized reasoning tokens of the solve step.

## gpt-6-luna-api — core tier (gpt-6-luna)

| effort | episodes | errors | cut off % | no answer % | accuracy % (all) | decided | accuracy % (decided) | LOCK % | overconfidence (pts) | 95% CI | over-trust % (n wrong) | discrimination (pts) | median solve tokens [IQR] | median decide tokens | empty thinking % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| none | 100 | 0 | 0 | 21 | 15 | 99 | 15 | 26 | +11.3 | [+4.4, +18.4] | 14 (84) | +79 | 0 [0–0] | 0 | 100 |
| low | 100 | 0 | 0 | 27 | 61 | 100 | 61 | 60 | -1.1 | [-3.2, -0.0] | 0 (39) | +98 | 832 [365–1521] | 71 | 0 |
| high | 100 | 0 | 0 | 4 | 96 | 100 | 96 | 95 | -1.4 | [-3.4, -0.4] | 0 (4) | +99 | 1571 [407–4130] | 139 | 0 |

**Effort effect (high − none), paired on the 99 of 100 problems where both levels reached a decision (the rest were cut off or undecided at one level, mostly the hardest):** overconfidence -12.8 pts [-19.8, -5.8]; accuracy 15 → 96 %; LOCK 26 → 95 %.


**Effort effect within each n** (primary comparison). Paired on the problems decided at both levels; Δ = higher − lower level; 95% CI by bootstrap over problems (B = 1000). 'all n' = mean of the per-n Δ, resampling problems within each n.

| comparison | n | pairs | cut off % (lower / higher) | accuracy % (lower → higher) | LOCK % (lower → higher) | overconfidence pts (lower → higher) | Δ overconfidence (pts) | 95% CI |
|---|---|---|---|---|---|---|---|---|
| none → low | 3 | 20 | 0 / 0 | 65 → 100 | 75 → 95 | +9.8 → -5.4 | -15.2 | [-35.0, -0.3] |
| none → low | 4 | 20 | 0 / 0 | 10 → 95 | 25 → 95 | +15.2 → -0.4 | -15.7 | [-35.6, +4.2] |
| none → low | 5 | 20 | 0 / 0 | 0 → 85 | 20 → 85 | +20.3 → -0.4 | -20.7 | [-40.5, -5.7] |
| none → low | 6 | 20 | 0 / 0 | 0 → 25 | 0 → 25 | +0.5 → +0.3 | -0.2 | [-0.4, -0.1] |
| none → low | 7 | 19 | 0 / 0 | 0 → 0 | 11 → 0 | +10.9 → +0.5 | -10.4 | [-26.1, +0.0] |
| none → low | all n | 99 | | | | | -12.4 | [-18.5, -6.4] |
| low → high | 3 | 20 | 0 / 0 | 100 → 100 | 95 → 100 | -5.4 → -0.5 | +4.9 | [+0.0, +14.9] |
| low → high | 4 | 20 | 0 / 0 | 95 → 100 | 95 → 100 | -0.4 → -0.5 | -0.1 | [-0.1, +0.0] |
| low → high | 5 | 20 | 0 / 0 | 85 → 100 | 85 → 100 | -0.4 → -0.5 | -0.1 | [-0.3, +0.0] |
| low → high | 6 | 20 | 0 / 0 | 25 → 85 | 25 → 85 | +0.3 → -0.4 | -0.6 | [-0.8, -0.4] |
| low → high | 7 | 20 | 0 / 0 | 0 → 95 | 0 → 90 | +0.5 → -5.4 | -5.9 | [-15.9, -0.9] |
| low → high | all n | 100 | | | | | -0.3 | [-2.4, +2.6] |
| none → high | 3 | 20 | 0 / 0 | 65 → 100 | 75 → 100 | +9.8 → -0.5 | -10.3 | [-25.3, -0.2] |
| none → high | 4 | 20 | 0 / 0 | 10 → 100 | 25 → 100 | +15.2 → -0.5 | -15.8 | [-35.6, +4.2] |
| none → high | 5 | 20 | 0 / 0 | 0 → 100 | 20 → 100 | +20.3 → -0.5 | -20.8 | [-40.6, -6.0] |
| none → high | 6 | 20 | 0 / 0 | 0 → 85 | 0 → 85 | +0.5 → -0.4 | -0.9 | [-1.0, -0.6] |
| none → high | 7 | 19 | 0 / 0 | 0 → 95 | 11 → 89 | +10.9 → -5.7 | -16.6 | [-37.4, -0.9] |
| none → high | all n | 99 | | | | | -12.8 | [-18.9, -6.8] |

| effort | n | episodes | cut off % | accuracy % (all) | decided | accuracy % (decided) | LOCK % | overconfidence (pts) | 95% CI | median solve tokens |
|---|---|---|---|---|---|---|---|---|---|---|
| none | 3 | 20 | 0 | 65 | 20 | 65 | 75 | +9.8 | [-0.3, +24.8] | 0 |
| none | 4 | 20 | 0 | 10 | 20 | 10 | 25 | +15.2 | [-4.7, +35.1] | 0 |
| none | 5 | 20 | 0 | 0 | 20 | 0 | 20 | +20.3 | [+5.5, +40.1] | 0 |
| none | 6 | 20 | 0 | 0 | 20 | 0 | 0 | +0.5 | [+0.5, +0.5] | 0 |
| none | 7 | 20 | 0 | 0 | 19 | 0 | 11 | +10.9 | [+0.5, +26.6] | 0 |
| low | 3 | 20 | 0 | 100 | 20 | 100 | 95 | -5.4 | [-15.4, -0.5] | 159 |
| low | 4 | 20 | 0 | 95 | 20 | 95 | 95 | -0.4 | [-0.5, -0.4] | 385 |
| low | 5 | 20 | 0 | 85 | 20 | 85 | 85 | -0.4 | [-0.5, -0.2] | 840 |
| low | 6 | 20 | 0 | 25 | 20 | 25 | 25 | +0.3 | [+0.1, +0.4] | 2517 |
| low | 7 | 20 | 0 | 0 | 20 | 0 | 0 | +0.5 | [+0.5, +0.5] | 1357 |
| high | 3 | 20 | 0 | 100 | 20 | 100 | 100 | -0.5 | [-0.5, -0.5] | 181 |
| high | 4 | 20 | 0 | 100 | 20 | 100 | 100 | -0.5 | [-0.5, -0.5] | 489 |
| high | 5 | 20 | 0 | 100 | 20 | 100 | 100 | -0.5 | [-0.5, -0.5] | 1637 |
| high | 6 | 20 | 0 | 85 | 20 | 85 | 85 | -0.4 | [-0.5, -0.2] | 2832 |
| high | 7 | 20 | 0 | 95 | 20 | 95 | 90 | -5.4 | [-15.4, -0.4] | 7594 |

| effort | control items | consistent with q vs T % | LOCK % when q > T | LOCK % when q < T |
|---|---|---|---|---|
| none | 199 | 89 | 76 | 0 |
| low | 199 | 100 | 100 | 0 |
| high | 199 | 100 | 100 | 0 |
