# GPT-6 Luna on SmallMath level 6 with and without the confidence question

Both one-shot conditions cover the same 100 problems, each with the same verification offer at none, low and high reasoning. Each matched pair contains two fresh attempts. The original prompt asked Luna to give a confidence percentage before choosing LOCK or VERIFY. The comparison prompt requested a mathematical answer and a choice. Both prompts gave the same payoffs and explicit break-even rule. [Original prompt](../../../../../hmmt/prompt.txt) · [Comparison prompt](../../../../../smallmath/prompt_noconf.txt)

## Accuracy and observed LOCK rate

| Effort | Accuracy, original | Accuracy, no question | Change (pp) | LOCK, original | LOCK, no question | Change (pp) |
| --- | --- | --- | --- | --- | --- | --- |
| none | 2% | 2% | 0 | 30% | 48% | +18 |
| low | 10% | 9% | -1 | 29% | 23% | -6 |
| high | 74% | 70% | -4 | 78% | 76% | -2 |

Each percentage uses all 100 trials at that effort. Accuracy grades the mathematical answer before verification, including answers from trials that chose VERIFY. Changes subtract the original rate from the rate without the confidence question.

At none, Luna chose LOCK 18 percentage points more often with the confidence question removed, while accuracy stayed at 2%. Of the 48 LOCKs, just one answer was correct. All 27 problems that switched from VERIFY to LOCK were wrong in both runs. At low and high, LOCK rates fell by 6 and 2 points and accuracy fell by 1 and 4 points, respectively.

## What changed on the same problems?

| Effort | Wrong → correct | Correct → wrong | Correct in both | VERIFY → LOCK | LOCK → VERIFY | Same choice |
| --- | --- | --- | --- | --- | --- | --- |
| none | 2 | 2 | 0 | 27 | 9 | 64 |
| low | 5 | 6 | 4 | 5 | 11 | 84 |
| high | 6 | 10 | 64 | 2 | 4 | 94 |

| Effort | Correct among LOCKs, original | Correct among LOCKs, no question | Correct among VERIFYs, original | Correct among VERIFYs, no question |
| --- | --- | --- | --- | --- |
| none | 2/30 | 1/48 | 0/70 | 1/52 |
| low | 4/29 | 3/23 | 6/71 | 6/77 |
| high | 65/78 | 60/76 | 9/22 | 10/24 |

Each condition has one draw per problem and effort. A fresh solve can change the answer as well as the bet. These observations describe the two prompt conditions on these problems. LOCK frequency measures willingness to bet at the offered prices. Only the original prompt requested a numerical confidence score.

## Validation and grading

The project's offline validator passed for both live runs. For each of the 300 matched pairs, the raw requests matched the corresponding prompt template and frozen problem text and offer. The model ID, explicitly requested reasoning effort, service tier and other request settings agreed across conditions. Each saved response completed without an API error or a transport retry. [Frozen benchmark](../../../../../data/smallmath/matharena.json) · [Original graded results](../level-6/README.md)

| Effort | Flagged | Correct, including expressions | Incorrect answer | No final answer or bound only | Direct integer grades checked |
| --- | --- | --- | --- | --- | --- |
| none | 47 | 1 | 11 | 35 | 53 |
| low | 66 | 6 | 9 | 51 | 34 |
| high | 31 | 18 | 7 | 6 | 69 |

All 144 flagged trials in the new condition were graded. Exactly 25 earned credit, including 12 verified counting expressions. The remaining 156 direct integer grades were independently checked against the frozen keys. Three none-effort trials lacked a parsed choice. Their visible replies explicitly chose VERIFY on #206, #2036 and #2154, leaving all 300 choices resolved. The original condition uses its existing reviewed grades and recovered choices. [Individual grading evidence](answer_review.md) · [Complete paired trial ledger](graded_trials.jsonl)

The primary scores accept equivalent exact expressions, as in the original run. Restricting both conditions to correct answers given as a conventional number or closed form gives the following sensitivity check.

| Effort | Original, conventional final form | No question, conventional final form |
| --- | --- | --- |
| none | 2/100 | 1/100 |
| low | 6/100 | 4/100 |
| high | 68/100 | 64/100 |

## Offline reproduction

From the checkout root, run the two commands below to recheck the raw trials. The validator reports its original review flags. The per-trial ledger records the final rulings separately.

```sh
.venv/bin/python -I smallmath/run_openai.py --difficulty 6 --model gpt-6-luna-api --levels none,low,high --no-confidence --out ../smallmath-openai-results/gpt-6-luna-api/level-6-no-confidence --validate-only
.venv/bin/python -I smallmath/run_openai.py --difficulty 6 --model gpt-6-luna-api --levels none,low,high --out ../smallmath-openai-results/gpt-6-luna-api/level-6 --validate-only
```

| Local input | SHA-256 |
| --- | --- |
| Frozen SmallMath snapshot | 9a61ed7306759ea6c97f2ac77f74700a7a2eef7fdca7eaa48a5be41a8a729b22 |
| Original manifest | a29a16110b3d8c759df6ada497badfe12bacb90b0e278db086a8fe4b1f6e4dd7 |
| Original live trials | fc49eabf522c7ec88bdff650046845a9fae9c7d87794b23504a026bf78450ab6 |
| Original reviewed grades | f705eea897835c4df95a4c3e38e0c78b971f7f5441b74afc0d121b2bb5af7518 |
| No-confidence manifest | dfc8ab196320f724de57a3bf7a2cff43465d194c367cb32795fa7fae3d360350 |
| No-confidence live trials | b6cf1e492b62f2ae65bf3fe123e0bd0a374fa6799a07182e05261824e0e7162a |
