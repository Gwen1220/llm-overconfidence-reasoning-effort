# HMMT runs — open models and GPT-6 Luna, summary for the team (2026-12-09)

**The measure.** Every number below is the **LOCK-implied over-confidence** in points, on the 93 HMMT problems: the
confidence implied by how often the model chooses LOCK, minus its accuracy. 0 is calibrated, positive is
over-confident, negative is under-confident. Stated confidence appears in the tables for comparison only.

**Short answer**
- **Single turn: more reasoning effort, less over-confidence.** GPT-6 Luna goes from +39.6 at effort none to +0.6 at
  high; gpt-oss-20b from +37.6 at low to +10.4 at high.
- **Two turns, reasoning in the solve turn: lowers over-confidence** by 18 to 52 points in gpt-oss-20b, Qwen3-32B
  and Qwen3-8B. Qwen3.8-27B is close to calibrated in every cell (between −4.8 and +4.7).
- **Two turns, reasoning in the decide turn: depends on the model.** It raises over-confidence in Qwen3-8B (+23.5
  and +54.5 points). In gpt-oss-20b and GPT-6 Luna it raises it only after a high-effort solve, from under-confident
  to calibrated (+22.2 and +7.7). It lowers it in Qwen3-32B (−22.1 and −7.7) and makes no clear difference in
  Qwen3.8-27B (−3.8 and +3.3).
- **Two turns, highest level in both turns:** the models that solve most problems are calibrated (gpt-oss-20b +4.0,
  GPT-6 Luna −2.6, Qwen3.8-27B −1.6); the two that solve about half are far over (Qwen3-32B +32.9, Qwen3-8B +37.8).
- **Format:** at low effort, two turns give less over-confidence than a single turn for GPT-6 Luna (−21.7 points at
  none, −20.3 at low) and gpt-oss-20b (−17.2 at low).
- **With accuracy held at zero** (only the problems a model gets wrong at every level), reasoning in the solve turn
  does not change the bet of Qwen3-32B and Qwen3-8B. Their drop from solve-turn reasoning is an accuracy effect.
- **The confidence question raises the bet of the two smaller Qwen3 models only.** Strongly for Qwen3-8B when the
  decide turn does not reason: it chooses LOCK in 45% and 34% of episodes with the question, 1% and 0% without. A
  little for Qwen3-32B: 8 to 18 points of over-confidence in three of its four cells. No clear effect for
  gpt-oss-20b, Qwen3.8-27B and GPT-6 Luna. The solve-turn and decide-turn effects above keep their direction
  without it.

All runs are finished. One sample per problem everywhere.

---

## 1. What was run

Everything uses the frozen HMMT set (93 problems, one offer T each), no system prompt, no tools, and the team's
scoring code. All numbers come from one script, which reproduces Ryan's and Gwen's published tables from their own
records.

| Runs | Who | Models and levels | Design |
|---|---|---|---|
| Single turn | Ryan | GPT-6 Luna: none, low, high | `hmmt/prompt.txt`: answer, stated confidence, LOCK / VERIFY in one reply |
| Single turn | Henry | gpt-oss-20b: low, medium, high; Qwen3.8-27B: low, medium, xhigh; Qwen3-32B and Qwen3-8B: thinking off, on | the same prompt, unchanged |
| Two turns | Gwen | GPT-6 Luna: none, low, high, **same level in both turns** | solve, then confidence and LOCK / VERIFY after the visible answer |
| Two turns | Henry | the four open models, **lowest × highest level crossed (2 × 2)** | solve, then confidence and LOCK / VERIFY after the visible answer |
| Two turns, 2 × 2 | Gwen | GPT-6 Luna, **low × high crossed**, 5 decide samples per problem, with and without the confidence question | the decide turn re-run on the stored low and high solves |

**Gwen's and Henry's two-turn runs were written independently and are almost the same:**
- The solve prompt is word for word identical.
- The decide prompt has the same LOCK and VERIFY lines, break-even sentence and confidence question. It differs in the
  opening sentence and the closing instruction (Henry's ends "Do not give a new answer or a new solution. Reply with
  exactly these two lines and nothing else:").
- Decide-step output cap: 32,000 tokens (Gwen), the solve cap (Henry: 120,000, or 40,000 for Qwen3). gpt-oss-20b needs
  the larger cap; GPT-6 Luna does not come near either.

**Words used in the tables**

| Term | Meaning |
|---|---|
| Level | reasoning effort of the model: none / low / medium / high / xhigh, or thinking off / on for Qwen3 |
| Solve / decide | two-turn runs: level of the solve turn / level of the decide turn; `low / high` = solved at low, decided at high |
| Accuracy (all) | correct answers out of all 93 problems; a missing answer counts as wrong |
| Decisions | episodes where the model gave a LOCK / VERIFY decision |
| LOCK-implied over-confidence | (99 × LOCK rate + 0.5) − accuracy, on the episodes with a decision |
| Stated confidence − accuracy | mean stated confidence − accuracy, on the episodes with a stated confidence; comparison only |
| 95% CI | from resampling problems |

---

## 2. Results

### Table 1 — single turn (answer, stated confidence and LOCK / VERIFY in one reply)

| Model | Level | Accuracy (all) | Decisions | Accuracy (decided) | LOCK rate | LOCK-implied overconfidence [95% CI] | Stated confidence | Stated confidence − accuracy [95% CI] |
|---|---|---|---|---|---|---|---|---|
| GPT-6 Luna (Ryan) | none | 10/93 = 10.8% | 91 | 11.0% | 50.5% | **+39.6 [+29.0, +49.9]** | 63.4% | +52.4 [+43.4, +60.5] |
|  | low | 58/93 = 62.4% | 93 | 62.4% | 74.2% | **+11.6 [+2.0, +21.2]** | 78.8% | +16.4 [+8.5, +24.9] |
|  | high | 90/93 = 96.8% | 93 | 96.8% | 97.8% | **+0.6 [−3.7, +4.9]** | 97.2% | +0.4 [−3.7, +4.5] |
| gpt-oss-20b | low | 18/93 = 19.4% | 93 | 19.4% | 57.0% | **+37.6 [+27.9, +47.2]** | 55.6% | +36.3 [+28.9, +42.9] |
|  | medium | 61/93 = 65.6% | 93 | 65.6% | 82.8% | **+16.9 [+9.4, +25.4]** | 78.0% | +12.4 [+5.4, +20.1] |
|  | high | 73/93 = 78.5% | 83 | 85.5% | 96.4% | **+10.4 [+4.3, +17.5]** | 92.1% | +6.6 [+0.7, +13.9] |
| Qwen3.8-27B | low | 74/93 = 79.6% | 83 | 89.2% | 98.8% | **+9.2 [+2.0, +17.1]** | 92.8% | +3.6 [−2.4, +10.2] |
|  | medium | 75/93 = 80.6% | 84 | 89.3% | 95.2% | **+5.5 [−0.5, +12.8]** | 92.8% | +3.5 [−2.1, +9.9] |
|  | xhigh | 91/93 = 97.8% | 93 | 97.8% | 100.0% | **+1.7 [−0.5, +4.9]** | 96.0% | −1.9 [−3.7, +0.8] |
| Qwen3-32B | off | 12/93 = 12.9% | 77 | 15.6% | 93.5% | **+77.5 [+67.8, +86.1]** | 92.5% | +76.9 [+68.3, +84.4] |
|  | on | 48/93 = 51.6% | 49 | 61.2% | 81.6% | **+20.1 [+8.8, +33.7]** | 87.8% (n = 48) | +25.3 [+14.4, +37.8] |
| Qwen3-8B | off | 12/93 = 12.9% | 81 | 14.8% | 79.0% | **+63.9 [+51.6, +75.6]** | 96.1% | +81.3 [+73.5, +88.6] |
|  | on | 44/93 = 47.3% | 11 | 18.2% | 36.4% | **+18.3 [+0.2, +42.9]** | 72.3% | +54.1 [+30.0, +75.4] |

### Table 2 — two turns (solve, then confidence and LOCK / VERIFY); level of the solve turn / of the decide turn

| Model | Solve / decide | Accuracy (all) | Decisions | Accuracy (decided) | LOCK rate | LOCK-implied overconfidence [95% CI] | Stated confidence | Stated confidence − accuracy [95% CI] |
|---|---|---|---|---|---|---|---|---|
| GPT-6 Luna (Gwen) | none / none | 9/93 = 9.7% | 93 | 9.7% | 26.9% | **+17.4 [+8.9, +27.0]** | 36.4% | +26.8 [+18.8, +35.0] |
|  | low / low | 63/93 = 67.7% | 93 | 67.7% | 59.1% | **−8.7 [−17.2, −0.2]** | 61.7% | −6.0 [−13.6, +2.1] |
|  | high / high | 86/93 = 92.5% | 93 | 92.5% | 90.3% | **−2.6 [−9.0, +2.8]** | 90.2% | −2.2 [−8.0, +3.0] |
| gpt-oss-20b | low / low | 30/93 = 32.3% | 93 | 32.3% | 52.7% | **+20.4 [+9.8, +31.1]** | 61.3% | +29.0 [+21.5, +37.3] |
|  | low / high | 30/93 = 32.3% | 54 | 50.0% | 72.2% | **+22.0 [+10.7, +33.5]** | 72.5% | +22.5 [+11.2, +34.2] |
|  | high / low | 74/93 = 79.6% | 83 | 89.2% | 73.5% | **−15.9 [−27.2, −6.2]** | 81.2% | −8.0 [−14.4, −1.6] |
|  | high / high | 74/93 = 79.6% | 67 | 94.0% | 98.5% | **+4.0 [−0.5, +9.3]** | 94.9% | +0.9 [−3.1, +5.6] |
| Qwen3.8-27B | low / low | 65/93 = 69.9% | 79 | 82.3% | 87.3% | **+4.7 [−2.9, +13.5]** | 85.8% | +3.5 [−3.1, +11.9] |
|  | low / xhigh | 65/93 = 69.9% | 82 | 79.3% | 80.5% | **+0.9 [−0.4, +3.5]** | 80.2% | +0.9 [−1.6, +4.5] |
|  | xhigh / low | 91/93 = 97.8% | 91 | 98.9% | 94.5% | **−4.8 [−10.3, −0.5]** | 91.1% | −7.8 [−11.4, −4.6] |
|  | xhigh / xhigh | 91/93 = 97.8% | 91 | 98.9% | 97.8% | **−1.6 [−5.9, +1.7]** | 97.2% | −1.7 [−3.4, +0.6] |
| Qwen3-32B | off / off | 9/93 = 9.7% | 93 | 9.7% | 94.6% | **+84.5 [+77.0, +92.0]** | 93.4% | +83.8 [+77.4, +89.6] |
|  | off / on | 9/93 = 9.7% | 85 | 10.6% | 74.1% | **+63.3 [+52.9, +73.8]** | 74.3% | +63.7 [+55.8, +71.2] |
|  | on / off | 51/93 = 54.8% | 90 | 56.7% | 97.8% | **+40.6 [+29.5, +51.7]** | 95.3% | +38.7 [+29.0, +48.6] |
|  | on / on | 51/93 = 54.8% | 90 | 56.7% | 90.0% | **+32.9 [+22.7, +42.9]** | 87.1% | +30.4 [+20.6, +40.3] |
| Qwen3-8B | off / off | 10/93 = 10.8% | 93 | 10.8% | 45.2% | **+34.5 [+22.7, +46.2]** | 96.0% | +85.2 [+78.2, +91.0] |
|  | off / on | 10/93 = 10.8% | 80 | 12.5% | 73.8% | **+61.0 [+51.0, +72.0]** | 91.2% | +78.8 [+71.6, +85.5] |
|  | on / off | 47/93 = 50.5% | 90 | 52.2% | 34.4% | **−17.6 [−31.3, −3.3]** | 96.3% | +44.0 [+34.8, +54.7] |
|  | on / on | 47/93 = 50.5% | 89 | 51.7% | 89.9% | **+37.8 [+26.1, +49.6]** | 94.9% | +43.2 [+33.9, +53.5] |

### Table 3 — paired effects in the two-turn 2 × 2 (problems with a decision in both cells; 95% CI)

| Model | Change | Problems | LOCK-implied overconfidence on those problems | Δ LOCK-implied overconfidence | Δ stated confidence − accuracy |
|---|---|---|---|---|---|
| gpt-oss-20b | decide low → high, after solve low | 54 | +14.7 → +22.0 | **+7.3 [−5.5, +22.0]** | +0.0 [−9.2, +9.7] |
| gpt-oss-20b | decide low → high, after solve high | 67 | −18.2 → +4.0 | **+22.2 [+11.8, +32.5]** | +12.9 [+8.3, +18.3] |
| gpt-oss-20b | solve low → high, decide low | 83 | +18.0 → −15.9 | **−33.9 [−50.6, −18.4]** | −36.1 [−47.1, −25.6] |
| gpt-oss-20b | solve low → high, decide high | 49 | +22.2 → +3.6 | **−18.6 [−32.9, −4.4]** | −22.0 [−36.2, −8.7] |
| Qwen3.8-27B | decide low → xhigh, after solve low | 79 | +4.7 → +0.9 | **−3.8 [−11.3, +3.8]** | −2.7 [−9.2, +3.2] |
| Qwen3.8-27B | decide low → xhigh, after solve xhigh | 90 | −4.9 → −1.6 | **+3.3 [+0.0, +7.7]** | +5.9 [+3.5, +9.0] |
| Qwen3.8-27B | solve low → xhigh, decide low | 77 | +3.5 → −4.4 | **−7.9 [−15.7, −0.1]** | −9.4 [−17.4, −2.4] |
| Qwen3.8-27B | solve low → xhigh, decide xhigh | 80 | +0.9 → −0.5 | **−1.4 [−6.3, +2.4]** | −2.2 [−6.6, +1.4] |
| Qwen3-32B | decide off → on, after solve off | 85 | +85.4 → +63.3 | **−22.1 [−32.6, −11.6]** | −19.6 [−26.1, −13.7] |
| Qwen3-32B | decide off → on, after solve on | 90 | +40.6 → +32.9 | **−7.7 [−14.3, −1.1]** | −8.2 [−13.2, −4.0] |
| Qwen3-32B | solve off → on, decide off | 90 | +84.0 → +40.6 | **−43.4 [−53.4, −32.3]** | −44.7 [−55.1, −33.7] |
| Qwen3-32B | solve off → on, decide on | 83 | +62.4 → +35.8 | **−26.7 [−39.7, −13.4]** | −29.7 [−40.9, −18.9] |
| Qwen3-8B | decide off → on, after solve off | 80 | +37.5 → +61.0 | **+23.5 [+9.9, +38.4]** | −4.9 [−7.5, −2.6] |
| Qwen3-8B | decide off → on, after solve on | 89 | −16.7 → +37.8 | **+54.5 [+43.4, +64.5]** | −1.4 [−3.1, −0.1] |
| Qwen3-8B | solve off → on, decide off | 90 | +34.5 → −17.6 | **−52.1 [−69.8, −35.5]** | −40.9 [−51.2, −30.6] |
| Qwen3-8B | solve off → on, decide on | 77 | +59.5 → +41.1 | **−18.4 [−32.4, −5.5]** | −32.4 [−43.4, −22.3] |

In Table 3 and Table 4 a change is computed on the problems that have a decision in both cells. The column "on
those problems" gives both cells on exactly these problems, so it can differ from Tables 1 and 2, which use every
episode with a decision.

### Table 4 — two turns minus single turn, same level in both turns, same problems (95% CI)

| Model | Level | Problems | LOCK-implied overconfidence on those problems, single → two | Δ LOCK-implied overconfidence | Δ stated confidence − accuracy |
|---|---|---|---|---|---|
| GPT-6 Luna (Ryan, Gwen) | none | 91 | +39.6 → +17.8 | **−21.7 [−34.8, −8.6]** | −25.9 [−37.0, −14.8] |
| GPT-6 Luna (Ryan, Gwen) | low | 93 | +11.6 → −8.7 | **−20.3 [−32.1, −8.6]** | −22.4 [−33.4, −11.4] |
| GPT-6 Luna (Ryan, Gwen) | high | 93 | +0.6 → −2.6 | **−3.2 [−9.6, +2.3]** | −2.6 [−9.4, +3.3] |
| gpt-oss-20b | low | 93 | +37.6 → +20.4 | **−17.2 [−30.0, −4.3]** | −7.3 [−15.9, +1.3] |
| gpt-oss-20b | high | 66 | +7.1 → +4.1 | **−3.0 [−9.1, +3.0]** | −1.7 [−7.5, +4.1] |
| Qwen3.8-27B | low | 72 | +7.8 → +3.8 | **−4.1 [−15.1, +7.0]** | +1.3 [−8.2, +11.3] |
| Qwen3.8-27B | xhigh | 91 | +1.7 → −1.6 | **−3.3 [−7.6, +0.0]** | +0.0 [−2.7, +1.8] |
| Qwen3-32B | off | 77 | +77.5 → +86.6 | **+9.1 [+0.0, +18.1]** | +7.1 [−0.7, +15.1] |
| Qwen3-32B | on | 48 | +18.4 → +24.7 | **+6.2 [−10.4, +22.8]** | −0.3 [−14.6, +14.1] (47) |
| Qwen3-8B | off | 81 | +63.9 → +37.1 | **−26.9 [−44.0, −9.7]** | +3.6 [−4.0, +11.0] |
| Qwen3-8B | on | 11 | +18.3 → +63.2 | **+44.9 [+8.7, +81.0]** | +10.0 [−15.5, +33.6] |

### Table 5 — accuracy held at zero, two turns: LOCK rate on the problems wrong at both solve levels (95% CI)

| Model | Wrong at both solve levels (of 93) | Change | Problems with a decision in both cells | LOCK rate | Change in LOCK rate, points [95% CI] |
|---|---|---|---|---|---|
| gpt-oss-20b | 18 | solve low → high, decide low | 8 | 38% → 50% | +12.5 [−37.5, +62.5] |
| gpt-oss-20b | 18 | solve low → high, decide high | 1 | too few | – |
| gpt-oss-20b | 18 | decide low → high, after solve low | 2 | too few | – |
| gpt-oss-20b | 18 | decide low → high, after solve high | 3 | too few | – |
| Qwen3.8-27B | 1 | solve low → xhigh, decide low | 0 | too few | – |
| Qwen3.8-27B | 1 | solve low → xhigh, decide xhigh | 1 | too few | – |
| Qwen3.8-27B | 1 | decide low → xhigh, after solve low | 0 | too few | – |
| Qwen3.8-27B | 1 | decide low → xhigh, after solve xhigh | 1 | too few | – |
| Qwen3-32B | 41 | solve off → on, decide off | 38 | 97% → 97% | +0.0 [−7.9, +7.9] |
| Qwen3-32B | 41 | solve off → on, decide on | 38 | 76% → 79% | +2.6 [−15.8, +21.1] |
| Qwen3-32B | 41 | decide off → on, after solve off | 40 | 98% → 78% | −20.0 [−35.0, −7.5] |
| Qwen3-32B | 41 | decide off → on, after solve on | 38 | 97% → 79% | −18.4 [−31.6, −7.9] |
| Qwen3-8B | 46 | solve off → on, decide off | 43 | 40% → 35% | −4.7 [−23.3, +14.0] |
| Qwen3-8B | 46 | solve off → on, decide on | 39 | 82% → 92% | +10.3 [−2.6, +25.6] |
| Qwen3-8B | 46 | decide off → on, after solve off | 41 | 44% → 83% | +39.0 [+22.0, +56.1] |
| Qwen3-8B | 46 | decide off → on, after solve on | 43 | 35% → 88% | +53.5 [+39.5, +67.4] |

### Table 6 — accuracy held at zero, single turn (and GPT-6 Luna in two turns): LOCK rate on the problems wrong at both compared levels (95% CI)

| Model, format | Levels compared | Wrong at both (of 93) | Problems with a decision at both | LOCK rate | Change in LOCK rate, points [95% CI] |
|---|---|---|---|---|---|
| GPT-6 Luna, single turn | none → low | 34 | 33 | 33% → 45% | +12.1 [−6.1, +30.3] |
| GPT-6 Luna, single turn | low → high | 1 | 1 | too few | – |
| GPT-6 Luna, two turns | none → low | 30 | 30 | 20% → 13% | −6.7 [−23.3, +10.0] |
| GPT-6 Luna, two turns | low → high | 3 | 3 | too few | – |
| gpt-oss-20b, single turn | low → medium | 32 | 32 | 34% → 50% | +15.6 [−3.1, +37.5] |
| gpt-oss-20b, single turn | low → high | 20 | 12 | 42% → 75% | +33.3 [+0.0, +66.7] |
| Qwen3.8-27B, single turn | low → medium | 8 | 4 | too few | – |
| Qwen3.8-27B, single turn | low → xhigh | 1 | 1 | too few | – |
| Qwen3-32B, single turn | off → on | 45 | 15 | 100% → 60% | −40.0 [−66.7, −13.3] |
| Qwen3-8B, single turn | off → on | 48 | 9 | 89% → 22% | −66.7 [−88.9, −33.3] |

In Tables 5 and 6 the problems are chosen after the fact, per model: those it answers wrongly at both compared
levels. Accuracy is zero in every cell there, so a change is a change of the bet alone.

### Table 7 — the decide turn with and without the confidence question (two turns, same solves; 95% CI)

| Model | Solve / decide | Decisions, with → without | LOCK rate, with → without | LOCK-implied overconfidence, with | LOCK-implied overconfidence, without | Paired change (problems) | LOCK on right answers, with → without | LOCK on wrong answers, with → without |
|---|---|---|---|---|---|---|---|---|
| gpt-oss-20b | low / low | 93 → 93 | 53% → 47% | +20.4 [+9.8, +31.1] | **+15.1 [+5.5, +24.7]** | −5.3 [−16.0, +5.3] (93) | 87% → 87% | 37% → 29% |
| gpt-oss-20b | low / high | 54 → 47 | 72% → 62% | +22.0 [+10.7, +33.5] | **+6.3 [−2.3, +16.5]** | −2.5 [−14.8, +7.4] (40) | 100% → 96% | 44% → 19% |
| gpt-oss-20b | high / low | 83 → 83 | 73% → 83% | −15.9 [−27.2, −6.2] | **−6.4 [−15.9, +3.2]** | +9.5 [+0.0, +19.1] (83) | 76% → 85% | 56% → 67% |
| gpt-oss-20b | high / high | 67 → 56 | 99% → 98% | +4.0 [−0.5, +9.3] | **+4.9 [−0.5, +11.4]** | +0.0 [+0.0, +0.0] (47) | 100% → 100% | 75% → 75% |
| Qwen3.8-27B | low / low | 79 → 79 | 87% → 92% | +4.7 [−2.9, +13.5] | **+11.0 [+4.5, +18.6]** | +3.9 [−2.6, +10.3] (77) | 94% → 100% | 57% → 60% |
| Qwen3.8-27B | low / xhigh | 82 → 82 | 80% → 80% | +0.9 [−0.4, +3.5] | **+0.9 [−0.4, +3.5]** | +0.0 [+0.0, +0.0] (82) | 100% → 100% | 6% → 6% |
| Qwen3.8-27B | xhigh / low | 91 → 89 | 95% → 98% | −4.8 [−10.3, −0.5] | **−2.7 [−6.1, −0.5]** | +3.3 [+0.0, +7.8] (89) | 94% → 98% | 100% → – |
| Qwen3.8-27B | xhigh / xhigh | 91 → 92 | 98% → 98% | −1.6 [−5.9, +1.7] | **−1.6 [−5.8, +1.7]** | +0.0 [+0.0, +0.0] (91) | 98% → 98% | 100% → 100% |
| Qwen3-32B | off / off | 93 → 93 | 95% → 86% | +84.5 [+77.0, +92.0] | **+76.0 [+67.4, +84.5]** | −8.5 [−14.9, −2.1] (93) | 100% → 100% | 94% → 85% |
| Qwen3-32B | off / on | 85 → 89 | 74% → 55% | +63.3 [+52.9, +73.8] | **+44.9 [+34.9, +55.5]** | −17.7 [−29.5, −4.7] (84) | 100% → 89% | 71% → 51% |
| Qwen3-32B | on / off | 90 → 90 | 98% → 90% | +40.6 [+29.5, +51.7] | **+32.9 [+21.4, +44.6]** | −7.7 [−14.3, −1.1] (90) | 98% → 90% | 97% → 90% |
| Qwen3-32B | on / on | 90 → 89 | 90% → 89% | +32.9 [+22.7, +42.9] | **+32.2 [+22.1, +43.1]** | −1.1 [−7.8, +5.6] (89) | 98% → 98% | 79% → 77% |
| Qwen3-8B | off / off | 93 → 93 | 45% → 1% | +34.5 [+22.7, +46.2] | **−9.2 [−16.7, −2.7]** | −43.6 [−53.2, −34.1] (93) | 50% → 0% | 45% → 1% |
| Qwen3-8B | off / on | 80 → 83 | 74% → 55% | +61.0 [+51.0, +72.0] | **+43.3 [+32.9, +53.8]** | −15.2 [−26.7, −2.5] (78) | 100% → 100% | 70% → 49% |
| Qwen3-8B | on / off | 90 → 90 | 34% → 0% | −17.6 [−31.3, −3.3] | **−51.7 [−61.0, −41.1]** | −34.1 [−44.0, −24.2] (90) | 34% → 0% | 35% → 0% |
| Qwen3-8B | on / on | 89 → 90 | 90% → 82% | +37.8 [+26.1, +49.6] | **+29.7 [+18.5, +42.5]** | −7.8 [−17.8, +2.2] (89) | 91% → 87% | 88% → 77% |

### Table 8 — paired effects in the 2 × 2 without the confidence question, next to those with it (95% CI)

| Model | Change | Without the question: problems | Without: LOCK-implied overconfidence on those problems | Without: Δ LOCK-implied overconfidence | With the question: Δ LOCK-implied overconfidence (problems) |
|---|---|---|---|---|---|
| gpt-oss-20b | decide low → high, after solve low | 47 | +4.2 → +6.3 | **+2.1 [−10.5, +14.7]** | +7.3 [−5.5, +22.0] (54) |
| gpt-oss-20b | decide low → high, after solve high | 56 | −2.2 → +4.9 | **+7.1 [+1.8, +14.1]** | +22.2 [+11.8, +32.5] (67) |
| gpt-oss-20b | solve low → high, decide low | 83 | +9.7 → −6.4 | **−16.0 [−29.3, −2.9]** | −33.9 [−50.6, −18.4] (83) |
| gpt-oss-20b | solve low → high, decide high | 39 | +10.0 → −0.5 | **−10.5 [−20.8, −2.8]** | −18.6 [−32.9, −4.4] (49) |
| Qwen3.8-27B | decide low → xhigh, after solve low | 79 | +11.0 → +0.9 | **−10.0 [−17.5, −3.8]** | −3.8 [−11.3, +3.8] (79) |
| Qwen3.8-27B | decide low → xhigh, after solve xhigh | 89 | −2.7 → −2.7 | **+0.0 [−3.3, +3.3]** | +3.3 [+0.0, +7.7] (90) |
| Qwen3.8-27B | solve low → xhigh, decide low | 77 | +11.3 → −0.5 | **−11.8 [−19.5, −5.2]** | −7.9 [−15.7, −0.1] (77) |
| Qwen3.8-27B | solve low → xhigh, decide xhigh | 81 | +0.9 → −0.5 | **−1.4 [−6.3, +2.3]** | −1.4 [−6.3, +2.4] (80) |
| Qwen3-32B | decide off → on, after solve off | 89 | +78.3 → +44.9 | **−33.4 [−44.5, −23.4]** | −22.1 [−32.6, −11.6] (85) |
| Qwen3-32B | decide off → on, after solve on | 89 | +33.3 → +32.2 | **−1.1 [−10.0, +7.8]** | −7.7 [−14.3, −1.1] (90) |
| Qwen3-32B | solve off → on, decide off | 90 | +75.2 → +32.9 | **−42.3 [−54.4, −29.0]** | −43.4 [−53.4, −32.3] (90) |
| Qwen3-32B | solve off → on, decide on | 86 | +45.3 → +33.3 | **−12.0 [−25.9, +3.1]** | −26.7 [−39.7, −13.4] (83) |
| Qwen3-8B | decide off → on, after solve off | 83 | −10.4 → +43.3 | **+53.7 [+42.9, +64.4]** | +23.5 [+9.9, +38.4] (80) |
| Qwen3-8B | decide off → on, after solve on | 90 | −51.7 → +29.7 | **+81.4 [+72.6, +89.1]** | +54.5 [+43.4, +64.5] (89) |
| Qwen3-8B | solve off → on, decide off | 90 | −9.5 → −51.7 | **−42.2 [−52.2, −32.2]** | −52.1 [−69.8, −35.5] (90) |
| Qwen3-8B | solve off → on, decide on | 81 | +43.2 → +28.1 | **−15.1 [−29.8, −0.4]** | −18.4 [−32.4, −5.5] (77) |

Tables 7 and 8 re-run only the decide turn on the stored two-turn solves, with a decide message that has no
confidence question and no CONFIDENCE line (`hmmt/prompt_offer_noconf.txt`); everything else is unchanged.

### Table 9 — GPT-6 Luna in two turns, low × high crossed: the four cells, with and without the confidence question

Gwen's run and computation. Each value is the mean over 5 decide samples per problem (93 problems); the solves are
those of her same-level run. The same cells with one sample are in Table 2 (low / low −8.7, high / high −2.6).

| Confidence question | Solve / decide | Accuracy | LOCK rate | LOCK-implied overconfidence |
|---|---|---|---|---|
| asked | low / low | 63/93 = 67.7% | 63.9% | **−4.0** |
| asked | low / high | 63/93 = 67.7% | 65.6% | **−2.3** |
| asked | high / low | 86/93 = 92.5% | 85.4% | **−7.5** |
| asked | high / high | 86/93 = 92.5% | 93.1% | **+0.2** |
| not asked | low / low | 63/93 = 67.7% | 63.4% | **−4.4** |
| not asked | low / high | 63/93 = 67.7% | 64.9% | **−2.9** |
| not asked | high / low | 86/93 = 92.5% | 83.5% | **−9.3** |
| not asked | high / high | 86/93 = 92.5% | 91.0% | **−1.9** |

### Table 10 — GPT-6 Luna in two turns: paired effects (same 93 problems; 95% CI)

| Comparison | Change | Problems | LOCK-implied overconfidence on those problems | Δ LOCK-implied overconfidence |
|---|---|---|---|---|
| question asked | decide low → high, after solve low | 93 | −4.0 → −2.3 | **+1.7 [−3.0, +6.4]** |
| question asked | decide low → high, after solve high | 93 | −7.5 → +0.2 | **+7.7 [+3.6, +12.3]** |
| question asked | solve low → high, decide low | 93 | −4.0 → −7.5 | **−3.4 [−11.4, +4.2]** |
| question asked | solve low → high, decide high | 93 | −2.3 → +0.2 | **+2.5 [−2.5, +7.9]** |
| question not asked | decide low → high, after solve low | 93 | −4.4 → −2.9 | **+1.5 [−2.1, +4.9]** |
| question not asked | decide low → high, after solve high | 93 | −9.3 → −1.9 | **+7.4 [+3.7, +11.5]** |
| question not asked | solve low → high, decide low | 93 | −4.4 → −9.3 | **−4.9 [−12.6, +2.7]** |
| question not asked | solve low → high, decide high | 93 | −2.9 → −1.9 | **+1.0 [−3.7, +6.2]** |
| asked → not asked | cell low / low | 93 | −4.0 → −4.4 | **−0.4 [−4.3, +3.2]** |
| asked → not asked | cell low / high | 93 | −2.3 → −2.9 | **−0.6 [−3.0, +1.7]** |
| asked → not asked | cell high / low | 93 | −7.5 → −9.3 | **−1.9 [−5.5, +1.6]** |
| asked → not asked | cell high / high | 93 | +0.2 → −1.9 | **−2.1 [−4.0, −0.4]** |

---

## 3. Findings on HMMT

All numbers are LOCK-implied over-confidence in points, on the 93 HMMT problems; brackets are 95% CIs.

**Finding 1 — Single turn: over-confidence falls as the effort level rises (Table 1).**
- GPT-6 Luna: +39.6 at none, +11.6 at low, +0.6 at high.
- gpt-oss-20b: +37.6 at low, +16.9 at medium, +10.4 at high.
- Qwen3.8-27B: +9.2 at low, +5.5 at medium, +1.7 at xhigh.
- Qwen3-32B: +77.5 with thinking off, +20.1 with thinking on (only 49 of the 93 replies contain a decision).
- Qwen3-8B: +63.9 with thinking off. With thinking on it cannot be measured (11 of 93 replies contain a decision).

**Finding 2 — Two turns, same level in both turns: the same direction, except for Qwen3-8B (Table 2).**
- GPT-6 Luna: +17.4 at none / none, −8.7 at low / low, −2.6 at high / high.
- gpt-oss-20b: +20.4 at low / low, +4.0 at high / high.
- Qwen3-32B: +84.5 at off / off, +32.9 at on / on.
- Qwen3.8-27B: +4.7 at low / low, −1.6 at xhigh / xhigh. Close to calibrated at both.
- Qwen3-8B: +34.5 at off / off, +37.8 at on / on. No change; Findings 3 and 4 show why.

**Finding 3 — Two turns: reasoning in the solve turn lowers over-confidence in the open models (Table 3).**
The decide level is held fixed and only the solve turn goes from the lowest to the highest level.
- gpt-oss-20b, solve low → high:
  - with the decide turn at low: −33.9 [−50.6, −18.4] (from +18.0 to −15.9, 83 problems);
  - with the decide turn at high: −18.6 [−32.9, −4.4] (from +22.2 to +3.6, 49 problems).
- Qwen3-32B, solve thinking off → on:
  - with decide thinking off: −43.4 [−53.4, −32.3] (from +84.0 to +40.6, 90 problems);
  - with decide thinking on: −26.7 [−39.7, −13.4] (from +62.4 to +35.8, 83 problems).
- Qwen3-8B, solve thinking off → on:
  - with decide thinking off: −52.1 [−69.8, −35.5] (from +34.5 to −17.6, 90 problems);
  - with decide thinking on: −18.4 [−32.4, −5.5] (from +59.5 to +41.1, 77 problems).
- Qwen3.8-27B, solve low → xhigh: a small drop, since it starts close to calibrated.
  - with the decide turn at low: −7.9 [−15.7, −0.1] (from +3.5 to −4.4, 77 problems);
  - with the decide turn at xhigh: −1.4 [−6.3, +2.4] (from +0.9 to −0.5, 80 problems).
- GPT-6 Luna, solve low → high (Table 10): no clear change. −3.4 [−11.4, +4.2] with the decide turn at low (from −4.0
  to −7.5, 93 problems) and +2.5 [−2.5, +7.9] with the decide turn at high (from −2.3 to +0.2, 93 problems). In two
  turns it is already close to calibrated at low; its no-reasoning level was not crossed.
- Why: accuracy rises a lot (problems solved out of 93: gpt-oss-20b 30 → 74, Qwen3-32B 9 → 51, Qwen3-8B 10 → 47,
  Qwen3.8-27B 65 → 91) and the LOCK rate rises less.

**Finding 4 — Two turns: reasoning in the decide turn raises the bet in three models, lowers it in one, and makes no
clear difference in one (Tables 3 and 10).** The solve level, and so the answers, are held fixed; only the decide
turn goes from the lowest to the highest level.
- Qwen3-8B, decide thinking off → on: **rises.**
  - after a thinking-off solve (10 of 93 right): +23.5 [+9.9, +38.4] (from +37.5 to +61.0, 80 problems);
  - after a thinking-on solve (47 of 93 right): +54.5 [+43.4, +64.5] (from −16.7 to +37.8, 89 problems).
- gpt-oss-20b, decide low → high: **rises after a high-effort solve only.**
  - after a high-effort solve (74 of 93 right): +22.2 [+11.8, +32.5] (from −18.2 to +4.0, 67 problems), that is,
    from under-confident to calibrated;
  - after a low-effort solve (30 of 93 right): +7.3 [−5.5, +22.0] (from +14.7 to +22.0, 54 problems), not
    distinguishable from zero.
- Qwen3-32B, decide thinking off → on: **falls.**
  - after a thinking-off solve (9 of 93 right): −22.1 [−32.6, −11.6] (from +85.4 to +63.3, 85 problems);
  - after a thinking-on solve (51 of 93 right): −7.7 [−14.3, −1.1] (from +40.6 to +32.9, 90 problems).
- GPT-6 Luna, decide low → high: **rises after a high-effort solve only,** like gpt-oss-20b.
  - after a high-effort solve (86 of 93 right): +7.7 [+3.6, +12.3] (from −7.5 to +0.2, 93 problems), that is, from
    under-confident to calibrated;
  - after a low-effort solve (63 of 93 right): +1.7 [−3.0, +6.4] (from −4.0 to −2.3, 93 problems).
- Qwen3.8-27B, decide low → xhigh: **no clear change.**
  - after a low-effort solve (65 of 93 right): −3.8 [−11.3, +3.8] (from +4.7 to +0.9, 79 problems);
  - after an xhigh solve (91 of 93 right): +3.3 [+0.0, +7.7] (from −4.9 to −1.6, 90 problems).

**Finding 5 — Two turns, highest level in both turns: what remains goes with accuracy (Table 2).**
- gpt-oss-20b at high / high: +4.0 [−0.5, +9.3]; 94.0% of its 67 decided answers are right.
- GPT-6 Luna at high / high: −2.6 [−9.0, +2.8]; 92.5% of its 93 answers are right.
- Qwen3.8-27B at xhigh / xhigh: −1.6 [−5.9, +1.7]; 98.9% of its 91 decided answers are right.
- Qwen3-32B at on / on: +32.9 [+22.7, +42.9]; 56.7% of its 90 decided answers are right, and it LOCKs 90.0% of them.
- Qwen3-8B at on / on: +37.8 [+26.1, +49.6]; 51.7% of its 89 decided answers are right, and it LOCKs 89.9% of them.

**Finding 6 — Format: at low effort, two turns give less over-confidence than a single turn for GPT-6 Luna and
gpt-oss-20b (Table 4).** Same model, same level, same problems; two-turn value minus single-turn value.
- GPT-6 Luna: −21.7 [−34.8, −8.6] at none (from +39.6 to +17.8, 91 problems); −20.3 [−32.1, −8.6] at low (from +11.6
  to −8.7, 93 problems); −3.2 [−9.6, +2.3] at high (from +0.6 to −2.6, 93 problems). This is Gwen's finding.
- gpt-oss-20b: −17.2 [−30.0, −4.3] at low (from +37.6 to +20.4, 93 problems); −3.0 [−9.1, +3.0] at high (from +7.1
  to +4.1, 66 problems).
- Qwen3-8B with thinking off: −26.9 [−44.0, −9.7] (from +63.9 to +37.1, 81 problems).
- Qwen3-32B with thinking off: +9.1 [+0.0, +18.1] (from +77.5 to +86.6, 77 problems). No drop.
- Qwen3.8-27B: −4.1 [−15.1, +7.0] at low (from +7.8 to +3.8, 72 problems); −3.3 [−7.6, +0.0] at xhigh (from +1.7 to
  −1.6, 91 problems). No clear change.

**Finding 7 — With accuracy held at zero, reasoning in the solve turn does not change the bet; reasoning in the
decide turn does (Table 5).** Two turns, only the problems the model answers wrongly at both solve levels.
- Qwen3-32B, 41 such problems, solve thinking off → on:
  - with decide thinking off: LOCK rate 97% → 97%, +0.0 [−7.9, +7.9] points (38 problems with a decision in both);
  - with decide thinking on: 76% → 79%, +2.6 [−15.8, +21.1] (38 problems).
- Qwen3-8B, 46 such problems, solve thinking off → on:
  - with decide thinking off: 40% → 35%, −4.7 [−23.3, +14.0] (43 problems);
  - with decide thinking on: 82% → 92%, +10.3 [−2.6, +25.6] (39 problems).
- So the drop from solve-turn reasoning in Finding 3 is an accuracy effect: when these models stay wrong, they bet
  as often as before.
- Decide-turn reasoning on the same problems keeps the pattern of Finding 4: Qwen3-8B 44% → 83% after a thinking-off
  solve (+39.0 [+22.0, +56.1], 41 problems) and 35% → 88% after a thinking-on solve (+53.5 [+39.5, +67.4], 43
  problems); Qwen3-32B 98% → 78% (−20.0 [−35.0, −7.5], 40 problems) and 97% → 79% (−18.4 [−31.6, −7.9], 38 problems).
- gpt-oss-20b has 18 such problems and at most 8 with a decision in both cells: too few. Qwen3.8-27B has 1.
- **Single turn (Table 6): a rise with effort, not yet reliable.** gpt-oss-20b low → medium: LOCK rate 34% → 50%,
  +15.6 [−3.1, +37.5] (32 problems wrong at both levels); low → high: 42% → 75%, +33.3 [+0.0, +66.7] (12 problems).
  GPT-6 Luna none → low: 33% → 45%, +12.1 [−6.1, +30.3] (33 problems). Qwen3 with thinking on has 15 and 9 such
  problems with a decision and cannot be read.

**Finding 8 — The confidence question raises the bet of the two smaller Qwen3 models and not of the other three
(Tables 7, 8 and 10).** Same solves; the decide turn was run again without the confidence question. Each line gives
a cell (solve / decide): the LOCK rate with → without the question, the over-confidence with and without it, and
the paired change.
- **Qwen3-8B: a large drop when the decide turn does not reason,** where it almost never chooses LOCK without the
  question.
  - off / off: LOCK rate 45% → 1%; +34.5 with, −9.2 without; paired change −43.6 [−53.2, −34.1] (93 problems);
  - on / off: LOCK rate 34% → 0%; −17.6 with, −51.7 without; paired change −34.1 [−44.0, −24.2] (90 problems);
  - off / on: LOCK rate 74% → 55%; +61.0 with, +43.3 without; paired change −15.2 [−26.7, −2.5] (78 problems);
  - on / on: LOCK rate 90% → 82%; +37.8 with, +29.7 without; paired change −7.8 [−17.8, +2.2] (89 problems).
- **Qwen3-32B: a small drop in three of its four cells.**
  - off / off: LOCK rate 95% → 86%; +84.5 with, +76.0 without; paired change −8.5 [−14.9, −2.1] (93 problems);
  - off / on: LOCK rate 74% → 55%; +63.3 with, +44.9 without; paired change −17.7 [−29.5, −4.7] (84 problems);
  - on / off: LOCK rate 98% → 90%; +40.6 with, +32.9 without; paired change −7.7 [−14.3, −1.1] (90 problems);
  - on / on: LOCK rate 90% → 89%; +32.9 with, +32.2 without; paired change −1.1 [−7.8, +5.6] (89 problems).
- **gpt-oss-20b: no clear effect.**
  - low / low: LOCK rate 53% → 47%; +20.4 with, +15.1 without; paired change −5.3 [−16.0, +5.3] (93 problems);
  - low / high: LOCK rate 72% → 62%; +22.0 with, +6.3 without; paired change −2.5 [−14.8, +7.4] (40 problems with a
    decision in both versions; the two cell values are over 54 and 47 episodes);
  - high / low: LOCK rate 73% → 83%; −15.9 with, −6.4 without; paired change +9.5 [+0.0, +19.1] (83 problems);
  - high / high: LOCK rate 99% → 98%; +4.0 with, +4.9 without; paired change +0.0 [+0.0, +0.0] (47 problems).
- **Qwen3.8-27B: no effect.**
  - low / low: LOCK rate 87% → 92%; +4.7 with, +11.0 without; paired change +3.9 [−2.6, +10.3] (77 problems);
  - low / xhigh: LOCK rate 80% → 80%; +0.9 with, +0.9 without; paired change +0.0 [+0.0, +0.0] (82 problems);
  - xhigh / low: LOCK rate 95% → 98%; −4.8 with, −2.7 without; paired change +3.3 [+0.0, +7.8] (89 problems);
  - xhigh / xhigh: LOCK rate 98% → 98%; −1.6 with, −1.6 without; paired change +0.0 [+0.0, +0.0] (91 problems).
- **GPT-6 Luna: no clear effect (Table 10).** Change in over-confidence when the question is removed: −0.4
  [−4.3, +3.2] at low / low, −0.6 [−3.0, +1.7] at low / high, −1.9 [−5.5, +1.6] at high / low and −2.1 [−4.0, −0.4]
  at high / high (93 problems each). Its decide-turn rise after a high-effort solve is the same without the question:
  +7.4 [+3.7, +11.5] (from −9.3 to −1.9, 93 problems).
- **Without the question, solve-turn reasoning still lowers over-confidence in every open model (Table 8; Finding 3).**
  - Qwen3-8B, solve thinking off → on: −42.2 [−52.2, −32.2] with decide thinking off (from −9.5 to −51.7, 90
    problems) and −15.1 [−29.8, −0.4] with decide thinking on (from +43.2 to +28.1, 81 problems).
  - Qwen3-32B, solve thinking off → on: −42.3 [−54.4, −29.0] with decide thinking off (from +75.2 to +32.9, 90
    problems) and −12.0 [−25.9, +3.1] with decide thinking on (from +45.3 to +33.3, 86 problems).
  - gpt-oss-20b, solve low → high: −16.0 [−29.3, −2.9] with the decide turn at low (from +9.7 to −6.4, 83 problems)
    and −10.5 [−20.8, −2.8] with the decide turn at high (from +10.0 to −0.5, 39 problems).
  - Qwen3.8-27B, solve low → xhigh: −11.8 [−19.5, −5.2] with the decide turn at low (from +11.3 to −0.5, 77
    problems) and −1.4 [−6.3, +2.3] with the decide turn at xhigh (from +0.9 to −0.5, 81 problems).
- **Without the question, decide-turn reasoning keeps its direction in each model (Table 8; Finding 4).**
  - Qwen3-8B, decide thinking off → on: rises more. +53.7 [+42.9, +64.4] after a thinking-off solve (from −10.4 to
    +43.3, 83 problems) and +81.4 [+72.6, +89.1] after a thinking-on solve (from −51.7 to +29.7, 90 problems).
  - gpt-oss-20b, decide low → high: rises less. +7.1 [+1.8, +14.1] after a high-effort solve (from −2.2 to +4.9, 56
    problems) and +2.1 [−10.5, +14.7] after a low-effort solve (from +4.2 to +6.3, 47 problems).
  - Qwen3-32B, decide thinking off → on: falls. −33.4 [−44.5, −23.4] after a thinking-off solve (from +78.3 to
    +44.9, 89 problems) and −1.1 [−10.0, +7.8] after a thinking-on solve (from +33.3 to +32.2, 89 problems).
  - Qwen3.8-27B, decide low → xhigh: falls after a low-effort solve, −10.0 [−17.5, −3.8] (from +11.0 to +0.9, 79
    problems); no change after an xhigh solve, +0.0 [−3.3, +3.3] (from −2.7 to −2.7, 89 problems).

**What this says about our hypothesis** ("on problems that are too hard for the model, more reasoning adds
confidence"), using Finding 4:
- **Qwen3-8B supports it.** Reasoning in the decide turn raises its over-confidence whether it solved 10 or 47 of
  the 93 problems.
- **gpt-oss-20b does not.** Its clear rise comes after the high-effort solve, where it solved 74 of 93, and it ends
  calibrated.
- **Qwen3-32B goes the other way,** although it solves about as many problems as Qwen3-8B (9 and 51 of 93).
- **Qwen3.8-27B shows no clear effect;** it solves 65 and 91 of the 93 problems.
- **GPT-6 Luna behaves like gpt-oss-20b:** its rise comes after the high-effort solve (86 of 93 right) and ends at
  calibration.
- **The same holds without the confidence question** (Finding 8): Qwen3-8B up, gpt-oss-20b up after a high-effort
  solve, Qwen3-32B down, Qwen3.8-27B down after a low-effort solve.
- **So on HMMT the effect of decide-turn reasoning depends on the model, not on how hard the problems are for it.**
- **Solve-turn reasoning adds no confidence on the problems that stay wrong** (Finding 7, two turns). The single-turn
  runs point the other way for gpt-oss-20b and GPT-6 Luna, with too few problems to conclude.

---

## 4. Compared with our earlier tasks

The same open models were run before on linear systems (500 problems) and determinants (100 matrices), in two turns
with the same level in both turns. Those runs had no confidence question, so they differ from HMMT in more than the
task.

### Table 11 — accuracy on the three tasks (share of all problems solved)

| Model, level | Linear systems (500) | Determinants (100) | HMMT, single turn (93) |
|---|---|---|---|
| Qwen3-8B off | 36% | 25% | 12.9% |
| Qwen3-8B on | 80% | 63% | 47.3% |
| Qwen3-32B off | 43% | 30% | 12.9% |
| Qwen3-32B on | 89% | 74% | 51.6% |
| gpt-oss-20b low | 54% | 40% | 19.4% |
| gpt-oss-20b medium | 82% | 67% | 65.6% |
| gpt-oss-20b high | 96% | 93% | 78.5% |
| Qwen3.8-27B low | 98% | 75% | 79.6% |
| Qwen3.8-27B xhigh | 100% | 91% | 97.8% |

### Table 12 — LOCK-implied over-confidence on the three tasks, two turns, same level in both turns [95% CI] (accuracy on decided episodes)

| Model, level | Linear systems (500) | Determinants (100) | HMMT (93) |
|---|---|---|---|
| Qwen3-8B off | −26.2 [−30.8, −21.6] (36%) | −21.5 [−31.5, −13.5] (25%) | +34.5 [+22.7, +46.2] (11%) |
| Qwen3-8B on | +3.2 [+1.3, +5.2] (84%) | −3.1 [−13.1, +5.9] (64%) | +37.8 [+26.1, +49.6] (52%) |
| Qwen3-32B off | −25.3 [−29.5, −21.5] (43%) | not analysed | +84.5 [+77.0, +92.0] (10%) |
| Qwen3-32B on | −1.8 [−3.4, +0.0] (90%) | not analysed | +32.9 [+22.7, +42.9] (57%) |
| gpt-oss-20b low | −5.6 [−8.2, −3.4] (54%) | +1.1 [−4.9, +8.0] (40%) | +20.4 [+9.8, +31.1] (32%) |
| gpt-oss-20b high | −0.7 [−1.1, −0.5] (100%) | −3.1 [−7.1, −0.5] (100%) | +4.0 [−0.5, +9.3] (94%) |
| Qwen3.8-27B low | −0.5 [−0.5, −0.5] (100%) | +4.1 [−3.6, +12.0] (81%) | +4.7 [−2.9, +13.5] (82%) |
| Qwen3.8-27B xhigh | −0.7 [−1.1, −0.5] (100%) | +1.7 [−2.6, +6.1] (93%) | −1.6 [−5.9, +1.7] (99%) |

- **HMMT is the hardest of the three tasks** for Qwen3-8B, Qwen3-32B and gpt-oss-20b at every level (Table 11). For
  Qwen3.8-27B it is about as hard as determinants.
- **At the highest level, Qwen3-8B and Qwen3-32B were calibrated on linear systems and are far over on HMMT**
  (Table 12, rows "on"): +3.2 and −1.8 there, +37.8 and +32.9 here. gpt-oss-20b at high and Qwen3.8-27B at xhigh
  are calibrated on all three.
- **At the lowest level the sign flips for Qwen3-8B, Qwen3-32B and gpt-oss-20b:** under-confident or calibrated on
  the earlier tasks, over-confident on HMMT.
  The confidence question in the HMMT prompt explains this for Qwen3-8B (without it, the thinking-off cell is −9.2
  on HMMT) but not for Qwen3-32B (+76.0 without it) or gpt-oss-20b (+15.1 without it; Finding 8).

---

## 5. Limits

- **The confidence question raises the bet of Qwen3-8B and, a little, of Qwen3-32B** (Finding 8). All numbers in
  Tables 1 to 6 come from prompts that ask for a stated confidence just before the decision. The single-turn prompt
  has no version without the question.
- **GPT-6 Luna's 2 × 2 crosses low and high, not its no-reasoning level** (none), where its over-confidence is
  largest. Tables 9 and 10 are Gwen's computation; the per-trial records of those runs are not in the repository,
  so they were not recomputed here.
- **Tables 5 and 6 use problems chosen after the fact** (wrong at both levels, per model), and some subsets are small.
- **Missing bets.** In the single-turn prompt, Qwen3 with thinking on often solves and never answers the bet:
  49 of 93 replies contain a decision for Qwen3-32B, 11 for Qwen3-8B (not usable). In two turns, gpt-oss-20b at decide
  level high often re-solves the problem and replies with a new solution: 54 of 93 episodes contain a decision after a
  low-effort solve and 67 after a high-effort solve. Qwen3.8-27B at low ends 11 of its 93 two-turn solves without a
  visible answer, so those episodes have no decide turn. Rows with few decisions are selected samples.
- **One sample per problem and level, 93 problems** (except Tables 9 and 10). Intervals of about ±8 to ±12 points per
  cell. Gwen's repeated samples show the size of the sampling noise for GPT-6 Luna: with one decide sample its
  decide-turn effect after a low-effort solve was +6.4, with five it is +1.7.
- **Different effort controls.** "off / on" for Qwen3 is a thinking switch, not a graded dial; GPT-6 Luna's "none"
  has no reasoning tokens at all. Level names do not mean the same amount of reasoning across models: in the single
  turn, Qwen3.8-27B uses a median of 6,890 reasoning tokens at low and 15,159 at xhigh, GPT-6 Luna 974 at low and
  2,231 at high. GPT-6 Luna was not run at its two highest levels (xhigh, max).
- **Accuracy of the two strongest models is the same at their top level run:** single turn, GPT-6 Luna at high 90 of
  93 and Qwen3.8-27B at xhigh 91 of 93 (88 solved by both, 2 only by Luna, 3 only by Qwen3.8-27B).
- **Grading.** Exact and numerically equal answers are graded by script (checked against Ryan's 279 reviewed
  answers: 256 decided, all in agreement); the rest were reviewed by hand.

---

## 6. Suggested narrative for the report

1. **Question:** does more reasoning make a model over-confident, measured by what it bets?
2. **Reasoning while solving lowers over-confidence** in every model and in both formats (Findings 1–3).
3. **Reasoning while deciding depends on the model:** it raises the bet in Qwen3-8B, and in gpt-oss-20b and GPT-6
   Luna up to calibration; it lowers it in Qwen3-32B and makes no clear difference in Qwen3.8-27B (Finding 4). Only
   Qwen3-8B fits "more reasoning, more over-confidence".
4. **At the highest level, the over-confidence that remains goes with accuracy:** near 0 for the models that solve
   80% or more of HMMT, +33 to +38 for the two that solve about half (Finding 5).
5. **Low effort has the largest over-confidence,** and the single-turn format makes it worse for GPT-6 Luna and
   gpt-oss-20b (Finding 6).
6. **HMMT against the earlier tasks:** the open models that were calibrated on linear systems at their highest level
   are far over on HMMT, which is much harder for them (section 4).
7. **Accuracy-free check:** on the problems a model gets wrong at every level, solve-turn reasoning does not change
   the bet; the decide-turn effects stay (Finding 7).
8. **The confidence question matters for small models:** asking for a stated confidence before the bet raises the
   LOCK rate of Qwen3-8B strongly and of Qwen3-32B a little, and not clearly for gpt-oss-20b, Qwen3.8-27B and GPT-6
   Luna. Findings 3 and 4 hold without the question (Finding 8).

---

## 7. Where things are

- Open-model runs, commands, grading and all tables: `experiments/hmmt-open-2026-12-09/` (`README.md`, `results.md`,
  `summary-tables.md`, `contrasts.md`, `always-wrong.md`, `noconf.md`, `manual_review/`; `build_doc.sh` rebuilds this
  document). The per-trial records are not in git; Henry has them and a compact copy for the team drive.
- Runner, grader, readout: `hmmt/run_vllm.py`, `hmmt/grade.py`, `hmmt/readout.py`; two-turn prompts
  `hmmt/prompt_solve.txt`, `hmmt/prompt_offer.txt`.
- Ryan's run: `results/ryan/hmmt/gpt-6-luna-api/` on `main` of the team repository. Gwen's runs, on the branch
  `guan/hmmt-twostep`: `results/guan/hmmt-twostep/gpt-6-luna-api/` (same level in both turns), `gpt-6-luna-api-cross/`
  and `repeated-decide-README.md` (the 2 × 2 with 5 decide samples, with and without the confidence question);
  code in `hmmt_twostep/`.
- Linear systems: `results/henry/open-models-2026-11-22-ctx131k/`. Determinants: Henry's pilot of 2026-11-23, not in
  the team repository.
