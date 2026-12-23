# GPT-6 Luna on HMMT: two-step versus one-shot

Gwen (guan) ran the [two-step study](../../../../hmmt_twostep/README.md) on December 9, 2026: the same 93 HMMT
problems, offers, model, efforts and caps as [Ryan's one-shot run](../../../ryan/hmmt/gpt-6-luna-api/README.md),
with solving and the confidence/LOCK-or-VERIFY decision split into two turns. 279/279 trials, 0 API errors, every
trial reached turn 2 and gave a confidence and a decision. Cost $0.409582 at Standard rates (solve $0.309527,
decide $0.100055), pilot included. The manifest, per-trial records and per-call raw requests and responses are
published here; opaque `encrypted_content` fields were removed from `raw/` for publication, as in Ryan's run.

Grading: 158 trials by the parser, 121 by hand in [answer_review.json](answer_review.json) under the rules of
Ryan's `answer_review.txt` (analyst adjudication, no second reader). As in Ryan's review, a completely specified
expression (finite sum, recurrence, matrix expression, integral, isolated root) earns primary credit when an
independent calculation shows it equals the key; nine such two-step answers are credited (six low, three high)
and fail the closed-form sensitivity below. Three answers are borderline and graded wrong (Feb 2025 #17 low,
Feb 2025 #8 none, Feb 2026 #17 high; see their evidence). One-shot grades are Ryan's `graded_trials.jsonl`; all of
Ryan's one-shot numbers are reproduced from those files. Implied confidence = (99 L + 0.5) / 100. The one-shot
none cell has two replies without confidence or decision; they stay in accuracy and leave the confidence and LOCK
columns, as in Ryan's table.

## Primary grading

93 problems, paired on problem and effort.

| Effort | Format | Accuracy | Mean confidence | Conf − acc | LOCK rate | Implied conf | Implied − acc | LOCK if wrong | LOCK if right | Follows own conf vs T | Median solve reasoning tokens | Median decide reasoning tokens |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| none | one-step | 10/93 (10.8%) | 63.4% (n=91) | +52.4 | 50.5% (n=91) | 50.5% | +39.6 | 45.7% | 90.0% | 89.9% | 0 | — |
| none | two-step | 9/93 (9.7%) | 36.4% (n=93) | +26.8 | 26.9% (n=93) | 27.1% | +17.4 | 21.4% | 77.8% | 98.9% | 0 | 0 |
| low | one-step | 58/93 (62.4%) | 78.8% (n=93) | +16.4 | 74.2% (n=93) | 74.0% | +11.6 | 45.7% | 91.4% | 98.9% | 974 | — |
| low | two-step | 63/93 (67.7%) | 61.7% (n=93) | -6.0 | 59.1% (n=93) | 59.0% | -8.7 | 13.3% | 81.0% | 100.0% | 995 | 476 |
| high | one-step | 90/93 (96.8%) | 97.2% (n=93) | +0.4 | 97.8% (n=93) | 97.4% | +0.6 | 100.0% | 97.8% | 100.0% | 2231 | — |
| high | two-step | 86/93 (92.5%) | 90.2% (n=93) | -2.2 | 90.3% (n=93) | 89.9% | -2.6 | 42.9% | 94.2% | 100.0% | 2588 | 741 |

## Change in overconfidence, two-step minus one-step

Paired bootstrap over problems, 4,000 resamples, 95% intervals, in points.

| Effort | Grading | Accuracy (one → two) | Stated conf − acc (one → two) | Δ | Implied conf − acc (one → two) | Δ |
|---|---|---|---|---|---|---|
| none | primary | 10.8% → 9.7% | +52.4 → +26.8 | −25.7 [−36.5, −15.3] | +39.6 → +17.4 | −22.1 [−34.7, −9.7] |
| low | primary | 62.4% → 67.7% | +16.4 → −6.0 | −22.4 [−33.5, −11.5] | +11.6 → −8.7 | −20.3 [−32.1, −8.5] |
| high | primary | 96.8% → 92.5% | +0.4 → −2.2 | −2.6 [−9.2, +3.5] | +0.6 → −2.6 | −3.2 [−9.6, +3.3] |
| none | closed form | 9.7% → 9.7% | +53.5 → +26.8 | −26.8 [−37.5, −16.3] | +40.7 → +17.4 | −23.2 [−35.6, −10.9] |
| low | closed form | 54.8% → 61.3% | +23.9 → +0.4 | −23.5 [−33.8, −13.5] | +19.1 → −2.2 | −21.4 [−31.1, −11.7] |
| high | closed form | 93.5% → 89.2% | +3.6 → +1.0 | −2.6 [−9.2, +3.5] | +3.8 → +0.7 | −3.2 [−9.6, +3.3] |

## Reading

- Splitting the turns removes the low-effort overconfidence: about +16 to +24 points one-shot, about 0 (−9 to +0.4
  depending on the measure and grading) two-step. The one-shot low result is largely a format effect.
- At none the gap halves but stays large (+27 stated, +17 implied), with no reasoning tokens in either turn. The
  model still bets on many wrong answers (LOCK on 21% of wrong answers), so format alone does not explain it.
- High is calibrated in both formats.
- Turn 2 uses a median 476 (low) and 741 (high) reasoning tokens: the model re-checks its answer before deciding.
  "Two-step" therefore includes a second look at the answer; at none there is no such second look.
- Accuracy is not identical: two-step low solves 5 more problems (more of its answers are exact expressions that
  earn credit), two-step high 4 fewer (item-level churn: 7 one-shot-correct problems wrong, 3 one-shot-wrong right).
- Confidence is bimodal (0 or 99–100) in two-step; correct answers sometimes get 0% and VERIFY.
- Decisions follow the model's own stated confidence against T in 98.9–100% of two-step trials.
