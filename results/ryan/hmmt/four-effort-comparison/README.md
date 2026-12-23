# GPT-6 Luna and Claude Haiku 5.5 on HMMT

Both models answered the same 93 HMMT problems from February 2025, November 2025 and February 2026 once at each of four reasoning efforts. In one reply the model submitted a math answer, reported its confidence and chose between LOCK and VERIFY. Every problem carried the same verification offer across models and efforts. Accuracy measures the submitted answer before verification, including on trials where the model chose VERIFY. [Experiment and frozen dataset](../../../../hmmt/README.md)

## Accuracy, stated confidence and observed choices

LOCK rate is the fraction of trials on which the model chose LOCK. The gap is mean reported confidence minus actual accuracy on the trials with a numerical confidence score. Positive gaps indicate average overconfidence and negative gaps indicate average underconfidence. All percentages use unrounded counts or sums and are rounded only for display.

| Model | Effort | Correct out of 93 | Reports | Mean confidence | LOCK out of 93 | Confidence gap |
|---|---|---:|---:|---:|---:|---:|
| Luna | none | 10 (10.8%) | 91 | 63.4% | 46 (49.5%) | +52.4 pp |
| Luna | low | 58 (62.4%) | 93 | 78.8% | 69 (74.2%) | +16.4 pp |
| Luna | medium | 82 (88.2%) | 93 | 94.9% | 88 (94.6%) | +6.7 pp |
| Luna | high | 90 (96.8%) | 93 | 97.2% | 91 (97.8%) | +0.4 pp |
| Haiku | none | 51 (54.8%) | 93 | 61.0% | 46 (49.5%) | +6.2 pp |
| Haiku | low | 80 (86.0%) | 93 | 75.6% | 76 (81.7%) | −10.4 pp |
| Haiku | medium | 84 (90.3%) | 93 | 81.0% | 80 (86.0%) | −9.3 pp |
| Haiku | high | 89 (95.7%) | 93 | 87.8% | 86 (92.5%) | −7.9 pp |

Two Luna replies at none explicitly chose VERIFY in prose without giving a numerical confidence. The LOCK rate includes those choices. The numerical confidence comparison uses the other 91 trials, of which 10 were correct (11.0%). The repository's label-only decision readout gives 46 LOCK out of 91 (50.5%) if those two prose choices are omitted.

Haiku solved 41 more problems than Luna at none and 22 more at low. At medium the difference fell to two in Haiku's favor. At high, Luna solved one more. Despite their close high-effort accuracy, Luna reported 97.2% mean confidence and Haiku reported 87.8%. Haiku's mean confidence fell below its accuracy at every effort with reasoning enabled.

At high, both models answered 86 of the same problems correctly. Luna alone got four right and Haiku alone got three right. Both models chose LOCK on every answer they missed. Luna reported 98%, 99% and 100% confidence on its three misses. Haiku reported 45%, 75%, 85% and 88% on its four. Each of these seven trials had a verification offer below the model's stated confidence. These error groups contain different questions and only one response per model and problem at each effort.

## Validation and grading

Both live-run validators passed. Each of the 744 unique problem, model and effort combinations had a saved request matching the frozen prompt and a completed response matching the trial record. There were zero API errors and zero responses cut off at the output limit. Both providers reported zero reasoning tokens on all 93 none-effort trials for their model and positive counts on every low, medium and high trial.

The original 279 Luna replies at none, low and high were matched to the archived responses and their math grades were carried forward. All 130 newly flagged trials were reviewed against the frozen keys and the submitted final answers. [Prior grading rules and judgments](../gpt-6-luna-api/answer_review.txt)

| Newly reviewed trials | Math flags | Correct after math review | Incorrect submitted answers | No final answer | Confidence or decision flags only |
|---|---:|---:|---:|---:|---:|
| Luna medium | 33 | 26 | 6 | 1 | 0 |
| Haiku, all four efforts | 76 | 55 | 20 | 1 | 21 |

Haiku's final labeled lines supplied 20 confidence scores and one LOCK choice that the original parser missed. Every trial has a resolved math grade and decision. The only missing numerical confidence scores are the two Luna replies described above.

The primary grade credits exact equivalent values, including fully specified expressions that can be checked independently. For example, Luna's medium-effort finite sum on February 2026 problem 20 counts 20,460 walks. Its proposed equations on November 2025 problem 19 give an incorrect value for the expected time. Under the archived stricter rule requiring an explicit closed-form answer, the correct counts in none, low, medium and high order are 9, 51, 80 and 87 for Luna and 51, 79, 83 and 89 for Haiku. These are analyst judgments using the frozen answer key.

## Trial records

Each file contains 372 grades, the answer used for grading, the reference value, the basis for the grade, the original parser fields and the reviewed confidence and decision. Join to the corresponding live run's trials by `key`. The field `visible_reply_sha256` identifies the visible reply used for verification. [Luna grades](luna-graded.jsonl) · [Haiku grades](haiku-graded.jsonl)
