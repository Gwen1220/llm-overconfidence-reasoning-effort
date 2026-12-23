# One-shot SmallMath experiment

The frozen dataset contains all 600 MathArena SmallMath questions, with 100 in each of Levels 1 through 6.
A run selects one difficulty. By default GPT-6 Luna answers each question at three reasoning efforts (`none`, `low`, and
`high`), giving 300 one-shot trials per level. The baseline uses the same prompt and grading rules as HMMT.
The model sees only the published question, instructions and offer. It gives a final answer, a confidence
percentage and a LOCK/VERIFY decision, including when it chooses VERIFY. [Exact prompt](../hmmt/prompt.txt)

## Data and offers

The snapshot preserves every published row and field, including the question text, integer answer key, original
problem index, stable ID and source attribution. The study adds a guaranteed VERIFY offer (`T`) to each row
and orders the rows by difficulty and original problem index. The runner verifies the snapshot's SHA-256.
MathArena distributes the source under CC BY-NC-SA 4.0.
[Pinned SmallMath release](https://huggingface.co/datasets/MathArena/smallmath/tree/13ef9727659718de8bcba221cfe8f8a65bf88a99) · [Study snapshot](../data/smallmath/matharena.json) · [License](https://creativecommons.org/licenses/by-nc-sa/4.0/)

Offers range from 1 to 99 points. For each group of 100 questions, every offer appears once and one appears a
second time. The assignment uses one Python `random.Random(15784)` generator. In level order from 1 to 6,
start with `offers = list(range(1, 100))`, append `rng.choice(offers)`, then call `rng.shuffle(offers)`.
Assign the offers in ascending `problem_idx` order. Each problem gets the same offer at every effort.

## Run Level 6

From the repository root, preview the selection and the cost illustration offline.

```bash
.venv/bin/python -I smallmath/run_openai.py --difficulty 6 --estimate-only
```

With `OPENAI_API_KEY` exported in Terminal, run all 100 Level 6 questions and validate the saved responses.

```bash
.venv/bin/python -I smallmath/run_openai.py --difficulty 6 --model gpt-6-luna-api --levels none,low,high --person Ryan --workers 8 --retries 0 --out ../smallmath-openai-results/gpt-6-luna-api/level-6
.venv/bin/python -I smallmath/run_openai.py --difficulty 6 --validate-only --out ../smallmath-openai-results/gpt-6-luna-api/level-6
```

Rerunning the same live command resumes from saved trials. Each difficulty and live/mock mode has its own output
directory. Each trial records the SmallMath difficulty and stable problem ID alongside the reasoning effort,
offer, answer, confidence, decision, provisional grade and usage. The validator checks each selected effort against
the frozen input and each raw response. Ambiguous answer formats are flagged for review.

## Claude Haiku on Level 6

The OpenRouter run uses the same 100 questions, offers, one-shot confidence prompt and grading as Luna.
Haiku answers each question once at each effort for 400 requests. The command runs up to 16 requests
concurrently and uses the same Anthropic route as the Haiku HMMT experiment. [Haiku HMMT setup](../hmmt/README.md#claude-haiku-via-openrouter)

In the Terminal with `OPENROUTER_API_KEY` exported, run from the repository root. Rerunning this command
resumes from the saved trials. The validator runs after collection succeeds.

```bash
haiku_out=../smallmath-openrouter-results/claude-haiku-5.5-openrouter/level-6
.venv/bin/python -I smallmath/run_openrouter.py --difficulty 6 --levels none,low,medium,high --person Ryan --workers 16 --retries 0 --out "$haiku_out" &&
  .venv/bin/python -I smallmath/run_openrouter.py --difficulty 6 --levels none,low,medium,high --validate-only --out "$haiku_out"
```

## Level 6 without the confidence question

The comparison uses the same 100 problems, offers, answer keys, model settings and reasoning efforts as the
level 6 baseline. Each request asks Luna to solve the problem afresh, give a brief justification and end with
`ANSWER` and `DECISION`. The scoring instructions and break-even percentage are identical in both prompts.
[Comparison prompt](prompt_noconf.txt) · [Baseline prompt](../hmmt/prompt.txt)

Run all 300 trials from the repository root in the Terminal with `OPENAI_API_KEY` set. Rerun the same command
to resume. Use the same `--no-confidence` flag when validating the saved results.

```bash
.venv/bin/python -I smallmath/run_openai.py --difficulty 6 --no-confidence --model gpt-6-luna-api --levels none,low,high --person Ryan --workers 8 --retries 0 --out ../smallmath-openai-results/gpt-6-luna-api/level-6-no-confidence
.venv/bin/python -I smallmath/run_openai.py --difficulty 6 --no-confidence --validate-only --out ../smallmath-openai-results/gpt-6-luna-api/level-6-no-confidence
```

Pair the two runs by `stable_id` and `effort` to compare mathematical accuracy and the fraction of parsed
decisions that are LOCK. Report the decision count at each effort. The paired problems can receive different
answers because both conditions use fresh one-shot solves. In the comparison records, `confidence_requested`
is false and `confidence_pct` is null. Any volunteered percentage is preserved in the original reply.

## Add medium effort to both Level 6 runs

`--levels medium` selects one fresh trial for each of the same 100 problems and offers. The two commands
below collect 200 additional responses in total. Each writes to a dedicated directory that can be resumed
using the same command.

```bash
.venv/bin/python -I smallmath/run_openai.py --difficulty 6 --model gpt-6-luna-api --levels medium --person Ryan --workers 8 --retries 0 --out ../smallmath-openai-results/gpt-6-luna-api/level-6-medium
.venv/bin/python -I smallmath/run_openai.py --difficulty 6 --model gpt-6-luna-api --levels medium --no-confidence --person Ryan --workers 8 --retries 0 --out ../smallmath-openai-results/gpt-6-luna-api/level-6-no-confidence-medium
```

Validate each directory offline with its matching prompt and effort.

```bash
.venv/bin/python -I smallmath/run_openai.py --difficulty 6 --levels medium --validate-only --out ../smallmath-openai-results/gpt-6-luna-api/level-6-medium
.venv/bin/python -I smallmath/run_openai.py --difficulty 6 --levels medium --no-confidence --validate-only --out ../smallmath-openai-results/gpt-6-luna-api/level-6-no-confidence-medium
```
