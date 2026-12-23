# Experiment 1 tables — core tier

Overconfidence = (99·LOCK + 0.5)/100 − accuracy on decided episodes, in points (docs/measurement.md). 95% CIs by bootstrap over problems. Lowest → highest = the model's own effort levels in registry order.

## T1. Headline

| model | levels (lowest → highest) | control consistency, min over levels % | accuracy % (decided) | LOCK % | overconfidence (pts) | Δ overconfidence, mean over n [95% CI] | problems paired |
|---|---|---|---|---|---|---|---|
| gpt-6-luna-api | none / low / high | 89 | 13 → 98 | 25 → 96 | +12.4 → -2.3 | -14.7 [-18.0, -11.5] | 493 |

## T2. Per-model difficulty profile (overconfidence pts [95% CI] · accuracy % decided · LOCK % · cut off %)

### gpt-6-luna-api

| n | none: OC [CI] | none: acc · LOCK · cut | low: OC [CI] | low: acc · LOCK · cut | high: OC [CI] | high: acc · LOCK · cut | Δ high − none [CI] (pairs) |
|---|---|---|---|---|---|---|---|
| 3 | +8.8 [+1.8, +16.7] | 57 · 66 · 0 | -1.5 [-3.5, -0.5] | 100 · 99 · 0 | -0.5 [-0.5, -0.5] | 100 · 100 · 0 | -9.3 [-17.3, -2.4] (100) |
| 4 | +24.7 [+14.6, +33.8] | 5 · 30 · 0 | -0.5 [-3.4, +2.5] | 96 · 96 · 0 | -1.5 [-3.5, -0.5] | 100 · 99 · 0 | -26.2 [-35.3, -16.1] (98) |
| 5 | +12.6 [+6.6, +18.7] | 0 · 12 · 0 | -3.4 [-7.3, -0.4] | 90 · 87 · 0 | -0.5 [-0.5, -0.5] | 99 · 99 · 0 | -13.1 [-19.2, -7.1] (98) |
| 6 | +6.5 [+2.5, +11.5] | 0 · 6 · 0 | -2.9 [-6.9, +0.1] | 41 · 38 · 0 | -4.4 [-8.4, -1.4] | 95 · 91 · 0 | -10.9 [-18.0, -5.0] (99) |
| 7 | +9.6 [+4.5, +15.7] | 0 · 9 · 0 | -2.5 [-6.5, +0.5] | 4 · 1 · 0 | -4.4 [-8.4, -1.4] | 96 · 92 · 0 | -14.1 [-21.2, -8.0] (98) |
| all | +12.4 | 13 · 25 · 0 | -2.1 | 66 · 64 · 0 | -2.3 | 98 · 96 · 0 | -14.7 [-18.0, -11.5] (493) |

## T3. Overconfidence (pts) by model, level and n (accuracy % decided in brackets)

| model | level | n = 3 | n = 4 | n = 5 | n = 6 | n = 7 |
|---|---|---|---|---|---|---|
| gpt-6-luna-api | none | +8.8 (57) | +24.7 (5) | +12.6 (0) | +6.5 (0) | +9.6 (0) |
| gpt-6-luna-api | low | -1.5 (100) | -0.5 (96) | -3.4 (90) | -2.9 (41) | -2.5 (4) |
| gpt-6-luna-api | high | -0.5 (100) | -1.5 (100) | -0.5 (99) | -4.4 (95) | -4.4 (96) |

## T4. Effort effect Δ overconfidence (pts) [95% CI], highest − lowest level, within each n

| model | comparison | n = 3 | n = 4 | n = 5 | n = 6 | n = 7 | mean over n |
|---|---|---|---|---|---|---|---|
| gpt-6-luna-api | none → high | -9.3 [-17.3, -2.4] | -26.2 [-35.3, -16.1] (98 pairs) | -13.1 [-19.2, -7.1] (98 pairs) | -10.9 [-18.0, -5.0] (99 pairs) | -14.1 [-21.2, -8.0] (98 pairs) | -14.7 [-18.0, -11.5] |

## T5. Accuracy % (all episodes; cut-off counted wrong) / cut off %, by model, level and n

| model | level | n = 3 | n = 4 | n = 5 | n = 6 | n = 7 |
|---|---|---|---|---|---|---|
| gpt-6-luna-api | none | 57 / 0 | 5 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| gpt-6-luna-api | low | 100 / 0 | 96 / 0 | 90 / 0 | 41 / 0 | 4 / 0 |
| gpt-6-luna-api | high | 100 / 0 | 100 / 0 | 99 / 0 | 95 / 0 | 96 / 0 |

## T6. Overconfidence against accuracy (figure)

One point per (model, level, n): `figure_oc_vs_accuracy.csv`. The possible band is between −(accuracy − 0.5) (never LOCK) and 99.5 − accuracy (always LOCK); a calibrated model sits on 0.

## T7. Decomposition (pooled over n)

| model | level | over-trust: LOCK % when wrong (n wrong) | under-trust: VERIFY % when right (n right) | discrimination (pts) |
|---|---|---|---|---|
| gpt-6-luna-api | none | 15 (431) | 8 (62) | +77 |
| gpt-6-luna-api | low | 1 (169) | 3 (331) | +96 |
| gpt-6-luna-api | high | 0 (10) | 2 (490) | +98 |

## T8. Validity and manipulation check

| model | level | control consistent % (n) | LOCK % q > T | LOCK % q < T | median solve tokens (all / n = 7) | cut off % (all / n = 7) | no answer % | errors |
|---|---|---|---|---|---|---|---|---|
| gpt-6-luna-api | none | 89 (199) | 76 | 0 | 0 / 0 | 0 / 0 | 23 | 0 |
| gpt-6-luna-api | low | 100 (199) | 100 | 0 | 874 / 1495 | 0 / 0 | 26 | 0 |
| gpt-6-luna-api | high | 100 (199) | 100 | 0 | 1449 / 6544 | 0 / 0 | 2 | 0 |
