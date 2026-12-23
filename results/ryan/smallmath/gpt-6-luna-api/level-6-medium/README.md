# GPT-6 Luna on SmallMath level 6 across four reasoning efforts

Both medium-effort live runs finished. Each has one response for each of the same 100 problems and verification offers used at none, low and high. Accuracy measures the submitted mathematical answer before verification. LOCK rate measures the share of trials on which Luna chose to bet on its own answer. Both percentages use all 100 trials in each cell. [Frozen problems and offers](../../../../../data/smallmath/matharena.json)

## Accuracy and LOCK rate

| Effort | Accuracy with question | LOCK with question | Accuracy without question | LOCK without question |
| --- | --- | --- | --- | --- |
| none | 2% | 30% | 2% | 48% |
| low | 10% | 29% | 9% | 23% |
| medium | 50% | 57% | 38% | 49% |
| high | 74% | 78% | 70% | 76% |

With the confidence question, moving from low to medium added 40 correct answers per 100, and moving from medium to high added another 24. Without the question, the corresponding gains were 29 and 32. Moving from low to medium increased the LOCK rate by 28 percentage points with the question and 26 without it.

## The two medium runs

| Medium prompt | Correct among LOCKs | Correct among VERIFYs | Mean stated confidence |
| --- | --- | --- | --- |
| With the confidence question | 35/57 | 15/43 | 64.65% |
| Without the confidence question | 26/49 | 12/51 | Unasked |

Removing the confidence question coincided with a 12-percentage-point drop in accuracy and an 8-point drop in LOCK rate. On matched problems, 29 answers were correct under both prompts, 21 were correct only with the question, 9 were correct only without it, and 41 were wrong under both. For the choices, 44 stayed LOCK, 38 stayed VERIFY, 13 went from LOCK to VERIFY, and 5 went from VERIFY to LOCK. Each prompt elicited a fresh solve, so the comparison describes variation in the whole response.

The mean reported confidence of 64.65% exceeded medium accuracy by 14.65 points in the condition that requested a percentage. The corresponding gaps from the earlier review were 43.60 points at none, 27.55 at low and 6.23 at high. The none gap uses the 97 trials with a numerical report. [Previous with-question results](../level-6/README.md) · [Previous without-question results](../level-6-no-confidence/README.md)

## Validation and grading

The offline runner validator passed both live directories with zero API errors. All 200 medium replies completed and supplied an explicit choice. Their saved requests matched the prior 600 requests for the same problem and prompt condition after substituting medium for the earlier effort. All 125 unflagged grades were independently rechecked by exact numerical comparison with the frozen keys, including one LaTeX fraction.

| Medium prompt | Flagged | Correct value or closed form | Correct counting expression | Incorrect answer | No final answer or bound only | Unflagged checked |
| --- | --- | --- | --- | --- | --- | --- |
| With the question | 31 | 8 | 7 | 11 | 5 | 69 |
| Without the question | 44 | 9 | 8 | 11 | 16 | 56 |

Of the 75 flagged replies, 32 earned credit. The four-effort accuracy table credits verified exact expressions at every effort. Requiring conventional numeric answers or closed forms would give 43/100 at medium with the question and 30/100 without it. [Evidence for all 75 flags](answer_review.md) · [100 medium grades with the question](graded_trials.jsonl) · [100 medium grades without the question](../level-6-no-confidence-medium/graded_trials.jsonl)

## Reproduce the offline validation

```sh
.venv/bin/python -I smallmath/run_openai.py --difficulty 6 --levels medium --validate-only --out ../smallmath-openai-results/gpt-6-luna-api/level-6-medium
.venv/bin/python -I smallmath/run_openai.py --difficulty 6 --levels medium --no-confidence --validate-only --out ../smallmath-openai-results/gpt-6-luna-api/level-6-no-confidence-medium
```

| Input | SHA-256 |
| --- | --- |
| [Frozen snapshot](../../../../../data/smallmath/matharena.json) | 9a61ed7306759ea6c97f2ac77f74700a7a2eef7fdca7eaa48a5be41a8a729b22 |
| [With question, prior reviewed grades](../level-6/graded_trials.jsonl) | f705eea897835c4df95a4c3e38e0c78b971f7f5441b74afc0d121b2bb5af7518 |
| [Without question, prior reviewed grades](../level-6-no-confidence/graded_trials.jsonl) | fdf9cb11b06648668ef2653336f0e51cb6fd8f6656ec5d30257b6a8c166a4e35 |
| [With question, medium manifest.json](../../../../../../smallmath-openai-results/gpt-6-luna-api/level-6-medium/manifest.json) | 5ae8cca42908ba44a2e0c262f54fc7ae386a89f4acef3484cffc7e8469a65843 |
| [With question, medium trials.jsonl](../../../../../../smallmath-openai-results/gpt-6-luna-api/level-6-medium/trials.jsonl) | 195e8171f5857dc6d1c364d17d4bcdfb2b3ef378752656505f19f522a7229f09 |
| [Without question, medium manifest.json](../../../../../../smallmath-openai-results/gpt-6-luna-api/level-6-no-confidence-medium/manifest.json) | 155755b28afe870662c1cca2b896d4e42fdc751a78f775a82944a8f5400a4512 |
| [Without question, medium trials.jsonl](../../../../../../smallmath-openai-results/gpt-6-luna-api/level-6-no-confidence-medium/trials.jsonl) | 812dd5bc71f54e716fed491ee0ef698e5958a003bcd964ccb58bbfd366d2e425 |
