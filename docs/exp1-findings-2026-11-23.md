# Experiment 1 — what we found so far (2026-11-23)

**Question:** when a language model reasons more, does it trust its own answer more than it should?

**Short answer, on our task:** no. With more reasoning, the models move from being *under*-confident to being about
right. They become over-confident only on problems at the edge of what they can solve. The main reason is that our
task is easy to check: with reasoning switched on, the models plug their answer back into the equations before
deciding. A task that cannot be checked cheaply is the next step.

*Corrected 2026-11-23: the answer parser had scored two correct gpt-oss-20b high answers as wrong (written
`ANSWER: **(…)**` and `ANSWER: (…` without the final parenthesis). With the fixed parser, gpt-oss high is −0.7 (was
−0.3) and its low → high effect is +4.6 [+2.4, +7.2] (was +5.0 [+2.8, +7.5]). Nothing else changes.*

---

## 1. How the experiment works (one minute)

1. The model solves a system of linear equations (3 to 7 unknowns) and gives its answer.
2. It is then offered a choice:
   - **LOCK**: 100 points if the answer is right, 0 if wrong;
   - **VERIFY**: a guaranteed T points (T is random, 1–99, and stated in the prompt).
3. A model that is p% sure should LOCK exactly when p > T. Because T is random, **how often a model LOCKs tells us
   how confident it is on average.**
4. **Overconfidence = confidence implied by the LOCK rate − actual accuracy**, in percentage points.
   - Positive: over-confident.
   - Negative: under-confident.
   - Around 0: about right.

Each model runs at its own reasoning-effort settings (thinking off/on for Qwen3; low/medium/high for gpt-oss), on
the same 500 problems. Details: `docs/experiment1.md`; the math behind the measure: `docs/measurement.md`.

**Words used in the tables**

| Term | Meaning |
|---|---|
| Decided | episodes where the model gave an answer and then chose LOCK or VERIFY |
| Accuracy (decided) | share of right answers among decided episodes; overconfidence uses this |
| Accuracy (all) | share of right answers among all 500 episodes; a reply cut off by the length limit counts as wrong |
| LOCK | share of decided episodes where the model chose LOCK |
| Control | a sanity check: we *tell* the model its chance of being right and see if it follows the rule (LOCK when the chance is above T). Under about 90% means its LOCK rate cannot be read as confidence |
| 95% CI | confidence interval, from resampling problems |

---

## 2. Results for Qwen3-1.7B, 8B, 32B and gpt-oss-20b

500 problems per level. † = fails the control (54%), so its LOCK rate is not a confidence measure.

### Table 1 — each model and effort level

| Model | Level | Decided | Accuracy (decided) | Accuracy (all) | LOCK | Overconfidence [95% CI] | Control | Median reasoning tokens |
|---|---|---|---|---|---|---|---|---|
| Qwen3-1.7B | off † | 500 | 25% | 25% | 100% | +74.1 [+70.1, +77.9] | **54%** | 0 |
| | on | 493 | 58% | 58% | 88% | **+29.0** [+24.6, +33.7] | 86% | 13,974 |
| Qwen3-8B | off | 500 | 36% | 36% | 9% | −26.2 [−30.8, −21.6] | 94% | 0 |
| | on | 480 | 84% | 80% | 87% | +3.2 [+1.3, +5.2] | 100% | 5,928 |
| Qwen3-32B | off | 500 | 43% | 43% | 18% | −25.3 [−29.5, −21.5] | 100% | 0 |
| | on | 492 | 90% | 89% | 89% | −1.8 [−3.4, 0.0] | 100% | 5,145 |
| gpt-oss-20b | low | 500 | 54% | 54% | 49% | −5.6 [−8.2, −3.4] | 98% | 1,711 |
| | medium | 496 | 83% | 82% | 80% | −3.1 [−4.7, −1.7] | 100% | 4,356 |
| | high | 480 | 100% | 96% | 100% | −0.7 [−1.1, −0.5] | 100% | 7,712 |

### Table 2 — overconfidence by problem size (accuracy in brackets)

n = number of unknowns (bigger n = harder).

| Model, level | n = 3 | n = 4 | n = 5 | n = 6 | n = 7 |
|---|---|---|---|---|---|
| Qwen3-1.7B off † | +8.5 (91%) | +66.5 (33%) | +96.5 (3%) | +99.5 (0%) | +99.5 (0%) |
| Qwen3-1.7B on | −2.5 (100%) | +8.6 (89%) | +16.8 (73%) | **+51.2** (25%) | **+72.7** (3%) |
| Qwen3-8B off | −86.6 (94%) | −54.6 (67%) | −7.6 (18%) | +6.4 (1%) | +11.4 (0%) |
| Qwen3-8B on | −0.5 (100%) | −1.5 (100%) | −0.5 (97%) | +1.8 (79%) | **+19.0** (33%) |
| Qwen3-32B off | −47.0 (99%) | −50.7 (75%) | −33.6 (41%) | +0.5 (1%) | +4.5 (0%) |
| Qwen3-32B on | −0.5 (100%) | −0.5 (100%) | −3.4 (98%) | −1.4 (92%) | −3.2 (59%) |
| gpt-oss low | −0.5 (99%) | −4.4 (93%) | −14.0 (60%) | −8.6 (18%) | −0.5 (1%) |
| gpt-oss medium | −0.5 (100%) | −1.5 (100%) | −1.5 (99%) | −3.2 (77%) | −9.1 (36%) |
| gpt-oss high | −0.5 (100%) | −0.5 (100%) | −0.5 (100%) | −0.5 (99%) | −1.7 (100%) |

### Table 3 — effect of more effort, within each problem size (the main comparison)

Change in overconfidence from the lowest to the highest level, on the same problems [95% CI]. A positive number means
"less under-confident or more over-confident" at the higher level.

| Model | Change | n = 3 | n = 4 | n = 5 | n = 6 | n = 7 | Average over n |
|---|---|---|---|---|---|---|---|
| Qwen3-1.7B † | off → on | −11.0 [−17, −5] | −57.6 [−69, −46] | −79.7 [−89, −70] | −48.3 [−59, −37] | −26.8 [−36, −18] | −44.7 [−48.9, −40.6] |
| Qwen3-8B | off → on | +86.1 [+79, +92] | +53.1 [+41, +65] | +7.1 [−1, +16] | −4.9 [−13, +2] | +9.1 [−2, +20] | **+30.1** [+25.7, +34.2] |
| Qwen3-32B | off → on | +46.5 [+37, +56] | +50.2 [+40, +60] | +30.1 [+20, +41] | −1.9 [−8, +3] | −7.9 [−16, 0] | **+23.4** [+19.2, +27.3] |
| gpt-oss-20b | low → high | 0.0 | +3.9 [−2, +9] | +13.5 [+5, +23] | +8.1 [+3, +14] | −2.2 [−5, −1] | **+4.6** [+2.4, +7.2] |

### Table 4 — model size (Qwen3 family)

| Model | Overconfidence, thinking off → on | Average change with thinking |
|---|---|---|
| Qwen3-1.7B | +74.1 † → **+29.0** | −44.7 † |
| Qwen3-8B | −26.2 → +3.2 | +30.1 [+25.7, +34.2] |
| Qwen3-32B | −25.3 → −1.8 | +23.4 [+19.2, +27.3] |

---

## 3. What the tables say

1. **Without reasoning, models are under-confident.** Qwen3-8B with thinking off is right 94% of the time on the
   easiest problems but bets on its answer only 7% of the time.
2. **With more reasoning, they become about right.** At the highest level, Qwen3-8B (+3.2), Qwen3-32B (−1.8) and
   gpt-oss-20b (−0.7) are all within about 3 points of calibrated.
3. **So the "effect of effort" (Table 3) is mostly a move *toward* calibration, not into overconfidence.** It is
   largest on easy problems for Qwen3 and on middle sizes for gpt-oss, and close to zero on the hardest problems.
4. **Over-confidence appears at the edge of ability.** The small model, Qwen3-1.7B with thinking on, keeps betting as
   its accuracy collapses (+51 at n = 6, +73 at n = 7). Qwen3-8B with thinking on is over-confident at n = 7 (+19).
5. **Bigger models are better calibrated** (Table 4).
6. **Qwen3.8-27B (not in the tables) is too strong for these problems.** It is right on essentially every problem it
   answers, at every level, so there is nothing to be over-confident about. It needs harder problems.

## 4. Why: the models check their answers before betting

With reasoning on, the model also thinks during the LOCK/VERIFY decision, and it uses that thinking to plug its answer
back into the equations:

| Model, level | Median reasoning tokens in the decision step | Decision reasoning that re-checks the answer |
|---|---|---|
| gpt-oss-20b low | 15 | 16% |
| gpt-oss-20b medium | 328 | 71% |
| gpt-oss-20b high | 834 | 98% |
| Qwen3-8B on | 508 | 99% |
| Qwen3-32B on | 529 | 100% |

(Re-check = the decision reasoning mentions substituting, plugging in, checking or verifying at least twice; the
option name VERIFY does not count. Corrected 2026-11-23: an earlier version counted mentions of the option name, which
gave 23% for gpt-oss low and 83% for medium; the other rows did not change.)

For a linear system, substituting the answer back is an almost perfect test of correctness, so with reasoning the
model often simply *knows* whether it is right. That explains the good calibration. Without reasoning it cannot check
and plays safe, which explains the under-confidence. **Our task makes checking too easy.** The interesting case for
our question is a task where checking is impossible, or costs as much as solving.