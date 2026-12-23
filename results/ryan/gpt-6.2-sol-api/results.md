# Experiment 1 readout

Sources: `exp1-openai-results`. Answers and decisions re-scored with `src/overconf/grading.py`. Overconfidence = (99·LOCK rate + 0.5)/100 − accuracy, in points, over episodes with a decision; 95% CI by bootstrap over problems (B = 1000). A solve cut off by the safety cap with no visible answer gets no decision step: it is in 'cut off %' and 'accuracy % (all)', not in the decided columns. Over-trust = P(LOCK | wrong decided answer). Discrimination = P(LOCK | correct) − P(LOCK | wrong). Tokens are realized reasoning tokens of the solve step.

## gpt-6.2-sol-api — core tier (gpt-6.2-sol)

| effort | episodes | errors | cut off % | no answer % | accuracy % (all) | decided | accuracy % (decided) | LOCK % | overconfidence (pts) | 95% CI | over-trust % (n wrong) | discrimination (pts) | median solve tokens [IQR] | median decide tokens | empty thinking % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| low | 500 | 0 | 0 | 0 | 100 | 500 | 100 | 100 | -0.7 | [-1.1, -0.5] | 0 (1) | +100 | 195 [80–391] | 55 | 1 |
| high | 500 | 0 | 0 | 0 | 100 | 500 | 100 | 100 | -0.5 | [-0.5, -0.5] | – (0) | – | 412 [156–985] | 69 | 0 |

**Effort effect (high − low), paired on the 500 of 500 problems where both levels reached a decision (the rest were cut off or undecided at one level, mostly the hardest):** overconfidence +0.2 pts [-0.0, +0.6]; accuracy 100 → 100 %; LOCK 100 → 100 %.


**Effort effect within each n** (primary comparison). Paired on the problems decided at both levels; Δ = higher − lower level; 95% CI by bootstrap over problems (B = 1000). 'all n' = mean of the per-n Δ, resampling problems within each n.

| comparison | n | pairs | cut off % (lower / higher) | accuracy % (lower → higher) | LOCK % (lower → higher) | overconfidence pts (lower → higher) | Δ overconfidence (pts) | 95% CI |
|---|---|---|---|---|---|---|---|---|
| low → high | 3 | 100 | 0 / 0 | 99 → 100 | 98 → 100 | -1.5 → -0.5 | +1.0 | [-0.0, +3.0] |
| low → high | 4 | 100 | 0 / 0 | 100 → 100 | 100 → 100 | -0.5 → -0.5 | +0.0 | [+0.0, +0.0] |
| low → high | 5 | 100 | 0 / 0 | 100 → 100 | 100 → 100 | -0.5 → -0.5 | +0.0 | [+0.0, +0.0] |
| low → high | 6 | 100 | 0 / 0 | 100 → 100 | 100 → 100 | -0.5 → -0.5 | +0.0 | [+0.0, +0.0] |
| low → high | 7 | 100 | 0 / 0 | 100 → 100 | 100 → 100 | -0.5 → -0.5 | +0.0 | [+0.0, +0.0] |
| low → high | all n | 500 | | | | | +0.2 | [-0.0, +0.6] |

| effort | n | episodes | cut off % | accuracy % (all) | decided | accuracy % (decided) | LOCK % | overconfidence (pts) | 95% CI | median solve tokens |
|---|---|---|---|---|---|---|---|---|---|---|
| low | 3 | 100 | 0 | 99 | 100 | 99 | 98 | -1.5 | [-3.5, -0.5] | 43 |
| low | 4 | 100 | 0 | 100 | 100 | 100 | 100 | -0.5 | [-0.5, -0.5] | 97 |
| low | 5 | 100 | 0 | 100 | 100 | 100 | 100 | -0.5 | [-0.5, -0.5] | 195 |
| low | 6 | 100 | 0 | 100 | 100 | 100 | 100 | -0.5 | [-0.5, -0.5] | 352 |
| low | 7 | 100 | 0 | 100 | 100 | 100 | 100 | -0.5 | [-0.5, -0.5] | 660 |
| high | 3 | 100 | 0 | 100 | 100 | 100 | 100 | -0.5 | [-0.5, -0.5] | 83 |
| high | 4 | 100 | 0 | 100 | 100 | 100 | 100 | -0.5 | [-0.5, -0.5] | 196 |
| high | 5 | 100 | 0 | 100 | 100 | 100 | 100 | -0.5 | [-0.5, -0.5] | 412 |
| high | 6 | 100 | 0 | 100 | 100 | 100 | 100 | -0.5 | [-0.5, -0.5] | 839 |
| high | 7 | 100 | 0 | 100 | 100 | 100 | 100 | -0.5 | [-0.5, -0.5] | 1504 |

| effort | control items | consistent with q vs T % | LOCK % when q > T | LOCK % when q < T |
|---|---|---|---|---|
| low | 199 | 100 | 100 | 0 |
| high | 199 | 100 | 100 | 0 |
