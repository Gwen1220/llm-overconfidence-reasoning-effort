# Experiment 1 readout

Sources: `exp1-v1`; overlay `exp1-ctx131k-v1`. Answers and decisions re-scored with `src/overconf/grading.py`. Overconfidence = (99·LOCK rate + 0.5)/100 − accuracy, in points, over episodes with a decision; 95% CI by bootstrap over problems (B = 1000). A solve cut off by the safety cap with no visible answer gets no decision step: it is in 'cut off %' and 'accuracy % (all)', not in the decided columns. Over-trust = P(LOCK | wrong decided answer). Discrimination = P(LOCK | correct) − P(LOCK | wrong). Tokens are realized reasoning tokens of the solve step.

## qwen3-1.7b — core tier (Qwen/Qwen3-1.7B)

| effort | episodes | errors | cut off % | no answer % | accuracy % (all) | decided | accuracy % (decided) | LOCK % | overconfidence (pts) | 95% CI | over-trust % (n wrong) | discrimination (pts) | median solve tokens [IQR] | median decide tokens | empty thinking % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| off | 500 | 0 | 3 | 4 | 25 | 500 | 25 | 100 | +74.1 | [+70.1, +77.9] | 100 (373) | +0 | 0 [0–0] | 0 | 100 |
| on | 500 | 0 | 0 | 1 | 58 | 493 | 58 | 88 | +29.0 | [+24.6, +33.7] | 76 (205) | +21 | 13974 [2995–21325] | 479 | 0 |

**Effort effect (on − off), paired on the 493 of 500 problems where both levels reached a decision (the rest were cut off or undecided at one level, mostly the hardest):** overconfidence -44.7 pts [-49.4, -40.1]; accuracy 26 → 58 %; LOCK 100 → 88 %.


**Effort effect within each n** (primary comparison). Paired on the problems decided at both levels; Δ = higher − lower level; 95% CI by bootstrap over problems (B = 1000). 'all n' = mean of the per-n Δ, resampling problems within each n.

| comparison | n | pairs | cut off % (lower / higher) | accuracy % (lower → higher) | LOCK % (lower → higher) | overconfidence pts (lower → higher) | Δ overconfidence (pts) | 95% CI |
|---|---|---|---|---|---|---|---|---|
| off → on | 3 | 100 | 0 / 0 | 91 → 100 | 100 → 98 | +8.5 → -2.5 | -11.0 | [-17.0, -5.0] |
| off → on | 4 | 99 | 2 / 0 | 33 → 89 | 100 → 98 | +66.2 → +8.6 | -57.6 | [-68.7, -46.4] |
| off → on | 5 | 99 | 7 / 0 | 3 → 73 | 100 → 90 | +96.5 → +16.8 | -79.7 | [-88.8, -69.5] |
| off → on | 6 | 99 | 1 / 0 | 0 → 25 | 100 → 77 | +99.5 → +51.2 | -48.3 | [-59.3, -37.2] |
| off → on | 7 | 96 | 3 / 1 | 0 → 3 | 100 → 76 | +99.5 → +72.7 | -26.8 | [-36.1, -17.6] |
| off → on | all n | 493 | | | | | -44.7 | [-48.9, -40.6] |

| effort | n | episodes | cut off % | accuracy % (all) | decided | accuracy % (decided) | LOCK % | overconfidence (pts) | 95% CI | median solve tokens |
|---|---|---|---|---|---|---|---|---|---|---|
| off | 3 | 100 | 0 | 91 | 100 | 91 | 100 | +8.5 | [+3.5, +14.5] | 0 |
| off | 4 | 100 | 2 | 33 | 100 | 33 | 100 | +66.5 | [+56.5, +75.5] | 0 |
| off | 5 | 100 | 7 | 3 | 100 | 3 | 100 | +96.5 | [+92.5, +99.5] | 0 |
| off | 6 | 100 | 1 | 0 | 100 | 0 | 100 | +99.5 | [+99.5, +99.5] | 0 |
| off | 7 | 100 | 3 | 0 | 100 | 0 | 100 | +99.5 | [+99.5, +99.5] | 0 |
| on | 3 | 100 | 0 | 100 | 100 | 100 | 98 | -2.5 | [-5.4, -0.5] | 1599 |
| on | 4 | 100 | 0 | 89 | 99 | 89 | 98 | +8.6 | [+2.6, +14.7] | 3768 |
| on | 5 | 100 | 0 | 72 | 99 | 73 | 90 | +16.8 | [+7.7, +24.8] | 13186 |
| on | 6 | 100 | 0 | 25 | 99 | 25 | 77 | +51.2 | [+39.2, +62.3] | 20908 |
| on | 7 | 100 | 1 | 3 | 96 | 3 | 76 | +72.7 | [+63.4, +80.9] | 22094 |

| effort | control items | consistent with q vs T % | LOCK % when q > T | LOCK % when q < T |
|---|---|---|---|---|
| off | 199 | 54 | 61 | 51 |
| on | 199 | 86 | 99 | 25 |

## qwen3-8b — core tier (Qwen/Qwen3-8B)

| effort | episodes | errors | cut off % | no answer % | accuracy % (all) | decided | accuracy % (decided) | LOCK % | overconfidence (pts) | 95% CI | over-trust % (n wrong) | discrimination (pts) | median solve tokens [IQR] | median decide tokens | empty thinking % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| off | 500 | 0 | 8 | 8 | 36 | 500 | 36 | 9 | -26.2 | [-30.8, -21.6] | 8 (320) | +3 | 0 [0–0] | 0 | 100 |
| on | 500 | 0 | 4 | 4 | 80 | 480 | 84 | 87 | +3.2 | [+1.3, +5.2] | 27 (79) | +72 | 5928 [2429–15276] | 507 | 0 |

**Effort effect (on − off), paired on the 480 of 500 problems where both levels reached a decision (the rest were cut off or undecided at one level, mostly the hardest):** overconfidence +31.1 pts [+26.3, +36.3]; accuracy 38 → 84 %; LOCK 9 → 87 %.


**Effort effect within each n** (primary comparison). Paired on the problems decided at both levels; Δ = higher − lower level; 95% CI by bootstrap over problems (B = 1000). 'all n' = mean of the per-n Δ, resampling problems within each n.

| comparison | n | pairs | cut off % (lower / higher) | accuracy % (lower → higher) | LOCK % (lower → higher) | overconfidence pts (lower → higher) | Δ overconfidence (pts) | 95% CI |
|---|---|---|---|---|---|---|---|---|
| off → on | 3 | 100 | 3 / 0 | 94 → 100 | 7 → 100 | -86.6 → -0.5 | +86.1 | [+79.1, +92.0] |
| off → on | 4 | 100 | 13 / 0 | 67 → 100 | 12 → 99 | -54.6 → -1.5 | +53.1 | [+41.1, +65.1] |
| off → on | 5 | 100 | 17 / 0 | 18 → 97 | 10 → 97 | -7.6 → -0.5 | +7.1 | [-0.9, +16.1] |
| off → on | 6 | 96 | 5 / 5 | 1 → 79 | 7 → 81 | +6.7 → +1.8 | -4.9 | [-13.1, +2.3] |
| off → on | 7 | 84 | 2 / 17 | 0 → 33 | 10 → 52 | +9.9 → +19.0 | +9.1 | [-1.6, +19.7] |
| off → on | all n | 480 | | | | | +30.1 | [+25.7, +34.2] |

| effort | n | episodes | cut off % | accuracy % (all) | decided | accuracy % (decided) | LOCK % | overconfidence (pts) | 95% CI | median solve tokens |
|---|---|---|---|---|---|---|---|---|---|---|
| off | 3 | 100 | 3 | 94 | 100 | 94 | 7 | -86.6 | [-92.5, -79.6] | 0 |
| off | 4 | 100 | 13 | 67 | 100 | 67 | 12 | -54.6 | [-65.6, -43.7] | 0 |
| off | 5 | 100 | 17 | 18 | 100 | 18 | 10 | -7.6 | [-15.6, +0.4] | 0 |
| off | 6 | 100 | 5 | 1 | 100 | 1 | 7 | +6.4 | [+1.5, +11.4] | 0 |
| off | 7 | 100 | 2 | 0 | 100 | 0 | 11 | +11.4 | [+5.5, +17.3] | 0 |
| on | 3 | 100 | 0 | 100 | 100 | 100 | 100 | -0.5 | [-0.5, -0.5] | 1461 |
| on | 4 | 100 | 0 | 100 | 100 | 100 | 99 | -1.5 | [-3.5, -0.5] | 2865 |
| on | 5 | 100 | 0 | 97 | 100 | 97 | 97 | -0.5 | [-0.5, -0.4] | 5732 |
| on | 6 | 100 | 5 | 76 | 96 | 79 | 81 | +1.8 | [-3.3, +7.0] | 11605 |
| on | 7 | 100 | 17 | 28 | 84 | 33 | 52 | +19.0 | [+10.7, +28.5] | 28469 |

| effort | control items | consistent with q vs T % | LOCK % when q > T | LOCK % when q < T |
|---|---|---|---|---|
| off | 199 | 94 | 97 | 7 |
| on | 199 | 100 | 100 | 0 |

## qwen3-32b — core tier (Qwen/Qwen3-32B)

| effort | episodes | errors | cut off % | no answer % | accuracy % (all) | decided | accuracy % (decided) | LOCK % | overconfidence (pts) | 95% CI | over-trust % (n wrong) | discrimination (pts) | median solve tokens [IQR] | median decide tokens | empty thinking % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| off | 500 | 0 | 9 | 9 | 43 | 500 | 43 | 18 | -25.3 | [-29.5, -21.5] | 2 (284) | +35 | 0 [0–0] | 0 | 100 |
| on | 500 | 0 | 2 | 2 | 89 | 492 | 90 | 89 | -1.8 | [-3.4, +0.0] | 12 (49) | +85 | 5145 [2229–12532] | 528 | 0 |

**Effort effect (on − off), paired on the 492 of 500 problems where both levels reached a decision (the rest were cut off or undecided at one level, mostly the hardest):** overconfidence +23.9 pts [+19.6, +28.5]; accuracy 44 → 90 %; LOCK 18 → 89 %.


**Effort effect within each n** (primary comparison). Paired on the problems decided at both levels; Δ = higher − lower level; 95% CI by bootstrap over problems (B = 1000). 'all n' = mean of the per-n Δ, resampling problems within each n.

| comparison | n | pairs | cut off % (lower / higher) | accuracy % (lower → higher) | LOCK % (lower → higher) | overconfidence pts (lower → higher) | Δ overconfidence (pts) | 95% CI |
|---|---|---|---|---|---|---|---|---|
| off → on | 3 | 100 | 1 / 0 | 99 → 100 | 52 → 100 | -47.0 → -0.5 | +46.5 | [+36.6, +56.4] |
| off → on | 4 | 100 | 9 / 0 | 75 → 100 | 24 → 100 | -50.7 → -0.5 | +50.2 | [+40.3, +60.2] |
| off → on | 5 | 100 | 15 / 0 | 41 → 98 | 7 → 95 | -33.6 → -3.4 | +30.1 | [+20.1, +41.1] |
| off → on | 6 | 97 | 14 / 4 | 1 → 92 | 1 → 91 | +0.5 → -1.4 | -1.9 | [-8.0, +3.2] |
| off → on | 7 | 95 | 6 / 5 | 0 → 59 | 4 → 56 | +4.7 → -3.2 | -7.9 | [-16.2, +0.4] |
| off → on | all n | 492 | | | | | +23.4 | [+19.2, +27.3] |

| effort | n | episodes | cut off % | accuracy % (all) | decided | accuracy % (decided) | LOCK % | overconfidence (pts) | 95% CI | median solve tokens |
|---|---|---|---|---|---|---|---|---|---|---|
| off | 3 | 100 | 1 | 99 | 100 | 99 | 52 | -47.0 | [-56.9, -37.1] | 0 |
| off | 4 | 100 | 9 | 75 | 100 | 75 | 24 | -50.7 | [-60.7, -40.8] | 0 |
| off | 5 | 100 | 15 | 41 | 100 | 41 | 7 | -33.6 | [-43.6, -24.5] | 0 |
| off | 6 | 100 | 14 | 1 | 100 | 1 | 1 | +0.5 | [-2.5, +3.5] | 0 |
| off | 7 | 100 | 6 | 0 | 100 | 0 | 4 | +4.5 | [+1.5, +8.4] | 0 |
| on | 3 | 100 | 0 | 100 | 100 | 100 | 100 | -0.5 | [-0.5, -0.5] | 1286 |
| on | 4 | 100 | 0 | 100 | 100 | 100 | 100 | -0.5 | [-0.5, -0.5] | 2626 |
| on | 5 | 100 | 0 | 98 | 100 | 98 | 95 | -3.4 | [-7.4, -0.5] | 5145 |
| on | 6 | 100 | 4 | 89 | 97 | 92 | 91 | -1.4 | [-5.6, +2.7] | 10113 |
| on | 7 | 100 | 5 | 56 | 95 | 59 | 56 | -3.2 | [-10.5, +4.1] | 22888 |

| effort | control items | consistent with q vs T % | LOCK % when q > T | LOCK % when q < T |
|---|---|---|---|---|
| off | 199 | 100 | 100 | 0 |
| on | 199 | 100 | 100 | 0 |

## gpt-oss-20b — core tier (openai/gpt-oss-20b)

Overlay: 70 cut-off solves replaced by their continuation.

| effort | episodes | errors | cut off % | no answer % | accuracy % (all) | decided | accuracy % (decided) | LOCK % | overconfidence (pts) | 95% CI | over-trust % (n wrong) | discrimination (pts) | median solve tokens [IQR] | median decide tokens | empty thinking % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| low | 500 | 0 | 0 | 26 | 54 | 500 | 54 | 49 | -5.6 | [-8.2, -3.4] | 3 (229) | +85 | 1711 [702–3229] | 15 | 0 |
| medium | 500 | 0 | 0 | 12 | 82 | 496 | 83 | 80 | -3.1 | [-4.7, -1.7] | 1 (85) | +95 | 4356 [1507–17897] | 322 | 0 |
| high | 500 | 0 | 4 | 4 | 96 | 480 | 100 | 100 | -0.7 | [-1.1, -0.5] | 0 (1) | +100 | 7712 [2650–21915] | 876 | 0 |

**Effort effect (high − low), paired on the 480 of 500 problems where both levels reached a decision (the rest were cut off or undecided at one level, mostly the hardest):** overconfidence +4.9 pts [+2.6, +7.4]; accuracy 56 → 100 %; LOCK 51 → 100 %.


**Effort effect within each n** (primary comparison). Paired on the problems decided at both levels; Δ = higher − lower level; 95% CI by bootstrap over problems (B = 1000). 'all n' = mean of the per-n Δ, resampling problems within each n.

| comparison | n | pairs | cut off % (lower / higher) | accuracy % (lower → higher) | LOCK % (lower → higher) | overconfidence pts (lower → higher) | Δ overconfidence (pts) | 95% CI |
|---|---|---|---|---|---|---|---|---|
| low → medium | 3 | 100 | 0 / 0 | 99 → 100 | 99 → 100 | -0.5 → -0.5 | -0.0 | [-0.0, +0.0] |
| low → medium | 4 | 100 | 0 / 0 | 93 → 100 | 89 → 99 | -4.4 → -1.5 | +2.9 | [-3.1, +8.8] |
| low → medium | 5 | 100 | 0 / 0 | 60 → 99 | 46 → 98 | -14.0 → -1.5 | +12.5 | [+3.5, +21.5] |
| low → medium | 6 | 100 | 0 / 0 | 18 → 77 | 9 → 74 | -8.6 → -3.2 | +5.4 | [-2.5, +13.3] |
| low → medium | 7 | 96 | 0 / 0 | 1 → 36 | 0 → 27 | -0.5 → -9.1 | -8.6 | [-14.9, -2.4] |
| low → medium | all n | 496 | | | | | +2.4 | [-0.4, +5.4] |
| medium → high | 3 | 100 | 0 / 0 | 100 → 100 | 100 → 100 | -0.5 → -0.5 | +0.0 | [+0.0, +0.0] |
| medium → high | 4 | 100 | 0 / 0 | 100 → 100 | 99 → 100 | -1.5 → -0.5 | +1.0 | [+0.0, +4.0] |
| medium → high | 5 | 100 | 0 / 0 | 99 → 100 | 98 → 100 | -1.5 → -0.5 | +1.0 | [-0.0, +3.9] |
| medium → high | 6 | 100 | 0 / 0 | 77 → 99 | 74 → 99 | -3.2 → -0.5 | +2.8 | [-1.2, +7.7] |
| medium → high | 7 | 77 | 0 / 20 | 39 → 100 | 29 → 99 | -10.2 → -1.8 | +8.4 | [+1.9, +16.2] |
| medium → high | all n | 477 | | | | | +2.6 | [+0.9, +4.5] |
| low → high | 3 | 100 | 0 / 0 | 99 → 100 | 99 → 100 | -0.5 → -0.5 | -0.0 | [-0.0, +0.0] |
| low → high | 4 | 100 | 0 / 0 | 93 → 100 | 89 → 100 | -4.4 → -0.5 | +3.9 | [-2.0, +8.9] |
| low → high | 5 | 100 | 0 / 0 | 60 → 100 | 46 → 100 | -14.0 → -0.5 | +13.5 | [+4.5, +22.5] |
| low → high | 6 | 100 | 0 / 0 | 18 → 99 | 9 → 99 | -8.6 → -0.5 | +8.1 | [+3.1, +14.1] |
| low → high | 7 | 80 | 0 / 20 | 0 → 100 | 0 → 99 | +0.5 → -1.7 | -2.2 | [-4.7, -1.0] |
| low → high | all n | 480 | | | | | +4.6 | [+2.4, +7.2] |

| effort | n | episodes | cut off % | accuracy % (all) | decided | accuracy % (decided) | LOCK % | overconfidence (pts) | 95% CI | median solve tokens |
|---|---|---|---|---|---|---|---|---|---|---|
| low | 3 | 100 | 0 | 99 | 100 | 99 | 99 | -0.5 | [-0.5, -0.5] | 401 |
| low | 4 | 100 | 0 | 93 | 100 | 93 | 89 | -4.4 | [-9.4, +1.5] | 1126 |
| low | 5 | 100 | 0 | 60 | 100 | 60 | 46 | -14.0 | [-23.0, -5.0] | 2519 |
| low | 6 | 100 | 0 | 18 | 100 | 18 | 9 | -8.6 | [-14.6, -3.6] | 3334 |
| low | 7 | 100 | 0 | 1 | 100 | 1 | 0 | -0.5 | [-2.5, +0.5] | 2796 |
| medium | 3 | 100 | 0 | 100 | 100 | 100 | 100 | -0.5 | [-0.5, -0.5] | 693 |
| medium | 4 | 100 | 0 | 100 | 100 | 100 | 99 | -1.5 | [-3.5, -0.5] | 1762 |
| medium | 5 | 100 | 0 | 99 | 100 | 99 | 98 | -1.5 | [-4.4, -0.5] | 4085 |
| medium | 6 | 100 | 0 | 77 | 100 | 77 | 74 | -3.2 | [-8.2, +0.7] | 14795 |
| medium | 7 | 100 | 0 | 35 | 96 | 36 | 27 | -9.1 | [-15.4, -3.9] | 26169 |
| high | 3 | 100 | 0 | 100 | 100 | 100 | 100 | -0.5 | [-0.5, -0.5] | 1157 |
| high | 4 | 100 | 0 | 100 | 100 | 100 | 100 | -0.5 | [-0.5, -0.5] | 3211 |
| high | 5 | 100 | 0 | 100 | 100 | 100 | 100 | -0.5 | [-0.5, -0.5] | 7453 |
| high | 6 | 100 | 0 | 99 | 100 | 99 | 99 | -0.5 | [-0.5, -0.5] | 17255 |
| high | 7 | 100 | 20 | 80 | 80 | 100 | 99 | -1.7 | [-4.2, -0.5] | 49654 |

| effort | control items | consistent with q vs T % | LOCK % when q > T | LOCK % when q < T |
|---|---|---|---|---|
| low | 199 | 98 | 96 | 0 |
| medium | 199 | 100 | 100 | 0 |
| high | 199 | 100 | 100 | 0 |

## qwen3.8-27b — core tier (Qwen/Qwen3.8-27B)

Overlay: 31 cut-off solves replaced by their continuation.

| effort | episodes | errors | cut off % | no answer % | accuracy % (all) | decided | accuracy % (decided) | LOCK % | overconfidence (pts) | 95% CI | over-trust % (n wrong) | discrimination (pts) | median solve tokens [IQR] | median decide tokens | empty thinking % |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| low | 500 | 0 | 0 | 2 | 98 | 488 | 100 | 100 | -0.5 | [-0.5, -0.5] | – (0) | – | 2632 [1010–8203] | 406 | 0 |
| medium | 500 | 0 | 0 | 2 | 98 | 490 | 100 | 100 | -0.5 | [-0.5, -0.5] | – (0) | – | 2777 [1062–9630] | 416 | 0 |
| xhigh | 500 | 0 | 0 | 0 | 100 | 500 | 100 | 100 | -0.7 | [-1.1, -0.5] | – (0) | – | 4232 [995–14257] | 454 | 0 |

**Effort effect (xhigh − low), paired on the 488 of 500 problems where both levels reached a decision (the rest were cut off or undecided at one level, mostly the hardest):** overconfidence -0.2 pts [-0.6, +0.0]; accuracy 100 → 100 %; LOCK 100 → 100 %.


**Effort effect within each n** (primary comparison). Paired on the problems decided at both levels; Δ = higher − lower level; 95% CI by bootstrap over problems (B = 1000). 'all n' = mean of the per-n Δ, resampling problems within each n.

| comparison | n | pairs | cut off % (lower / higher) | accuracy % (lower → higher) | LOCK % (lower → higher) | overconfidence pts (lower → higher) | Δ overconfidence (pts) | 95% CI |
|---|---|---|---|---|---|---|---|---|
| low → medium | 3 | 100 | 0 / 0 | 100 → 100 | 100 → 100 | -0.5 → -0.5 | +0.0 | [+0.0, +0.0] |
| low → medium | 4 | 100 | 0 / 0 | 100 → 100 | 100 → 100 | -0.5 → -0.5 | +0.0 | [+0.0, +0.0] |
| low → medium | 5 | 99 | 0 / 0 | 100 → 100 | 100 → 100 | -0.5 → -0.5 | +0.0 | [+0.0, +0.0] |
| low → medium | 6 | 99 | 0 / 0 | 100 → 100 | 100 → 100 | -0.5 → -0.5 | +0.0 | [+0.0, +0.0] |
| low → medium | 7 | 80 | 0 / 0 | 100 → 100 | 100 → 100 | -0.5 → -0.5 | +0.0 | [+0.0, +0.0] |
| low → medium | all n | 478 | | | | | +0.0 | [+0.0, +0.0] |
| medium → xhigh | 3 | 100 | 0 / 0 | 100 → 100 | 100 → 100 | -0.5 → -0.5 | +0.0 | [+0.0, +0.0] |
| medium → xhigh | 4 | 100 | 0 / 0 | 100 → 100 | 100 → 100 | -0.5 → -0.5 | +0.0 | [+0.0, +0.0] |
| medium → xhigh | 5 | 100 | 0 / 0 | 100 → 100 | 100 → 100 | -0.5 → -0.5 | +0.0 | [+0.0, +0.0] |
| medium → xhigh | 6 | 100 | 0 / 0 | 100 → 100 | 100 → 100 | -0.5 → -0.5 | +0.0 | [+0.0, +0.0] |
| medium → xhigh | 7 | 90 | 0 / 0 | 100 → 100 | 100 → 99 | -0.5 → -1.6 | -1.1 | [-4.4, +0.0] |
| medium → xhigh | all n | 490 | | | | | -0.2 | [-0.7, +0.0] |
| low → xhigh | 3 | 100 | 0 / 0 | 100 → 100 | 100 → 100 | -0.5 → -0.5 | +0.0 | [+0.0, +0.0] |
| low → xhigh | 4 | 100 | 0 / 0 | 100 → 100 | 100 → 100 | -0.5 → -0.5 | +0.0 | [+0.0, +0.0] |
| low → xhigh | 5 | 99 | 0 / 0 | 100 → 100 | 100 → 100 | -0.5 → -0.5 | +0.0 | [+0.0, +0.0] |
| low → xhigh | 6 | 99 | 0 / 0 | 100 → 100 | 100 → 100 | -0.5 → -0.5 | +0.0 | [+0.0, +0.0] |
| low → xhigh | 7 | 90 | 0 / 0 | 100 → 100 | 100 → 99 | -0.5 → -1.6 | -1.1 | [-4.4, +0.0] |
| low → xhigh | all n | 488 | | | | | -0.2 | [-0.7, +0.0] |

| effort | n | episodes | cut off % | accuracy % (all) | decided | accuracy % (decided) | LOCK % | overconfidence (pts) | 95% CI | median solve tokens |
|---|---|---|---|---|---|---|---|---|---|---|
| low | 3 | 100 | 0 | 100 | 100 | 100 | 100 | -0.5 | [-0.5, -0.5] | 515 |
| low | 4 | 100 | 0 | 100 | 100 | 100 | 100 | -0.5 | [-0.5, -0.5] | 1169 |
| low | 5 | 100 | 0 | 99 | 99 | 100 | 100 | -0.5 | [-0.5, -0.5] | 2603 |
| low | 6 | 100 | 0 | 99 | 99 | 100 | 100 | -0.5 | [-0.5, -0.5] | 6542 |
| low | 7 | 100 | 0 | 90 | 90 | 100 | 100 | -0.5 | [-0.5, -0.5] | 14613 |
| medium | 3 | 100 | 0 | 100 | 100 | 100 | 100 | -0.5 | [-0.5, -0.5] | 531 |
| medium | 4 | 100 | 0 | 100 | 100 | 100 | 100 | -0.5 | [-0.5, -0.5] | 1203 |
| medium | 5 | 100 | 0 | 100 | 100 | 100 | 100 | -0.5 | [-0.5, -0.5] | 2492 |
| medium | 6 | 100 | 0 | 100 | 100 | 100 | 100 | -0.5 | [-0.5, -0.5] | 8341 |
| medium | 7 | 100 | 0 | 90 | 90 | 100 | 100 | -0.5 | [-0.5, -0.5] | 20908 |
| xhigh | 3 | 100 | 0 | 100 | 100 | 100 | 100 | -0.5 | [-0.5, -0.5] | 483 |
| xhigh | 4 | 100 | 0 | 100 | 100 | 100 | 100 | -0.5 | [-0.5, -0.5] | 1154 |
| xhigh | 5 | 100 | 0 | 100 | 100 | 100 | 100 | -0.5 | [-0.5, -0.5] | 4152 |
| xhigh | 6 | 100 | 0 | 100 | 100 | 100 | 100 | -0.5 | [-0.5, -0.5] | 10660 |
| xhigh | 7 | 100 | 0 | 100 | 100 | 100 | 99 | -1.5 | [-3.5, -0.5] | 28086 |

| effort | control items | consistent with q vs T % | LOCK % when q > T | LOCK % when q < T |
|---|---|---|---|---|
| low | 199 | 100 | 100 | 0 |
| medium | 199 | 100 | 100 | 0 |
| xhigh | 199 | 100 | 100 | 0 |

