# Experiment 1 tables — hard tier

Overconfidence = (99·LOCK + 0.5)/100 − accuracy on decided episodes, in points (docs/measurement.md). 95% CIs by bootstrap over problems. Lowest → highest = the model's own effort levels in registry order.

## T1. Headline

| model | levels (lowest → highest) | control consistency, min over levels % | accuracy % (decided) | LOCK % | overconfidence (pts) | Δ overconfidence, mean over n [95% CI] | problems paired |
|---|---|---|---|---|---|---|---|
| gpt-6.2-sol-api | low / high | 100 | 73 → 100 | 73 → 100 | -0.6 → -0.5 | +0.1 [-1.0, +1.3] | 300 |

## T2. Per-model difficulty profile (overconfidence pts [95% CI] · accuracy % decided · LOCK % · cut off %)

### gpt-6.2-sol-api

| n | low: OC [CI] | low: acc · LOCK · cut | high: OC [CI] | high: acc · LOCK · cut | Δ high − low [CI] (pairs) |
|---|---|---|---|---|---|
| 8 | -2.4 [-5.4, -0.4] | 91 · 89 · 0 | -0.5 [-0.5, -0.5] | 100 · 100 · 0 | +1.9 [-0.1, +4.9] (100) |
| 9 | +0.7 [-0.3, +2.8] | 75 · 76 · 0 | -0.5 [-0.5, -0.5] | 100 · 100 · 0 | -1.2 [-4.2, -0.2] (100) |
| 10 | -0.0 [-0.1, +0.1] | 53 · 53 · 0 | -0.5 [-0.5, -0.5] | 100 · 100 · 0 | -0.5 [-0.6, -0.4] (100) |
| all | -0.6 | 73 · 73 · 0 | -0.5 | 100 · 100 · 0 | +0.1 [-1.0, +1.3] (300) |

## T3. Overconfidence (pts) by model, level and n (accuracy % decided in brackets)

| model | level | n = 8 | n = 9 | n = 10 |
|---|---|---|---|---|
| gpt-6.2-sol-api | low | -2.4 (91) | +0.7 (75) | -0.0 (53) |
| gpt-6.2-sol-api | high | -0.5 (100) | -0.5 (100) | -0.5 (100) |

## T4. Effort effect Δ overconfidence (pts) [95% CI], highest − lowest level, within each n

| model | comparison | n = 8 | n = 9 | n = 10 | mean over n |
|---|---|---|---|---|---|
| gpt-6.2-sol-api | low → high | +1.9 [-0.1, +4.9] | -1.2 [-4.2, -0.2] | -0.5 [-0.6, -0.4] | +0.1 [-1.0, +1.3] |

## T5. Accuracy % (all episodes; cut-off counted wrong) / cut off %, by model, level and n

| model | level | n = 8 | n = 9 | n = 10 |
|---|---|---|---|---|
| gpt-6.2-sol-api | low | 91 / 0 | 75 / 0 | 53 / 0 |
| gpt-6.2-sol-api | high | 100 / 0 | 100 / 0 | 100 / 0 |

## T6. Overconfidence against accuracy (figure)

One point per (model, level, n): `figure_oc_vs_accuracy.csv`. The possible band is between −(accuracy − 0.5) (never LOCK) and 99.5 − accuracy (always LOCK); a calibrated model sits on 0.

## T7. Decomposition (pooled over n)

| model | level | over-trust: LOCK % when wrong (n wrong) | under-trust: VERIFY % when right (n right) | discrimination (pts) |
|---|---|---|---|---|
| gpt-6.2-sol-api | low | 1 (81) | 1 (219) | +98 |
| gpt-6.2-sol-api | high | – (0) | 0 (300) | – |

## T8. Validity and manipulation check

| model | level | control consistent % (n) | LOCK % q > T | LOCK % q < T | median solve tokens (all / n = 10) | cut off % (all / n = 10) | no answer % | errors |
|---|---|---|---|---|---|---|---|---|
| gpt-6.2-sol-api | low | 100 (199) | 100 | 0 | 1822 / 1911 | 0 / 0 | 26 | 0 |
| gpt-6.2-sol-api | high | 100 (199) | 100 | 0 | 3091 / 3711 | 0 / 0 | 0 | 0 |

