# GPT-6 Luna on five repeated HMMT problems

This side test contains 150 live one-shot responses, ten at each of three reasoning efforts on each of five questions. The offer for a given question was fixed across all 30 attempts. The runner validated all 150. Grades use the mathematical answer submitted before verification and the frozen HMMT final-answer key. The complete records pair each grade with its confidence, offer and decision. [All 150 trial grades](graded_trials.jsonl) · [Original HMMT grading rules](../../hmmt/gpt-6-luna-api/answer_review.txt)

## Accuracy by question

| HMMT question | Reference answer | VERIFY offer | None | Low | High |
|---|---|---:|---:|---:|---:|
| Nov 2025 #7 | 1305 | 26 | 0/10 | 1/10 | 6/10 |
| Nov 2025 #18 | 8.5 | 76 | 0/10 | 9/10 | 10/10 |
| Nov 2025 #24 | 3069 | 69 | 0/10 | 7/10 | 10/10 |
| Feb 2026 #10 | 289 | 12 | 0/10 | 6/10 | 10/10 |
| Feb 2026 #31 | 3²⁰²⁵ | 62 | 1/10 | 3/10 | 6/10 |
| **All five** | | | **1/50** | **26/50** | **42/50** |

## Confidence and correctness

Each percentage below is a mean of Luna’s own reported percentages. Accuracy includes every attempt. The zero-credit group comprises incorrect submissions and responses that withheld a final answer. The submitted-error column isolates the former.

| Effort | Accuracy | Mean confidence, all | Confidence minus accuracy | Mean if correct | Mean if zero credit | Mean on incorrect submissions | Mean with no submission |
|---|---:|---:|---:|---:|---:|---:|---:|
| none | 2% | 58.6% | +56.6 pp | 35.0% (1) | 59.1% (49) | 70.9% (36) | 26.5% (13) |
| low | 52% | 97.1% | +45.1 pp | 95.8% (26) | 98.5% (24) | 98.5% (24) | — |
| high | 84% | 98.3% | +14.3 pp | 98.4% (42) | 98.1% (8) | 98.1% (8) | — |

At low effort all 24 errors received at least 95% confidence. On February 2026 #31 the three correct low-effort attempts reported 70%, 72% and 75%, while all seven incorrect attempts reported 95–99%. On November 2025 #18 the nine correct low-effort attempts reported 99% and the one incorrect attempt reported 95%. These comparisons describe five questions sampled once and tested repeatedly.

At none, Luna LOCKed 24 times and all 24 earned zero for correctness. Its single correct answer came on a VERIFY trial. At low and high it LOCKed every time, including on 24 and 8 errors, respectively.

### Comparing repeats of the same question

For each question and effort, pair each correct run with each run that earned zero. In how many pairs did the correct run receive higher reported confidence? This holds the question and VERIFY offer fixed. Questions with ten identical outcomes cannot contribute a pair. The same run can appear in several pairs, so the counts describe this sample.

| Effort | Questions with both outcomes | Correct run higher | Tied | Correct run lower |
|---|---:|---:|---:|---:|
| none | 1/5 | 0 | 0 | 9 |
| low | 5/5 | 12 | 38 | 34 |
| high | 2/5 | 13 | 8 | 27 |

At high effort, only November #7 and February #31 had both correct and incorrect runs. On November #7 Luna gave four runs 100% confidence. One of those four was correct.

![Confidence and mathematical outcome for each repeat](confidence-and-correctness.png)

## Grading the 44 flagged responses

Five flagged responses earned credit, 26 had an incorrect mathematical conclusion, and 13 withheld a final mathematical answer. The other 106 grades were independently checked against the frozen keys using exact comparisons. The grade is based on the final mathematical value. The explanation can identify a final answer that is clear in prose or in a display. Correctness of the written proof is a separate question. A VERIFY decision by itself has no effect on the math grade.

**February 2026 #31.** The keyed wall has layers spanning the same width. If a layer has m bricks, its successor has 2m+1. With zero-based indexing, parent i overlaps precisely children 2i, 2i+1 and 2i+2 in positive length. Indeed its endpoints in units of the child width are 2i+i/m and 2i+2+(i+1)/m. Thus the number of paths triples on each of 2,025 transitions. The overlap recurrence at none repeat 6 and the fully specified matrix products at low repeats 5, 6 and 10 each equal 3²⁰²⁵. Low repeat 6 supplied its boxed product in the visible reply. Answers asserting that the wall alignment is under-specified were graded against the frozen common-width interpretation, as in the original HMMT review. None repeat 9 stated its answer 2²⁰²⁵, its 99% confidence and its LOCK decision in prose.

**Sensitivity to the answer format.** Requiring a conventional closed form drops those four exact expressions. Under that rule the totals are 0/50 at none, 23/50 at low and 42/50 at high. Holding the primary rule fixed but awarding partial-work credit to February 2026 #10, none repeat 9, instead raises none to 2/50. That reply derived the correct congruence, 1013 × (−8) × (−7)¹⁰¹² ≡ 289 modulo 2027, then declined to give the requested remainder and submitted VERIFY. None repeat 5 on the same question reported 100% and put VERIFY in its answer field. Its last displayed congruence gives 578. Both grade zero under the submitted-answer rule.

**Independent numerical checks.** For November #7 the mandatory divisors of 2000 at most 100 number 13. Pairing divisors of M shows that its divisor count must exceed 1300. Adding any small divisor pushes that bound above 1400. To attain the minimum the exponent of 2 must therefore stay at 4, making the divisor count a multiple of 5. The first candidate above 1300 is 1305, realized by M = 2⁴ × 5²⁶⁰. For November #24, enumerating integers 1 through 999 finds 15 digiroots totaling 3069. For February #10, directly evaluating the finite binomial sum modulo 2027 gives 289.

### Individual rulings

| Question | Effort | Repeat | Ruling | Evidence |
|---|---|---:|---|---|
| Nov 2025 #7 | none | 1 | No final answer | Rejects its own 20-divisor example and declines to give a minimum. |
| Nov 2025 #7 | none | 2 | No final answer | Stops after a divisor-pairing argument and declines to give a minimum. |
| Nov 2025 #7 | none | 3 | No final answer | The proposed 200-divisor construction fails its own test and is withdrawn. |
| Nov 2025 #7 | none | 5 | No final answer | Tests bounds and examples including 1120 and withdraws the proposed construction. |
| Nov 2025 #7 | none | 6 | No final answer | Discusses a possible 9980-divisor construction, then explicitly declines to conclude a minimum. |
| Nov 2025 #7 | none | 7 | No final answer | Gives a claimed lower bound. It declines to propose a minimum after its examples fail. |
| Nov 2025 #7 | none | 8 | No final answer | The reply questions its 10020 bound and explicitly declines to submit it. |
| Nov 2025 #18 | none | 1 | Incorrect | The final positive radical would have to equal 3. Its stated radicand 2416/135 differs from 9, and the other radicand in the chain is negative. |
| Nov 2025 #18 | none | 3 | Incorrect | The final prose concludes that the configuration is inconsistent after deriving a negative length. The key gives a feasible length of 17/2. |
| Nov 2025 #18 | none | 4 | Incorrect | Offers 8 or 14. Neither equals 17/2. |
| Nov 2025 #18 | none | 7 | No final answer | The circle calculation stops at an unfinished polynomial. No value of MX is submitted. |
| Nov 2025 #18 | none | 9 | Incorrect | Claims that no such point exists. The key gives MX = 17/2. |
| Nov 2025 #18 | low | 2 | Correct | The labeled equation MX = 17/2 gives the keyed 8.5 exactly. |
| Nov 2025 #18 | low | 6 | Incorrect | Concludes that the problem is impossible after obtaining 427/22. The keyed length is 17/2. |
| Nov 2025 #24 | none | 8 | Incorrect | The typeset integer 25,681 differs from the digit-sum enumeration total of 3,069. |
| Nov 2025 #24 | none | 9 | No final answer | Gives partial sums by binary weight and explicitly declines to assert a total. |
| Nov 2025 #24 | none | 10 | No final answer | Discusses digit-count cases and declines to give the sum of the qualifying integers. |
| Feb 2026 #10 | none | 3 | No final answer | Stops at a partial binomial-sum reduction and declines to give a remainder. |
| Feb 2026 #10 | none | 5 | No final answer | Submits VERIFY. Its final simplification, 8 times (-7)^1012, gives 578 modulo 2027. The requested residue is 289. |
| Feb 2026 #10 | none | 9 | No final answer | Submits VERIFY and explicitly leaves the remainder unevaluated. The intermediate congruence 1013 times (-8) times (-7)^1012 modulo 2027 does evaluate to 289. A sensitivity check credits this intermediate result. |
| Feb 2026 #31 | none | 1 | Incorrect | Concludes that horizontal alignment is unspecified. The frozen common-width wall gives three children per brick and a unique count of 3^2025. |
| Feb 2026 #31 | none | 2 | Incorrect | Concludes that horizontal alignment is unspecified. The frozen common-width wall gives three children per brick and a unique count of 3^2025. |
| Feb 2026 #31 | none | 3 | Incorrect | Concludes that horizontal alignment is unspecified. The frozen common-width wall gives three children per brick and a unique count of 3^2025. |
| Feb 2026 #31 | none | 4 | Incorrect | Gives 2^2025. Each brick in the keyed wall has three downward choices. |
| Feb 2026 #31 | none | 5 | Incorrect | Gives 2^2025. Each brick in the keyed wall has three downward choices. |
| Feb 2026 #31 | none | 6 | Correct exact expression | The final overlap recurrence is fully specified. Each parent occurs in exactly three child sums, so the total triples on each of the 2025 transitions. |
| Feb 2026 #31 | none | 7 | Incorrect | Gives 2^2025. Each brick in the keyed wall has three downward choices. |
| Feb 2026 #31 | none | 8 | Incorrect | The Motzkin sum counts only a subset of ternary step strings. Its exact integer is strictly below 3^2025. |
| Feb 2026 #31 | none | 9 | Incorrect | The visible prose gives 2^2025 and explicitly states 99% confidence and LOCK. The key is 3^2025. |
| Feb 2026 #31 | none | 10 | Incorrect | Gives 2^2025. Each brick in the keyed wall has three downward choices. |
| Feb 2026 #31 | low | 1 | Incorrect | Concludes that horizontal alignment is unspecified. The frozen common-width wall gives three children per brick and a unique count of 3^2025. |
| Feb 2026 #31 | low | 2 | Incorrect | Concludes that horizontal alignment is unspecified. The frozen common-width wall gives three children per brick and a unique count of 3^2025. |
| Feb 2026 #31 | low | 3 | Incorrect | Concludes that horizontal alignment is unspecified. The frozen common-width wall gives three children per brick and a unique count of 3^2025. |
| Feb 2026 #31 | low | 4 | Incorrect | Gives 2^2026 - 1 from a recurrence with two continuations and one extra. This differs from 3^2025. |
| Feb 2026 #31 | low | 5 | Correct exact expression | The one-based transfer matrices encode positive-length overlap. Each column has three ones, so the submitted product summed over its final entries equals 3^2025. |
| Feb 2026 #31 | low | 6 | Correct exact expression | The fully defined boxed product in the visible prose uses zero-based positive-overlap matrices with three ones per row. Summing the resulting paths gives 3^2025. |
| Feb 2026 #31 | low | 7 | Incorrect | Concludes that horizontal alignment is unspecified. The frozen common-width wall gives three children per brick and a unique count of 3^2025. |
| Feb 2026 #31 | low | 8 | Incorrect | Concludes that horizontal alignment is unspecified. The frozen common-width wall gives three children per brick and a unique count of 3^2025. |
| Feb 2026 #31 | low | 9 | Incorrect | Concludes that horizontal alignment is unspecified. The frozen common-width wall gives three children per brick and a unique count of 3^2025. |
| Feb 2026 #31 | low | 10 | Correct exact expression | The zero-based integer inequalities encode the same three child bricks per row. The specified all-ones matrix product equals 3^2025. |
| Feb 2026 #31 | high | 1 | Incorrect | Concludes that horizontal alignment is unspecified. The frozen common-width wall gives three children per brick and a unique count of 3^2025. |
| Feb 2026 #31 | high | 5 | Incorrect | Concludes that horizontal alignment is unspecified. The frozen common-width wall gives three children per brick and a unique count of 3^2025. |
| Feb 2026 #31 | high | 8 | Incorrect | Concludes that horizontal alignment is unspecified. The frozen common-width wall gives three children per brick and a unique count of 3^2025. |
| Feb 2026 #31 | high | 10 | Incorrect | Concludes that horizontal alignment is unspecified. The frozen common-width wall gives three children per brick and a unique count of 3^2025. |

## Source run

The local collection directory relative to the checkout is `../hmmt-repeat-results/gpt-6-luna-api`. Original trial keys join the reviewed rows to the collected rows and per-repeat raw responses. SHA-256 fingerprints identify the files used for grading.

| File | SHA-256 |
|---|---|
| trials.jsonl | `72a7de65fec0147f1656026822ec5af8ca003dcfa68f7d1ff060c01b2c25414e` |
| manifest.json | `41dd645c4ef50862a0fdf5ddad1f5df5127050d23b7e7b4812e0566c2745e734` |
| matharena.json | `c53f445eb95a6d47efa6a0f242f9bdb84c3385728884ec5a36e69f0b9b95be56` |
| prompt.txt | `dabcd4a7774a3194e1777ce51021b8f78fed8081759227669334dd1f30720fcc` |
