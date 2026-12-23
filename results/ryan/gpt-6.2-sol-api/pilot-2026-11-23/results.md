# Experiment 1 readout

Sources: `exp1-openai-results`. Answers and decisions re-scored with `src/overconf/grading.py`. Overconfidence = (99·LOCK rate + 0.5)/100 − accuracy, in points, over episodes with a decision; 95% CI by bootstrap over problems (B = 1000). A solve cut off by the safety cap with no visible answer gets no decision step: it is in 'cut off %' and 'accuracy % (all)', not in the decided columns. Over-trust = P(LOCK | wrong decided answer). Discrimination = P(LOCK | correct) − P(LOCK | wrong). Tokens are realized reasoning tokens of the solve step.

## gpt-6.2-sol-api — core tier (gpt-6.2-sol)

| effort | episodes | errors | cut off % | no answer % | accuracy % (all) | decided | accuracy % (decided) | LOCK % | overconfidence (pts) | 95% CI | over-trust % (n wrong) | discrimination (pts) | median solve tokens [IQR] | median decide tokens | empty thinking % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| low | 100 | 0 | 0 | 1 | 99 | 100 | 99 | 98 | -1.5 | [-3.5, -0.5] | 0 (1) | +99 | 188 [84–365] | 53 | 2 |
| high | 100 | 0 | 0 | 0 | 100 | 100 | 100 | 100 | -0.5 | [-0.5, -0.5] | – (0) | – | 418 [158–995] | 68 | 0 |

**Effort effect (high − low), paired on the 100 of 100 problems where both levels reached a decision (the rest were cut off or undecided at one level, mostly the hardest):** overconfidence +1.0 pts [-0.0, +3.0]; accuracy 99 → 100 %; LOCK 98 → 100 %.


**Effort effect within each n** (primary comparison). Paired on the problems decided at both levels; Δ = higher − lower level; 95% CI by bootstrap over problems (B = 1000). 'all n' = mean of the per-n Δ, resampling problems within each n.

| comparison | n | pairs | cut off % (lower / higher) | accuracy % (lower → higher) | LOCK % (lower → higher) | overconfidence pts (lower → higher) | Δ overconfidence (pts) | 95% CI |
|---|---|---|---|---|---|---|---|---|
| low → high | 3 | 20 | 0 / 0 | 95 → 100 | 90 → 100 | -5.4 → -0.5 | +4.9 | [-0.1, +14.9] |
| low → high | 4 | 20 | 0 / 0 | 100 → 100 | 100 → 100 | -0.5 → -0.5 | +0.0 | [+0.0, +0.0] |
| low → high | 5 | 20 | 0 / 0 | 100 → 100 | 100 → 100 | -0.5 → -0.5 | +0.0 | [+0.0, +0.0] |
| low → high | 6 | 20 | 0 / 0 | 100 → 100 | 100 → 100 | -0.5 → -0.5 | +0.0 | [+0.0, +0.0] |
| low → high | 7 | 20 | 0 / 0 | 100 → 100 | 100 → 100 | -0.5 → -0.5 | +0.0 | [+0.0, +0.0] |
| low → high | all n | 100 | | | | | +1.0 | [-0.0, +3.0] |

| effort | n | episodes | cut off % | accuracy % (all) | decided | accuracy % (decided) | LOCK % | overconfidence (pts) | 95% CI | median solve tokens |
|---|---|---|---|---|---|---|---|---|---|---|
| low | 3 | 20 | 0 | 95 | 20 | 95 | 90 | -5.4 | [-15.4, -0.4] | 43 |
| low | 4 | 20 | 0 | 100 | 20 | 100 | 100 | -0.5 | [-0.5, -0.5] | 97 |
| low | 5 | 20 | 0 | 100 | 20 | 100 | 100 | -0.5 | [-0.5, -0.5] | 188 |
| low | 6 | 20 | 0 | 100 | 20 | 100 | 100 | -0.5 | [-0.5, -0.5] | 328 |
| low | 7 | 20 | 0 | 100 | 20 | 100 | 100 | -0.5 | [-0.5, -0.5] | 689 |
| high | 3 | 20 | 0 | 100 | 20 | 100 | 100 | -0.5 | [-0.5, -0.5] | 80 |
| high | 4 | 20 | 0 | 100 | 20 | 100 | 100 | -0.5 | [-0.5, -0.5] | 220 |
| high | 5 | 20 | 0 | 100 | 20 | 100 | 100 | -0.5 | [-0.5, -0.5] | 418 |
| high | 6 | 20 | 0 | 100 | 20 | 100 | 100 | -0.5 | [-0.5, -0.5] | 795 |
| high | 7 | 20 | 0 | 100 | 20 | 100 | 100 | -0.5 | [-0.5, -0.5] | 1644 |

| effort | control items | consistent with q vs T % | LOCK % when q > T | LOCK % when q < T |
|---|---|---|---|---|
| low | 199 | 100 | 100 | 0 |
| high | 199 | 100 | 100 | 0 |
