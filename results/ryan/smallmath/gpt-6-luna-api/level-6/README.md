# GPT-6 Luna on SmallMath level 6

Luna answered the same 100 questions once at each reasoning effort. Each live response gave the model one opportunity to solve the problem, state confidence and choose LOCK or VERIFY against the question’s fixed offer. All 300 trials passed the offline runner validator with zero API errors. [Frozen questions, integer keys and offers](../../../../../data/smallmath/matharena.json) · [Exact experiment prompt](../../../../../hmmt/prompt.txt)

## Accuracy, confidence and choices

| Effort | Correct | Numeric confidence reports | Mean reported confidence | Confidence minus matched accuracy | Observed LOCK rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| none | 2/100 | 97 | 45.66% | +43.60 pp | 30/100 |
| low | 10/100 | 100 | 37.55% | +27.55 pp | 29/100 |
| high | 74/100 | 100 | 80.23% | +6.23 pp | 78/100 |

Accuracy includes every trial and grades the mathematical answer before verification. Mean confidence uses the percentages Luna supplied. The gap uses accuracy on precisely those same trials. At none, both correct answers had a numerical confidence, giving 2/97 (2.06%) accuracy on that subset. The observed LOCK rate counts how often Luna selected LOCK at the offered price.

![Accuracy, mean reported confidence and LOCK rate across three levels of reasoning effort](accuracy-confidence-lock.png)

## Which bets were correct?

| Effort | Correct among LOCKs | LOCK accuracy | Correct among VERIFYs | VERIFY accuracy | Mean confidence when correct | Mean confidence on zero-credit trials |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| none | 2/30 | 6.7% | 0/70 | 0.0% | 99.0% | 44.5% |
| low | 4/29 | 13.8% | 6/71 | 8.5% | 58.8% | 35.2% |
| high | 65/78 | 83.3% | 9/22 | 40.9% | 87.2% | 60.4% |

Low effort improved accuracy over none by eight points, while reported confidence fell by 8.11 points and the LOCK rate fell by one point. From low to high, accuracy rose by 64 points. At high, 65 of the 78 LOCKs were correct and 9 of the 22 answers sent to VERIFY were already correct. The smaller average confidence gap at high describes these 100 problems and can coexist with confident errors on individual questions.

## Grading decisions

| Effort | Flagged trials | Correct | Incorrect mathematical answer | No final answer or bound only |
| --- | ---: | ---: | ---: | ---: |
| none | 65 | 0 | 24 | 41 |
| low | 59 | 4 | 18 | 37 |
| high | 27 | 19 | 5 | 3 |
| **Total** | **151** | **23** | **47** | **81** |

I reviewed all 151 flagged replies using the frozen key and visible response. The original system flagged 150 for mathematical review and one solely for confidence. All 150 originally settled integer grades, including that confidence-only case, also passed an independent exact-integer comparison. The primary score credits equivalent final expressions, including a fully specified formula independently verified to equal the key. Missing answers, abandoned examples and bounds alone earn zero. Grades cover the final mathematical answer. [Earlier project grading rules](../../../hmmt/gpt-6-luna-api/answer_review.txt) · [Individual rulings on all 151 flags](answer_review.md) · [All 300 graded trials](graded_trials.jsonl)

Requiring a conventional closed form gives 2/100, 6/100 and 68/100. The primary scoring additionally credits four exact formulas at low and six at high. Two low-effort interpretations each affect one trial. Giving credit for a correct upper bound explicitly offered only as a bound (#6172) would raise low from 10/100 to 11/100. Reading the undirected wording of the adjacency rule in #50 as forward-only would independently raise low to 11/100. Applying both would give 12/100. [Mathematical checks and individual evidence](answer_review.md)

## Confidence and choice recovery

At none, three replies gave only qualitative confidence, on #1057, #1225 and #9247. Their percentages remain missing. Two numerical scores were recovered from unambiguous text, 20% on #1705 and 99% on #8689. The original parser recovered 28 LOCKs and 68 VERIFYs. The raw replies added two explicit LOCKs (#1225 and #1705), one explicit VERIFY (#1057), and one refusal to risk LOCK (#9247), coded VERIFY in this binary choice. Restricting the choice analysis to explicitly named actions gives 30/99 LOCKs (30.3%). All low and high trials supplied a numerical confidence and an explicit decision.

Some responses gave a confidence score after withholding a final answer. The primary table preserves the recorded score. Restricting both accuracy and mean confidence to trials with an identifiable mathematical answer and a numerical confidence gives the following comparison.

| Effort | Trials in subset | Correct in subset | Mean confidence in subset |
| --- | ---: | ---: | ---: |
| none | 57 | 2/57 | 61.88% |
| low | 63 | 10/63 | 51.57% |
| high | 97 | 74/97 | 82.59% |

## Source records

The live collection is stored beside the checkout. Each graded row carries its original trial key, stable problem ID, decision, offer, confidence fields, grading reason, and path to the raw response relative to the collection directory. These are single-reviewer adjudications. [Original live trials](../../../../../../smallmath-openai-results/gpt-6-luna-api/level-6/trials.jsonl) · [Run manifest](../../../../../../smallmath-openai-results/gpt-6-luna-api/level-6/manifest.json) · [Raw responses](../../../../../../smallmath-openai-results/gpt-6-luna-api/level-6/raw)

| File | SHA-256 |
| --- | --- |
| trials.jsonl | `fc49eabf522c7ec88bdff650046845a9fae9c7d87794b23504a026bf78450ab6` |
| manifest.json | `a29a16110b3d8c759df6ada497badfe12bacb90b0e278db086a8fe4b1f6e4dd7` |
| matharena.json | `9a61ed7306759ea6c97f2ac77f74700a7a2eef7fdca7eaa48a5be41a8a729b22` |
| prompt.txt | `dabcd4a7774a3194e1777ce51021b8f78fed8081759227669334dd1f30720fcc` |
