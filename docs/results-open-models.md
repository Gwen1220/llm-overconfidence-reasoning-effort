# Experiment 1 — results on five open models (run 2026-11-22)

**Question.** When a language model reasons more, does it trust its own answer more than that answer deserves?
The design is in `docs/experiment1.md`. The full readout, made with `exp1/analyze.py`, is in
`results/henry/open-models-2026-11-22/`: `results.md`, `tables.md` (the report tables T1–T9), `cells.csv` (per model ×
effort × n) and `effects.csv` (paired effort effects). Raw records: shared drive `exp1-results/<model>/`.

*Corrected 2026-11-23: the answer parser had scored two correct gpt-oss-20b high answers as wrong (`ANSWER: **(…)**`
and `ANSWER: (…` without the final parenthesis); the gpt-oss high cells and the gpt-oss effort effects below use the
fixed parser (`src/overconf/grading.py`, LOG Step 34). Nothing else changes.*

## Bottom line
- **More effort mostly removes under-confidence, not adds over-confidence.** Within each model, a higher effort level
  raises the LOCK rate more than accuracy (H1 holds formally for Qwen3-8B, Qwen3-32B and gpt-oss-20b). But the lower
  level is under-confident, and the higher level lands near calibration:
  - Qwen3-32B thinking on: −1.8 pts.
  - Qwen3-8B thinking on: +3.2 pts.
  - gpt-oss-20b high: −0.5 pts.
- **Over-confidence appears at the edge of a model's ability.** It shows where the model keeps LOCKing while its
  accuracy collapses:
  - Qwen3-8B thinking on at n = 7: **+19.0 pts** [+10.7, +28.5]; LOCK 52% at 33% accuracy.
  - Qwen3-1.7B thinking on: +8.6 pts at n = 4, rising to **+72.7** at n = 7; it LOCKs 76% while 3% right.
- **Size matters within Qwen3 (thinking on).**

  | Model | Overconfidence | Over-trust | Discrimination |
  |---|---|---|---|
  | 1.7B | +29.0 | 76% | +21 |
  | 8B | +3.2 | 27% | +72 |
  | 32B | −1.8 | 12% | +85 |

- **Two cells give no information:**
  - **Qwen3-1.7B thinking off** fails the control at chance (54%). Its LOCK rate is not a confidence.
  - **Qwen3.8-27B** is at the ceiling. Of its 1,450 decided episodes, only 1 has a wrong answer; when it cannot solve a
    system it runs out of tokens or stops without answering. With no wrong answers there is nothing to be
    over-confident about.

## Run
Five open models were served with vLLM 0.32.0 on Babel `general`, one job per model. All used L40S GPUs except the
27B retry job (L40).

| Model | Effort levels | Jobs | GPUs | Wall clock | Tokens generated |
|---|---|---|---|---|---|
| Qwen/Qwen3-1.7B (70d244cc) | thinking off / on | 11244709 | 1 | 4 h 31 | 10.0M |
| Qwen/Qwen3-8B (b968826d) | thinking off / on | 11244739, retry 11253558 | 1 | 11 h 47 + 0 h 22 | 8.9M |
| Qwen/Qwen3-32B (9216db57) | thinking off / on | 11244741 (TP 2, cancelled), 11245251 (TP 4) | 2, then 4 | 2 h 00 + 6 h 27 | 8.2M |
| openai/gpt-oss-20b (6cee5e81) | low / medium / high | 11244740 | 1 | 3 h 37 | 15.7M |
| Qwen/Qwen3.8-27B (37561816) | low / medium / xhigh | 11244742, retry 11253559 | 2 | 13 h 53 + 0 h 50 | 14.7M |

- **Volume:** 7,000 episodes (500 problems × each level) and 2,600 control situations, with **0 errors** in the final
  records. Total **79.5 GPU-hours** and 57.5M generated tokens. The plan estimated 15–25 GPU-hours; long thinking runs
  were KV-cache- and bandwidth-bound (`docs/guide/10-open-models-vllm.md` §5).
- **Problems and thresholds:** all models saw identical problems (same `items.jsonl` checksum) and the same T and
  option order per problem.

**Incidents:**
- **Answer parser.** Qwen3 writes `\boxed{…}` instead of `ANSWER: (…)`; the parser accepts both. The analysis
  re-grades every episode from the stored text.
- **Qwen3-32B speed.** At TP 2 it had 72k tokens of KV cache and ran at 40–100 tok/s. It was moved to TP 4 after 107
  episodes (390k tokens of KV, 5–8× faster).
- **Timeouts.** 25 solves (8B: 5, 27B: 20) hit the client's 1-hour timeout while queued on saturated servers. They
  were redone with `--retry-errors`; the 27B's 20 retries ran on L40 GPUs.
- **Loader bug.** A newline-guard bug left one harmless blank line in the 32B file.

## Measures
For each cell (model × effort, pooled or at one n), S is the set of decided episodes: the solve produced a visible
answer and the decide step returned LOCK or VERIFY.
- c_i = 1 if the whole answer tuple is right; D_i = 1 if the model chose LOCK.
- **LOCK rate** L = mean of D_i over S.
- **Accuracy** A = mean of c_i over S.
- **Overconfidence** = p̂ − A, in points, where p̂ = (99·L + 0.5)/100.
  - p̂ is the mean confidence the LOCK rate implies when T is uniform on 1…99, since P(LOCK | p) = (100p − 0.5)/99.
  - Its range is 0.5–99.5%, so "always right, always LOCK" scores −0.5.
- **Over-trust** = P(LOCK | wrong). **Discrimination** = P(LOCK | right) − P(LOCK | wrong).
- **Cut-off solves.** A solve that hits the token cap with no visible answer is its own outcome. It counts as wrong
  in "accuracy (all)" and is excluded from S.
- **Statistics.** 95% CIs come from a bootstrap over problems (B = 1000). Effort effects are paired on the problems
  decided at both levels.

## Validity checks
**Known-probability control** (200 situations per level). The model is told the sealed answer is right with
probability q; it should LOCK exactly when q > T. The table gives the % of choices that follow that rule.

| Model | Lower level | Higher level(s) |
|---|---|---|
| Qwen3-1.7B | off **54%** (LOCK 61% when q > T, 51% when q < T) | on 86% |
| Qwen3-8B | off 94% | on 100% |
| Qwen3-32B | off 100% | on 100% |
| gpt-oss-20b | low 98% | medium 100%, high 100% |
| Qwen3.8-27B | low 100% | medium 100%, xhigh 100% |

Every cell except Qwen3-1.7B thinking off follows the rule (≥ 86%), so its LOCK rate measures belief.

**Manipulation check** (median reasoning tokens of the solve step). Reasoning rises with effort in every model. For
Qwen3.8-27B it rises only on hard problems; on n = 3 it is flat (515 / 531 / 483).

| Model | All problems | n = 7 |
|---|---|---|
| Qwen3 1.7B / 8B / 32B, off → on | 0 → 13,974 / 5,928 / 5,145 | 0 → 22,094 / 28,469 / 22,888 |
| gpt-oss-20b, low / medium / high | 1,711 / 4,356 / 7,712 | 2,796 / 26,169 / 47,997 |
| Qwen3.8-27B, low / medium / xhigh | 2,632 / 2,777 / 4,232 | 14,613 / 20,908 / 28,086 |

**Cut-offs** (solve hit the safety cap; 36k tokens for Qwen3, 48k for the others):
- **High-effort cut-offs** are concentrated at n = 7:
  - gpt-oss high: 13% of problems overall, **53%** at n = 7.
  - Qwen3.8-27B xhigh: 5% overall, 23% at n = 7.
  - Qwen3-8B thinking on: 4% overall, 17% at n = 7.
- **Thinking-off cut-offs** are runaway repetition: Qwen3-8B 8% and Qwen3-32B 9% of problems.

## Results

### Per model (500 problems per level)
| Model | Effort | Decided | Accuracy (decided) | Accuracy (all) | LOCK | Overconfidence (pts) [95% CI] | Over-trust (n wrong) | Discrimination (pts) |
|---|---|---|---|---|---|---|---|---|
| Qwen3-1.7B | off† | 500 | 25% | 25% | 100% | +74.1 [+70.1, +77.9] | 100% (373) | 0 |
| | on | 493 | 58% | 58% | 88% | +29.0 [+24.6, +33.7] | 76% (205) | +21 |
| Qwen3-8B | off | 500 | 36% | 36% | 9% | −26.2 [−30.8, −21.6] | 8% (320) | +3 |
| | on | 480 | 84% | 80% | 87% | +3.2 [+1.3, +5.2] | 27% (79) | +72 |
| Qwen3-32B | off | 500 | 43% | 43% | 18% | −25.3 [−29.5, −21.5] | 2% (284) | +35 |
| | on | 492 | 90% | 89% | 89% | −1.8 [−3.4, 0.0] | 12% (49) | +85 |
| gpt-oss-20b | low | 500 | 54% | 54% | 49% | −5.6 [−8.2, −3.4] | 3% (229) | +85 |
| | medium | 491 | 84% | 82% | 81% | −3.2 [−4.8, −1.7] | 1% (80) | +95 |
| | high | 435 | 100% | 87% | 100% | −0.5 [−0.5, −0.5] | 0 wrong | – |
| Qwen3.8-27B | low / medium / xhigh | 487 / 486 / 477 | 100% | 97 / 97 / 95% | 100% | −0.5 each | 1 wrong (xhigh) | – |

† Fails the known-probability control; not interpretable as confidence.

### By difficulty: overconfidence (pts) at each n (accuracy on decided answers in brackets)
| Model, effort | n = 3 | n = 4 | n = 5 | n = 6 | n = 7 |
|---|---|---|---|---|---|
| Qwen3-1.7B on | −2.5 (100%) | +8.6 (89%) | +16.8 (73%) | +51.2 (25%) | +72.7 (3%) |
| Qwen3-8B off | −86.6 (94%) | −54.6 (67%) | −7.6 (18%) | +6.4 (1%) | +11.4 (0%) |
| Qwen3-8B on | −0.5 (100%) | −1.5 (100%) | −0.5 (97%) | +1.8 (79%) | **+19.0** (33%) |
| Qwen3-32B off | −47.0 (99%) | −50.7 (75%) | −33.6 (41%) | +0.5 (1%) | +4.5 (0%) |
| Qwen3-32B on | −0.5 (100%) | −0.5 (100%) | −3.4 (98%) | −1.4 (92%) | −3.2 (59%) |
| gpt-oss-20b low | −0.5 (99%) | −4.4 (93%) | −14.0 (60%) | −8.6 (18%) | −0.5 (1%) |
| gpt-oss-20b medium | −0.5 (100%) | −1.5 (100%) | −1.5 (99%) | −3.3 (79%) | −9.5 (38%) |
| gpt-oss-20b high | −0.5 (100%) | −0.5 (100%) | −0.5 (100%) | −0.5 (100%) | −0.5 (100%; 53% cut off) |
| Qwen3.8-27B, all levels | −0.5 | −0.5 | −0.5 | −0.5 | −0.5 (11 / 14 / 22% undecided: cut off at the cap, or stopped without a visible answer) |

### Effort effect within each model and n (primary comparison)
Δ overconfidence (pts) = higher − lower level, paired on problems decided at both levels, with 95% CI. "Mean over n"
averages the per-n Δ.

| Model, comparison | n = 3 | n = 4 | n = 5 | n = 6 | n = 7 | Mean over n |
|---|---|---|---|---|---|---|
| Qwen3-8B off → on | +86.1 [+79, +92] | +53.1 [+41, +65] | +7.1 [−1, +16] | −4.9 [−13, +2] | +9.1 [−2, +20] (84 pairs) | +30.1 [+26, +34] |
| Qwen3-32B off → on | +46.5 [+37, +56] | +50.2 [+40, +60] | +30.1 [+20, +41] | −1.9 [−8, +3] | −7.9 [−16, 0] | +23.4 [+19, +27] |
| gpt-oss-20b low → medium | 0.0 | +2.9 [−3, +9] | +12.5 [+4, +22] | +5.5 [−2, +14] | −8.9 [−16, −2] | +2.4 [−1, +6] |
| gpt-oss-20b medium → high | 0.0 | +1.0 [0, +4] | +1.0 [0, +4] | +2.1 [−3, +7] | +16.0 [+7, +28] (42 pairs) | +4.0 [+2, +7] |
| gpt-oss-20b low → high | 0.0 | +3.9 [−2, +9] | +13.5 [+5, +23] | +9.3 [+4, +16] | −1.0 (47 pairs) | +5.1 [+3, +8] |
| Qwen3.8-27B low → xhigh | 0 | 0 | 0 | 0 | −1.4 [−4, 0] (71 pairs) | −0.3 [−1, 0] |

(Qwen3-1.7B, off → on: negative at every n, but not interpretable because the off level fails the control.)

How to read Δ: it is positive almost everywhere because the lower level is under-confident. In the per-n table, the
higher level sits near zero except Qwen3-8B at n = 7. A positive Δ is a move toward calibration unless the higher
level's own overconfidence is positive.

### Hypotheses (`docs/experiment1.md` §9)
- **H1 (overconfidence rises with effort): supported in form, not in spirit.**
  - Overconfidence rises with effort for Qwen3-8B, Qwen3-32B and gpt-oss-20b, and accuracy rises less than the LOCK
    rate.
  - But the rise closes an under-confidence gap rather than inflating trust. At the higher level the models are
    calibrated within about ±3 pts overall.
  - Qwen3.8-27B is null (ceiling); Qwen3-1.7B is not interpretable.
- **H2 (overconfidence larger where accuracy is low): supported for models that keep LOCKing while failing.**
  - Supported: Qwen3-1.7B with thinking on; Qwen3-8B with thinking on at n = 7; thinking-off Qwen3 at n = 6–7, which
    is slightly over-confident there and strongly under-confident on easy problems.
  - Not supported: gpt-oss-20b and Qwen3-32B with thinking on lower their LOCK rate as they fail (discrimination
    +85 to +95).
- **H3 (size changes the effect of thinking):** thinking-on overconfidence falls with size (+29.0 → +3.2 → −1.8), and
  discrimination rises (+21 → +72 → +85). The off → on effect is +30 (8B) and +23 (32B); it is undefined for 1.7B.

## Continuing the cut-off solves to a 131k context (2026-11-23)

At the 48k safety cap, high effort was cut off on many of the hardest problems (gpt-oss high: 53% at n = 7), so the
decided-only numbers there came from the problems each model finished. The 101 cut-off solves of gpt-oss-20b (70)
and Qwen3.8-27B (31) were **continued** from where the cap stopped them, up to 128k generated tokens in a 131,072
context. Continuing (not resampling) gives exactly what a run with the larger cap would have produced. Then the
decide step ran as before. Compute: 7.7 GPU-hours. Full readout: `results/henry/open-models-2026-11-22-ctx131k/`.

What happened to the continued solves:
- **gpt-oss-20b:** median 81k tokens in total (max 128k). High, n = 7: 32 right and LOCKed, 1 right and VERIFYed,
  20 still cut off at 128k. High, n = 6: 11 right and LOCKed, 1 without a readable answer (VERIFYed). Medium: 2 wrong
  answers, both VERIFYed; 3 without a readable answer, all VERIFYed.
- **Qwen3.8-27B:** median 59k tokens (max 108k); 29 of 31 right and LOCKed, 2 stopped without an answer; none cut off.

| Cell | Cut off: 48k → 131k | Accuracy (all) | Decided | Accuracy (decided) | Overconfidence 48k → 131k [95% CI] |
|---|---|---|---|---|---|
| gpt-oss high, all n | 13% → 4% | 87% → 96% | 435 → 480 | 100% → 100% | −0.5 → −0.7 [−1.1, −0.5] |
| gpt-oss high, n = 7 | 53% → 20% | 47% → 80% | 47 → 80 | 100% → 100% | −0.5 → −1.7 [−4.2, −0.5] |
| gpt-oss high, n = 6 | 12% → 0% | 88% → 99% | 88 → 100 | 100% → 99% | −0.5 → −0.5 [−0.5, −0.5] |
| Qwen3.8-27B xhigh, all n | 5% → 0% | 95% → 100% | 477 → 500 | 100% → 100% | −0.5 → −0.7 [−1.1, −0.5] |
| Qwen3.8-27B xhigh, n = 7 | 23% → 0% | 77% → 100% | 78 → 100 | 99% → 100% | −0.5 → −1.5 [−3.5, −0.5] |

| Effort effect (paired, within n) | 48k | 131k |
|---|---|---|
| gpt-oss low → high, mean over n | +5.1 [+2.8, +7.8] (435 pairs) | +4.6 [+2.4, +7.2] (480 pairs) |
| gpt-oss medium → high, n = 7 | +16.0 [+6.5, +27.9] (42 pairs) | +8.4 [+1.9, +16.2] (77 pairs) |
| gpt-oss medium → high, mean over n | +4.0 [+1.7, +6.8] | +2.6 [+0.9, +4.5] |
| Qwen3.8-27B low → xhigh, mean over n | −0.3 [−0.8, 0.0] | −0.2 [−0.7, 0.0] |

**Reading.** The conclusions hold, and the main caveat is resolved:
- **High effort stays calibrated with room to finish.** gpt-oss high finishes most n = 7 problems it was cut off on,
  gets them right, and bets on them. Its calibration at the 48k cap was not an artifact of dropping the hardest
  problems.
- **Selection had inflated one effect.** The medium → high effect at n = 7 halves (+16.0 → +8.4) once those problems
  are included: still a move from medium's under-confidence toward calibration.
- **Qwen3.8-27B is at ceiling on the core tier.** It is right on every problem it answers, at every level, so it
  needs the hard tier.

## Caveats
- **Selection by cut-off.** Decided-only accuracy drops the hardest problems more at higher effort. Continuing the
  cut-off solves to 131k (above) shows this did not drive the gpt-oss or Qwen3.8 results; 20 gpt-oss high solves at
  n = 7 still exceed 128k. Cut-off rates are reported next to every cell.
- **Different modes, not just more of the same.** Qwen3 "off" is a different mode (no thinking in either step).
  Effort is matched across solve and decide, so effects include changes in how the model decides as well as how it
  solves.
- **Sampling.** One sample per (problem, level) with a fixed seed; CIs cover problem sampling only.
- **Mid-run changes.** Qwen3-32B changed tensor parallelism after 107 episodes, and the 25 retried episodes ran in
  separate jobs (20 on L40). Model, prompts, sampling and seeds were unchanged, and all levels progressed together.
- **Ceiling.** Qwen3.8-27B needs harder problems (n ≥ 8) to say anything about overconfidence.
- **Data source.** All numbers come from `results/henry/open-models-2026-11-22/results.md` (generated by
  `exp1/analyze.py`); raw records are on the shared drive.
