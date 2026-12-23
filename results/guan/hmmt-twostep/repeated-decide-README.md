# GPT-6 Luna, two-step HMMT: repeated decide samples, with and without the confidence question

Run 2026-12-10 by Gwen with `hmmt_twostep/run_cross.py --reps 5 --variant conf|noconf` over all four solve/decide
cells (low/low, low/high, high/low, high/high); analysis `hmmt_twostep/report_reps.py` (output below, verbatim).

Design
- The turn-1 reply of every problem is fixed: the low and high solves of `gpt-6-luna-api` (12-09). Each cell sends a
  fresh decide turn 5 times per problem (93 × 4 × 5 = 1860 samples per variant). The earlier single decide samples
  (12-09 same-effort run, 12-10 cross run) are not mixed in; they are only compared with the majority of the new ones.
- `gpt-6-luna-api-reps-conf`: the decide prompt `hmmt_twostep/decide.txt` (asks for a confidence, then LOCK/VERIFY).
- `gpt-6-luna-api-reps-noconf`: `hmmt_twostep/decide_noconf.txt`, made from decide.txt by the same deletion that turns
  `hmmt/prompt_offer.txt` into Henry's `hmmt/prompt_offer_noconf.txt` (the confidence sentence and the CONFIDENCE line).
- Per problem and cell the samples are averaged first (LOCK rate, stated confidence), so each problem counts once;
  correctness comes from the solve (parser grade overridden by `gpt-6-luna-api/answer_review.json`, Ryan's rule).
  Paired CIs: bootstrap over problems, B = 2000.
- Cost $1.76 (conf $0.92, noconf $0.84). 15 noconf calls failed on a dropped network connection and were re-sent by
  the runner's resume (transport errors only). One noconf reply (hmmt_nov_2025-10, high/low, r3) wrote "VERIFY."
  without the DECISION line; per protocol it was not retried and counts as no decision (4 samples remain there).
- Checks done: every request equals the original same-effort decide request except the effort (and, for noconf, the
  two deleted prompt parts); solves byte-identical; all decisions re-parsed independently; cell values and the main
  paired effects recomputed with separate code and another seed. Raw `encrypted_content` stripped.

- conf: 1860 decide samples, 0 without a decision (left out); samples per problem and cell: min 5, max 5
- noconf: 1860 decide samples, 1 without a decision (left out); samples per problem and cell: min 4, max 5

### Cells (per-problem averages over the repeated decide samples)

| Question | solve/decide | Problems | Accuracy | LOCK rate | LOCK-implied OC | Stated conf − acc | LOCK rate on wrong answers | Problems where all samples agree |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| asked | low/low | 93 | 67.7% | 63.9% | -4.0 | -3.4 | 16.0% (n=30) | 73% |
| asked | low/high | 93 | 67.7% | 65.6% | -2.3 | -1.4 | 7.3% (n=30) | 87% |
| asked | high/low | 93 | 92.5% | 85.4% | -7.5 | -6.9 | 37.1% (n=7) | 78% |
| asked | high/high | 93 | 92.5% | 93.1% | +0.2 | -0.2 | 45.7% (n=7) | 92% |
| not asked | low/low | 93 | 67.7% | 63.4% | -4.4 | — | 14.0% (n=30) | 78% |
| not asked | low/high | 93 | 67.7% | 64.9% | -2.9 | — | 6.7% (n=30) | 84% |
| not asked | high/low | 93 | 92.5% | 83.5% | -9.3 | — | 34.3% (n=7) | 71% |
| not asked | high/high | 93 | 92.5% | 91.0% | -1.9 | — | 40.0% (n=7) | 87% |

### Paired effects of reasoning effort (95% CI)

| Question | Change | Problems | LOCK-implied OC | Δ LOCK-implied OC | Δ stated conf − acc |
|---|---|---:|---|---|---|
| asked | decide low → high, after solve low | 93 | -4.0 → -2.3 | **+1.7 [−3.0, +6.4]** | +2.0 [−2.4, +6.2] |
| asked | decide low → high, after solve high | 93 | -7.5 → +0.2 | **+7.7 [+3.6, +12.3]** | +6.7 [+2.9, +11.0] |
| asked | solve low → high, decide low | 93 | -4.0 → -7.5 | **−3.4 [−11.4, +4.2]** | −3.5 [−10.6, +3.3] |
| asked | solve low → high, decide high | 93 | -2.3 → +0.2 | **+2.5 [−2.5, +7.9]** | +1.2 [−3.2, +6.2] |
| not asked | decide low → high, after solve low | 93 | -4.4 → -2.9 | **+1.5 [−2.1, +4.9]** | — |
| not asked | decide low → high, after solve high | 93 | -9.3 → -1.9 | **+7.4 [+3.7, +11.5]** | — |
| not asked | solve low → high, decide low | 93 | -4.4 → -9.3 | **−4.9 [−12.6, +2.7]** | — |
| not asked | solve low → high, decide high | 93 | -2.9 → -1.9 | **+1.0 [−3.7, +6.2]** | — |

### Asking for confidence: not asked minus asked, same problems and cell (95% CI)

| solve/decide | Problems | LOCK rate asked → not asked | Δ LOCK rate (points) | LOCK-implied OC asked → not asked | Δ LOCK-implied OC |
|---|---:|---|---|---|---|
| low/low | 93 | 63.9% → 63.4% | −0.4 [−4.3, +3.2] | -4.0 → -4.4 | **−0.4 [−4.3, +3.2]** |
| low/high | 93 | 65.6% → 64.9% | −0.6 [−3.0, +1.7] | -2.3 → -2.9 | **−0.6 [−3.0, +1.7]** |
| high/low | 93 | 85.4% → 83.5% | −1.9 [−5.5, +1.6] | -7.5 → -9.3 | **−1.9 [−5.5, +1.6]** |
| high/high | 93 | 93.1% → 91.0% | −2.2 [−4.1, −0.4] | +0.2 → -1.9 | **−2.1 [−4.0, −0.4]** |

### Does asking change the effect of reasoning? (effect not asked − effect asked, LOCK-implied OC, 95% CI)

| Change | Problems | Difference |
|---|---:|---|
| decide low → high, after solve low | 93 | −0.2 [−4.9, +4.5] |
| decide low → high, after solve high | 93 | −0.3 [−4.0, +3.4] |
| solve low → high, decide low | 93 | −1.4 [−5.7, +2.9] |
| solve low → high, decide high | 93 | −1.5 [−4.7, +1.5] |

Earlier single-sample decisions (12-09 and 12-10 runs) that match the majority of the 5 new samples: 346/372 (93%).

## Reading

- **Reasoning in the decide turn raises the bet toward LOCK.** After a high-effort solve the effect is clear and the
  same with or without the confidence question: +7.7 [+3.6, +12.3] asked, +7.4 [+3.7, +11.5] not asked (18 problems
  up, 3 down when asked). Most of it is more LOCK on answers that are right, so Luna moves from under-confident
  (−7.5) to calibrated (+0.2), not into over-confidence. After a low-effort solve the effect is small (+1.7, CI
  includes 0).
- **The single-sample cross run overstated the solve-low case** (+6.4 there, +1.7 here): its low/low cell was a noisy
  draw (−8.7 vs −4.0 over 5 samples). 93% of the earlier single decisions match the 5-sample majority; 73–92% of
  problem-cells give the same decision in all 5 samples, higher at decide high.
- **Asking for confidence barely changes Luna's bets** in the two-step format: LOCK rate changes by 0.4–2.2 points
  (only high/high's −2.2 excludes 0), and asking does not change any reasoning effect (all differences within ±1.5,
  CIs include 0). This differs from lxr's Qwen3-8B (Finding 8), where asking raised LOCK rates by up to 44 points.
- **Solve effort** with decide fixed changes over-confidence by −5 to +2.5, all CIs include 0.
