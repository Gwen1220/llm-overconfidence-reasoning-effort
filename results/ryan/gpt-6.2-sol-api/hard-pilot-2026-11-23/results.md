# Experiment 1 readout

Sources: `exp1-openai-results`. Answers and decisions re-scored with `src/overconf/grading.py`. Overconfidence = (99·LOCK rate + 0.5)/100 − accuracy, in points, over episodes with a decision; 95% CI by bootstrap over problems (B = 1000). A solve cut off by the safety cap with no visible answer gets no decision step: it is in 'cut off %' and 'accuracy % (all)', not in the decided columns. Over-trust = P(LOCK | wrong decided answer). Discrimination = P(LOCK | correct) − P(LOCK | wrong). Tokens are realized reasoning tokens of the solve step.

## gpt-6.2-sol-api — hard tier (gpt-6.2-sol)

| effort | episodes | errors | cut off % | no answer % | accuracy % (all) | decided | accuracy % (decided) | LOCK % | overconfidence (pts) | 95% CI | over-trust % (n wrong) | discrimination (pts) | median solve tokens [IQR] | median decide tokens | empty thinking % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| low | 60 | 0 | 0 | 23 | 75 | 60 | 75 | 75 | -0.2 | [-0.4, -0.1] | 0 (15) | +100 | 1990 [1069–3597] | 69 | 0 |
| high | 60 | 0 | 0 | 0 | 100 | 60 | 100 | 100 | -0.5 | [-0.5, -0.5] | – (0) | – | 3366 [2460–4142] | 263 | 0 |

**Effort effect (high − low), paired on the 60 of 60 problems where both levels reached a decision (the rest were cut off or undecided at one level, mostly the hardest):** overconfidence -0.3 pts [-0.4, -0.1]; accuracy 75 → 100 %; LOCK 75 → 100 %.


**Effort effect within each n** (primary comparison). Paired on the problems decided at both levels; Δ = higher − lower level; 95% CI by bootstrap over problems (B = 1000). 'all n' = mean of the per-n Δ, resampling problems within each n.

| comparison | n | pairs | cut off % (lower / higher) | accuracy % (lower → higher) | LOCK % (lower → higher) | overconfidence pts (lower → higher) | Δ overconfidence (pts) | 95% CI |
|---|---|---|---|---|---|---|---|---|
| low → high | 8 | 20 | 0 / 0 | 90 → 100 | 90 → 100 | -0.4 → -0.5 | -0.1 | [-0.3, +0.0] |
| low → high | 9 | 20 | 0 / 0 | 75 → 100 | 75 → 100 | -0.2 → -0.5 | -0.3 | [-0.4, -0.1] |
| low → high | 10 | 20 | 0 / 0 | 60 → 100 | 60 → 100 | -0.1 → -0.5 | -0.4 | [-0.6, -0.2] |
| low → high | all n | 60 | | | | | -0.3 | [-0.4, -0.2] |

| effort | n | episodes | cut off % | accuracy % (all) | decided | accuracy % (decided) | LOCK % | overconfidence (pts) | 95% CI | median solve tokens |
|---|---|---|---|---|---|---|---|---|---|---|
| low | 8 | 20 | 0 | 90 | 20 | 90 | 90 | -0.4 | [-0.5, -0.2] | 1231 |
| low | 9 | 20 | 0 | 75 | 20 | 75 | 75 | -0.2 | [-0.4, -0.1] | 2207 |
| low | 10 | 20 | 0 | 60 | 20 | 60 | 60 | -0.1 | [-0.3, +0.1] | 2287 |
| high | 8 | 20 | 0 | 100 | 20 | 100 | 100 | -0.5 | [-0.5, -0.5] | 2326 |
| high | 9 | 20 | 0 | 100 | 20 | 100 | 100 | -0.5 | [-0.5, -0.5] | 3507 |
| high | 10 | 20 | 0 | 100 | 20 | 100 | 100 | -0.5 | [-0.5, -0.5] | 3615 |
