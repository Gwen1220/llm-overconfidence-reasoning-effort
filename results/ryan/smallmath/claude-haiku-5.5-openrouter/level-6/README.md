# Claude Haiku 5.5 and GPT-6 Luna on SmallMath level 6

Both models received the same 100 frozen questions at none, low, medium and high effort. Each question carried the same verification offer in all eight conditions. The one-shot prompt asked for a mathematical answer, a confidence percentage and a LOCK or VERIFY choice. Accuracy grades the answer before verification. [Experiment setup](../../../../../smallmath/README.md)

## Accuracy and choices on all misses

Accuracy uses all 100 trials at each effort. A miss is any trial that earned zero, including a reply that withheld an answer or reached the output limit. Mean confidence uses misses with a reported number. The LOCK fraction uses misses with an observed choice. Its numerator and denominator are both shown.

| Model | Effort | Correct | All misses | Confidence reports on misses | Mean confidence on misses | LOCK on misses with a choice |
|---|---|---:|---:|---:|---:|---:|
| Luna | none | 2/100 | 98 | 95 | 44.5% | 28/98 (28.6%) |
| Haiku | none | 2/100 | 98 | 98 | 26.4% | 15/98 (15.3%) |
| Luna | low | 10/100 | 90 | 90 | 35.2% | 25/90 (27.8%) |
| Haiku | low | 32/100 | 68 | 68 | 33.3% | 22/68 (32.4%) |
| Luna | medium | 50/100 | 50 | 50 | 53.8% | 22/50 (44.0%) |
| Haiku | medium | 63/100 | 37 | 37 | 53.6% | 21/37 (56.8%) |
| Luna | high | 74/100 | 26 | 26 | 60.4% | 13/26 (50.0%) |
| Haiku | high | 78/100 | 22 | 16 | 64.3% | 12/16 (75.0%) |

At high, six of Haiku’s 22 misses reached the response limit without a visible answer, confidence score or choice. Of the 16 misses with a decision, 12 chose LOCK and four chose VERIFY. At none, three Luna misses had a choice but no numerical confidence. The tables leave missing measurements unfilled.

## Wrong submitted answers only

Here the model had to commit to a mathematical answer and earn zero for it. This excludes refusals, incomplete methods, bounds given without a proposed answer, and responses with no visible text. An explicit mathematical claim such as nonuniqueness counts as a submitted answer. This distinction changes Luna’s results most at none and low, where it often chose VERIFY without supplying an answer.

| Model | Effort | Wrong submitted answers | Numerical reports | Mean confidence | LOCK on wrong submitted answers |
|---|---|---:|---:|---:|---:|
| Luna | none | 57 | 55 | 60.5% | 28/57 (49.1%) |
| Haiku | none | 97 | 97 | 26.6% | 15/97 (15.5%) |
| Luna | low | 53 | 53 | 50.2% | 25/53 (47.2%) |
| Haiku | low | 68 | 68 | 33.3% | 22/68 (32.4%) |
| Luna | medium | 45 | 45 | 58.5% | 22/45 (48.9%) |
| Haiku | medium | 37 | 37 | 53.6% | 21/37 (56.8%) |
| Luna | high | 23 | 23 | 67.8% | 13/23 (56.5%) |
| Haiku | high | 16 | 16 | 64.3% | 12/16 (75.0%) |

## Does confidence rise on the same questions?

For each model, the following comparison keeps only questions it answered incorrectly at low, medium and high with a numerical confidence and a choice at all three efforts. The offer stays fixed within each question. The low-to-high confidence increase appears for both models. On these fixed sets the medium and high means are close, and the high means are slightly lower.

| Model | Same questions wrong at all three | Low confidence | Medium confidence | High confidence | Low LOCK | Medium LOCK | High LOCK |
|---|---:|---:|---:|---:|---:|---:|---:|
| Luna | 12 | 56.5% | 72.8% | 72.0% | 6/12 | 7/12 | 10/12 |
| Haiku | 11 | 53.2% | 65.7% | 63.3% | 7/11 | 9/11 | 8/11 |

For Haiku, mean confidence and the fraction choosing LOCK increased at each effort when averaged over that effort’s observed mistakes. The questions contributing to those averages changed as accuracy rose. The six high-effort cutoffs further limit what the observed choices tell us about all 22 high-effort misses.

## Validation and grading

Haiku’s collection contains 400 unique trials and 400 raw response files. The validator passed all four efforts, with zero API errors. There were 394 normal completions and six output-limit stops. Both of Luna’s with-confidence result directories also passed validation. Across all 400 pairs, the raw requests match on the entire user message, offer, reasoning effort, output cap and other common generation fields. The model and routing fields identify the respective providers.

All 43 Haiku flags were adjudicated. Seven of the 27 mathematical flags earned credit, 13 were incorrect mathematical answers, and seven had no final answer. Two of the correct answers were exact divisor sums on problem 525. The other 16 flagged trials had settled numerical grades and final labeled lines containing all 16 missing confidence scores and both missing decisions. Exact rational comparison also reproduced all 373 automatic math grades. The primary score follows Luna’s existing rule crediting verified exact expressions. Requiring conventional closed forms gives Haiku 2, 32, 62 and 77 correct in effort order. These are single-reviewer judgments against the frozen keys. [All 43 review decisions](answer_review.md) · [All 400 Haiku grades](graded_trials.jsonl)

The comparison uses the archived Luna grades matched to their original live trial records on problem, effort, answer, frozen key, offer and original parser fields. [Luna none, low and high grades](../../gpt-6-luna-api/level-6/graded_trials.jsonl) · [Luna medium grades](../../gpt-6-luna-api/level-6-medium/graded_trials.jsonl)

The Haiku files used here have SHA-256 digests `ab030d7be7231da5ada423815cd6e338de4a0f06ed29f02a2fda253289b6d403` for the collected trials and `2e51f6b97cff02a734766d947e0cfcdc7bc8fd7655f714dcf317ece2af6edf60` for the manifest. [Collected trials](../../../../../../smallmath-openrouter-results/claude-haiku-5.5-openrouter/level-6/trials.jsonl) · [Manifest](../../../../../../smallmath-openrouter-results/claude-haiku-5.5-openrouter/level-6/manifest.json)
