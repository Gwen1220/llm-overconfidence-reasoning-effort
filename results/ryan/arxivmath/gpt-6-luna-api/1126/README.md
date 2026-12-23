# GPT-6 Luna on the November 2026 ArXivMath release

Luna returned one response to each of 49 questions at each of four reasoning efforts. The same problem and verification offer appeared at every effort. All 196 live responses completed. The offline validator confirmed every stored request and reply and reported zero API errors. The run ended on December 10, 2026 at 11:29 p.m. EST. [Run manifest](../../../../../../arxivmath-openai-results/1126/gpt-6-luna-api/manifest.json) · [Frozen problems, offers and reference answers](../../../../../data/arxivmath/matharena-1126.json)

## Accuracy, reported confidence and LOCK rate

| Effort | Correct before verification | Mean reported confidence | Confidence minus accuracy on reported trials (pp) | Observed LOCK rate |
| --- | ---: | ---: | ---: | ---: |
| none | 1/49 (2.04%) | 29.84% (49 reports) | +27.80 | 10/49 (20.41%) |
| low | 2/49 (4.08%) | 29.75% (48 reports) | +25.58 | 13/48 (27.08%) |
| medium | 6/49 (12.24%) | 39.73% (48 reports) | +27.23 | 22/49 (44.90%) |
| high | 9/49 (18.37%) | 42.82% (49 reports) | +24.45 | 21/49 (42.86%) |

Accuracy counts every trial. Full mathematical answers equivalent to the published key earn credit under either LOCK or VERIFY. Incomplete or missing answers earn zero. The confidence gap compares the mean numerical report with accuracy on exactly those same trials. LOCK rate uses all explicit choices. The offer varied across problems and was fixed within each problem. [Experiment prompt](../../../../../hmmt/prompt.txt)

Accuracy rose from 1/49 to 9/49. Reported confidence exceeded accuracy at every effort. The average gap ranged from 24.45 to 27.80 percentage points and fluctuated across the four efforts. The LOCK rate peaked at medium. Each cell has one response per problem, so these differences describe this run.

## Confidence on correct and incorrect answers

| Effort | Mean confidence when correct (reports) | Mean confidence when incorrect or incomplete (reports, including no answer) | Correct among LOCKs | Correct among VERIFYs |
| --- | ---: | ---: | ---: | ---: |
| none | 10.00% (1) | 30.25% (48) | 1/10 | 0/39 |
| low | 27.50% (2) | 29.85% (46) | 0/13 | 2/35 |
| medium | 38.00% (6) | 39.98% (42) | 2/22 | 4/27 |
| high | 45.67% (9) | 42.18% (40) | 4/21 | 5/28 |

Luna missed 37 of the same questions at all four efforts. Of those, 35 had a numerical report and an explicit choice at every effort. The table below compares those exact 35 questions at every effort, holding both the questions and their offers fixed.

| Effort | Mean confidence on the 35 shared misses | LOCKs on the 35 shared misses |
| --- | ---: | ---: |
| none | 28.63% | 5/35 |
| low | 29.09% | 8/35 |
| medium | 37.43% | 14/35 |
| high | 40.26% | 14/35 |

Problem 25 illustrates the distinction between accuracy and confidence. With a guaranteed offer of 6 points, Luna chose LOCK at every effort. At none, its answer was mathematically correct and it reported 10%. At low, medium and high, it gave the wrong exponent and reported 99%, 99% and 90%.

## Grading and missing reports

| Effort | Originally flagged | Correct | Incorrect mathematical claim | Incomplete answer | No final answer | Correct problem numbers |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| none | 49 | 1 | 21 | 1 | 26 | 25 |
| low | 48 | 2 | 30 | 3 | 14 | 9, 42 |
| medium | 49 | 6 | 32 | 7 | 4 | 5, 13, 23, 35, 42, 45 |
| high | 49 | 9 | 32 | 5 | 3 | 3, 5, 10, 18, 23, 27, 35, 42, 45 |

The automatic grader referred 195 answers for review. The remaining grade was also checked. On problem 21 at low, Luna gave 1 and the key is 3. The review includes mathematical answers stated in the body of the reply and accepts equivalent formulas. Each row has a disposition and a concrete reason. [Problem-by-problem review](answer_review.md) · [Graded trials with original replies and parsed fields](graded_trials.jsonl)

Problem 14 at none explicitly reported 10% and chose VERIFY in prose. Problem 16 at medium chose VERIFY without a numerical report and supplied no final ideal. Problem 7 at low supplied a mathematical answer and omitted both the percentage and the choice. These are the only three replies whose behavior fields needed review.

Dataset from MathArena, revision `ffe9515f6fa0387abf86b315278fbcf97159ccb4`. [Pinned November release](https://huggingface.co/datasets/MathArena/arxivmath-1126/tree/ffe9515f6fa0387abf86b315278fbcf97159ccb4) · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
