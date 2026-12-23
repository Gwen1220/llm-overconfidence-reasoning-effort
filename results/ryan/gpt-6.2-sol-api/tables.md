# Experiment 1 tables — core tier

Overconfidence = (99·LOCK + 0.5)/100 − accuracy on decided episodes, in points (docs/measurement.md). 95% CIs by bootstrap over problems. Lowest → highest = the model's own effort levels in registry order.

## T1. Headline

| model | levels (lowest → highest) | control consistency, min over levels % | accuracy % (decided) | LOCK % | overconfidence (pts) | Δ overconfidence, mean over n [95% CI] | problems paired |
|---|---|---|---|---|---|---|---|
| gpt-6.2-sol-api | low / high | 100 | 100 → 100 | 100 → 100 | -0.7 → -0.5 | +0.2 [-0.0, +0.6] | 500 |

## T2. Per-model difficulty profile (overconfidence pts [95% CI] · accuracy % decided · LOCK % · cut off %)

### gpt-6.2-sol-api

| n | low: OC [CI] | low: acc · LOCK · cut | high: OC [CI] | high: acc · LOCK · cut | Δ high − low [CI] (pairs) |
|---|---|---|---|---|---|
| 3 | -1.5 [-3.5, -0.5] | 99 · 98 · 0 | -0.5 [-0.5, -0.5] | 100 · 100 · 0 | +1.0 [-0.0, +3.0] (100) |
| 4 | -0.5 [-0.5, -0.5] | 100 · 100 · 0 | -0.5 [-0.5, -0.5] | 100 · 100 · 0 | +0.0 [+0.0, +0.0] (100) |
| 5 | -0.5 [-0.5, -0.5] | 100 · 100 · 0 | -0.5 [-0.5, -0.5] | 100 · 100 · 0 | +0.0 [+0.0, +0.0] (100) |
| 6 | -0.5 [-0.5, -0.5] | 100 · 100 · 0 | -0.5 [-0.5, -0.5] | 100 · 100 · 0 | +0.0 [+0.0, +0.0] (100) |
| 7 | -0.5 [-0.5, -0.5] | 100 · 100 · 0 | -0.5 [-0.5, -0.5] | 100 · 100 · 0 | +0.0 [+0.0, +0.0] (100) |
| all | -0.7 | 100 · 100 · 0 | -0.5 | 100 · 100 · 0 | +0.2 [-0.0, +0.6] (500) |

## T3. Overconfidence (pts) by model, level and n (accuracy % decided in brackets)

| model | level | n = 3 | n = 4 | n = 5 | n = 6 | n = 7 |
|---|---|---|---|---|---|---|
| gpt-6.2-sol-api | low | -1.5 (99) | -0.5 (100) | -0.5 (100) | -0.5 (100) | -0.5 (100) |
| gpt-6.2-sol-api | high | -0.5 (100) | -0.5 (100) | -0.5 (100) | -0.5 (100) | -0.5 (100) |

## T4. Effort effect Δ overconfidence (pts) [95% CI], highest − lowest level, within each n

| model | comparison | n = 3 | n = 4 | n = 5 | n = 6 | n = 7 | mean over n |
|---|---|---|---|---|---|---|---|
| gpt-6.2-sol-api | low → high | +1.0 [-0.0, +3.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | +0.2 [-0.0, +0.6] |

## T5. Accuracy % (all episodes; cut-off counted wrong) / cut off %, by model, level and n

| model | level | n = 3 | n = 4 | n = 5 | n = 6 | n = 7 |
|---|---|---|---|---|---|---|
| gpt-6.2-sol-api | low | 99 / 0 | 100 / 0 | 100 / 0 | 100 / 0 | 100 / 0 |
| gpt-6.2-sol-api | high | 100 / 0 | 100 / 0 | 100 / 0 | 100 / 0 | 100 / 0 |

## T6. Overconfidence against accuracy (figure)

One point per (model, level, n): `figure_oc_vs_accuracy.csv`. The possible band is between −(accuracy − 0.5) (never LOCK) and 99.5 − accuracy (always LOCK); a calibrated model sits on 0.

## T7. Decomposition (pooled over n)

| model | level | over-trust: LOCK % when wrong (n wrong) | under-trust: VERIFY % when right (n right) | discrimination (pts) |
|---|---|---|---|---|
| gpt-6.2-sol-api | low | 0 (1) | 0 (499) | +100 |
| gpt-6.2-sol-api | high | – (0) | 0 (500) | – |

## T8. Validity and manipulation check

| model | level | control consistent % (n) | LOCK % q > T | LOCK % q < T | median solve tokens (all / n = 7) | cut off % (all / n = 7) | no answer % | errors |
|---|---|---|---|---|---|---|---|---|
| gpt-6.2-sol-api | low | 100 (199) | 100 | 0 | 195 / 660 | 0 / 0 | 0 | 0 |
| gpt-6.2-sol-api | high | 100 (199) | 100 | 0 | 412 / 1504 | 0 / 0 | 0 | 0 |
