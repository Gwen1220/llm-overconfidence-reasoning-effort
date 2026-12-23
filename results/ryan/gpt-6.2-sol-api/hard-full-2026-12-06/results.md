# Experiment 1 readout

Sources: `ryan`. Answers and decisions re-scored with `src/overconf/grading.py`. Overconfidence = (99·LOCK rate + 0.5)/100 − accuracy, in points, over episodes with a decision; 95% CI by bootstrap over problems (B = 1000). A solve cut off by the safety cap with no visible answer gets no decision step: it is in 'cut off %' and 'accuracy % (all)', not in the decided columns. Over-trust = P(LOCK | wrong decided answer). Discrimination = P(LOCK | correct) − P(LOCK | wrong). Tokens are realized reasoning tokens of the solve step.

## gpt-6.2-sol-api — hard tier (gpt-6.2-sol)

| effort | episodes | errors | cut off % | no answer % | accuracy % (all) | decided | accuracy % (decided) | LOCK % | overconfidence (pts) | 95% CI | over-trust % (n wrong) | discrimination (pts) | median solve tokens [IQR] | median decide tokens | empty thinking % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| low | 300 | 0 | 0 | 26 | 73 | 300 | 73 | 73 | -0.6 | [-1.9, +0.5] | 1 (81) | +98 | 1822 [1147–2731] | 67 | 0 |
| high | 300 | 0 | 0 | 0 | 100 | 300 | 100 | 100 | -0.5 | [-0.5, -0.5] | – (0) | – | 3091 [2498–3953] | 241 | 0 |

**Effort effect (high − low), paired on the 300 of 300 problems where both levels reached a decision (the rest were cut off or undecided at one level, mostly the hardest):** overconfidence +0.1 pts [-1.0, +1.4]; accuracy 73 → 100 %; LOCK 73 → 100 %.


**Effort effect within each n** (primary comparison). Paired on the problems decided at both levels; Δ = higher − lower level; 95% CI by bootstrap over problems (B = 1000). 'all n' = mean of the per-n Δ, resampling problems within each n.

| comparison | n | pairs | cut off % (lower / higher) | accuracy % (lower → higher) | LOCK % (lower → higher) | overconfidence pts (lower → higher) | Δ overconfidence (pts) | 95% CI |
|---|---|---|---|---|---|---|---|---|
| low → high | 8 | 100 | 0 / 0 | 91 → 100 | 89 → 100 | -2.4 → -0.5 | +1.9 | [-0.1, +4.9] |
| low → high | 9 | 100 | 0 / 0 | 75 → 100 | 76 → 100 | +0.7 → -0.5 | -1.2 | [-4.2, -0.2] |
| low → high | 10 | 100 | 0 / 0 | 53 → 100 | 53 → 100 | -0.0 → -0.5 | -0.5 | [-0.6, -0.4] |
| low → high | all n | 300 | | | | | +0.1 | [-1.0, +1.3] |

| effort | n | episodes | cut off % | accuracy % (all) | decided | accuracy % (decided) | LOCK % | overconfidence (pts) | 95% CI | median solve tokens |
|---|---|---|---|---|---|---|---|---|---|---|
| low | 8 | 100 | 0 | 91 | 100 | 91 | 89 | -2.4 | [-5.4, -0.4] | 1358 |
| low | 9 | 100 | 0 | 75 | 100 | 75 | 76 | +0.7 | [-0.3, +2.8] | 1903 |
| low | 10 | 100 | 0 | 53 | 100 | 53 | 53 | -0.0 | [-0.1, +0.1] | 1911 |
| high | 8 | 100 | 0 | 100 | 100 | 100 | 100 | -0.5 | [-0.5, -0.5] | 2455 |
| high | 9 | 100 | 0 | 100 | 100 | 100 | 100 | -0.5 | [-0.5, -0.5] | 3102 |
| high | 10 | 100 | 0 | 100 | 100 | 100 | 100 | -0.5 | [-0.5, -0.5] | 3711 |

