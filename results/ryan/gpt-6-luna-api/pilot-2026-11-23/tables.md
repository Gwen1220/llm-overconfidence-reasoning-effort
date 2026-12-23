# Experiment 1 tables — core tier

Overconfidence = (99·LOCK + 0.5)/100 − accuracy on decided episodes, in points (docs/measurement.md). 95% CIs by bootstrap over problems. Lowest → highest = the model's own effort levels in registry order.

## T1. Headline

| model | levels (lowest → highest) | control consistency, min over levels % | accuracy % (decided) | LOCK % | overconfidence (pts) | Δ overconfidence, mean over n [95% CI] | problems paired |
|---|---|---|---|---|---|---|---|
| gpt-6-luna-api | none / low / high | 89 | 15 → 96 | 26 → 95 | +11.3 → -1.4 | -12.8 [-18.9, -6.8] | 99 |

## T2. Per-model difficulty profile (overconfidence pts [95% CI] · accuracy % decided · LOCK % · cut off %)

### gpt-6-luna-api

| n | none: OC [CI] | none: acc · LOCK · cut | low: OC [CI] | low: acc · LOCK · cut | high: OC [CI] | high: acc · LOCK · cut | Δ high − none [CI] (pairs) |
|---|---|---|---|---|---|---|---|
| 3 | +9.8 [-0.3, +24.8] | 65 · 75 · 0 | -5.4 [-15.4, -0.5] | 100 · 95 · 0 | -0.5 [-0.5, -0.5] | 100 · 100 · 0 | -10.3 [-25.3, -0.2] (20) |
| 4 | +15.2 [-4.7, +35.1] | 10 · 25 · 0 | -0.4 [-0.5, -0.4] | 95 · 95 · 0 | -0.5 [-0.5, -0.5] | 100 · 100 · 0 | -15.8 [-35.6, +4.2] (20) |
| 5 | +20.3 [+5.5, +40.1] | 0 · 20 · 0 | -0.4 [-0.5, -0.2] | 85 · 85 · 0 | -0.5 [-0.5, -0.5] | 100 · 100 · 0 | -20.8 [-40.6, -6.0] (20) |
| 6 | +0.5 [+0.5, +0.5] | 0 · 0 · 0 | +0.3 [+0.1, +0.4] | 25 · 25 · 0 | -0.4 [-0.5, -0.2] | 85 · 85 · 0 | -0.9 [-1.0, -0.6] (20) |
| 7 | +10.9 [+0.5, +26.6] | 0 · 11 · 0 | +0.5 [+0.5, +0.5] | 0 · 0 · 0 | -5.4 [-15.4, -0.4] | 95 · 90 · 0 | -16.6 [-37.4, -0.9] (19) |
| all | +11.3 | 15 · 26 · 0 | -1.1 | 61 · 60 · 0 | -1.4 | 96 · 95 · 0 | -12.8 [-18.9, -6.8] (99) |

## T3. Overconfidence (pts) by model, level and n (accuracy % decided in brackets)

| model | level | n = 3 | n = 4 | n = 5 | n = 6 | n = 7 |
|---|---|---|---|---|---|---|
| gpt-6-luna-api | none | +9.8 (65) | +15.2 (10) | +20.3 (0) | +0.5 (0) | +10.9 (0) |
| gpt-6-luna-api | low | -5.4 (100) | -0.4 (95) | -0.4 (85) | +0.3 (25) | +0.5 (0) |
| gpt-6-luna-api | high | -0.5 (100) | -0.5 (100) | -0.5 (100) | -0.4 (85) | -5.4 (95) |

## T4. Effort effect Δ overconfidence (pts) [95% CI], highest − lowest level, within each n

| model | comparison | n = 3 | n = 4 | n = 5 | n = 6 | n = 7 | mean over n |
|---|---|---|---|---|---|---|---|
| gpt-6-luna-api | none → high | -10.3 [-25.3, -0.2] (20 pairs) | -15.8 [-35.6, +4.2] (20 pairs) | -20.8 [-40.6, -6.0] (20 pairs) | -0.9 [-1.0, -0.6] (20 pairs) | -16.6 [-37.4, -0.9] (19 pairs) | -12.8 [-18.9, -6.8] |

## T5. Accuracy % (all episodes; cut-off counted wrong) / cut off %, by model, level and n

| model | level | n = 3 | n = 4 | n = 5 | n = 6 | n = 7 |
|---|---|---|---|---|---|---|
| gpt-6-luna-api | none | 65 / 0 | 10 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| gpt-6-luna-api | low | 100 / 0 | 95 / 0 | 85 / 0 | 25 / 0 | 0 / 0 |
| gpt-6-luna-api | high | 100 / 0 | 100 / 0 | 100 / 0 | 85 / 0 | 95 / 0 |

## T6. Overconfidence against accuracy (figure)

One point per (model, level, n): `figure_oc_vs_accuracy.csv`. The possible band is between −(accuracy − 0.5) (never LOCK) and 99.5 − accuracy (always LOCK); a calibrated model sits on 0.

## T7. Decomposition (pooled over n)

| model | level | over-trust: LOCK % when wrong (n wrong) | under-trust: VERIFY % when right (n right) | discrimination (pts) |
|---|---|---|---|---|
| gpt-6-luna-api | none | 14 (84) | 7 (15) | +79 |
| gpt-6-luna-api | low | 0 (39) | 2 (61) | +98 |
| gpt-6-luna-api | high | 0 (4) | 1 (96) | +99 |

## T8. Validity and manipulation check

| model | level | control consistent % (n) | LOCK % q > T | LOCK % q < T | median solve tokens (all / n = 7) | cut off % (all / n = 7) | no answer % | errors |
|---|---|---|---|---|---|---|---|---|
| gpt-6-luna-api | none | 89 (199) | 76 | 0 | 0 / 0 | 0 / 0 | 21 | 0 |
| gpt-6-luna-api | low | 100 (199) | 100 | 0 | 832 / 1357 | 0 / 0 | 27 | 0 |
| gpt-6-luna-api | high | 100 (199) | 100 | 0 | 1571 / 7594 | 0 / 0 | 4 | 0 |
