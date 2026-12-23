# GPT-6 Luna, two-step HMMT: solve and decide at different efforts

Run 2026-12-10 by Gwen with `hmmt_twostep/run_cross.py` (186 decide calls, 0 errors, $0.10).
Cells low/high and high/low (solve/decide) reuse the visible turn-1 replies of the same-effort run in
`../gpt-6-luna-api` and send a fresh decide turn at the other effort, so every contrast below is paired on identical
solves, as in the open-model 2 × 2 (docs/hmmt-findings-2026-12-09.md, Table 3). Correctness comes from that run's
grades (parser + answer_review.json, Ryan's rule). Raw responses have `encrypted_content` stripped.
Reproduce: `python3 hmmt_twostep/run_cross.py --out results/guan/hmmt-twostep/gpt-6-luna-api-cross --report`.

### Cells (two-step, GPT-6 Luna; correctness from the solve turn)

| solve/decide | n | accuracy | LOCK rate | LOCK-implied OC | stated conf − acc | median decide reasoning tokens |
|---|---:|---:|---:|---:|---:|---:|
| low/low | 93 | 67.7% | 59.1% | -8.7 | -6.0 | 476 |
| low/high | 93 | 67.7% | 65.6% | -2.3 | -2.7 | 709 |
| high/low | 93 | 92.5% | 86.0% | -6.8 | -5.9 | 461 |
| high/high | 93 | 92.5% | 90.3% | -2.6 | -2.2 | 741 |

### Paired effects (95% bootstrap CI over problems, B = 2000)

| Change | Problems | LOCK-implied OC | Δ LOCK-implied OC | Δ stated conf − acc |
|---|---:|---|---|---|
| decide low → high, after solve low | 93 | -8.7 → -2.3 | **+6.4 [-1.1, +13.8]** | +3.3 [-3.3, +10.6] |
| decide low → high, after solve high | 93 | -6.8 → -2.6 | **+4.3 [-1.1, +9.6]** | +3.7 [-2.0, +9.1] |
| solve low → high, decide low | 93 | -8.7 → -6.8 | **+1.9 [-7.7, +11.6]** | +0.1 [-8.5, +9.4] |
| solve low → high, decide high | 93 | -2.3 → -2.6 | **-0.2 [-8.7, +7.3]** | +0.5 [-7.3, +7.6] |

## Reading

- Superseded by the 5-sample run (repeated-decide-README.md): its low/low draw was noisy. More reasoning in the decide turn moves LOCK-implied over-confidence up by 4–6 points at both solve levels, the
  same direction as gpt-oss-20b and Qwen3-8B, but both CIs include 0. Luna starts under-confident (about −7 to −9),
  so here the extra decide reasoning brings it toward calibration rather than into over-confidence.
- With the decide effort fixed, the solve effort changes over-confidence by under 2 points (CIs about ±8–10), even
  though accuracy rises from 68% to 93%: the bet tracks accuracy. Unlike the open models, solve reasoning does not
  lower over-confidence here, because the two-step format already removed it at low effort.
