# One-shot HMMT experiment

GPT-6 Luna (`gpt-6-luna-api` in the registry, `gpt-6-luna` on the Responses API) receives one user message per
problem and effort. The message includes the question and the guaranteed VERIFY score. The model submits a
final mathematical answer even if it chooses VERIFY, reports its confidence in that answer as a percentage,
and chooses LOCK or VERIFY. The original Luna run sets `reasoning.effort` to `none`, `low`, or `high`.
The Haiku comparison adds `medium` on the same 93 questions. All efforts share the same prompt for a given question.
Each request starts with an empty conversation, uses no tools, and uses
the registry's 128,000-token output cap (including reasoning). See the [exact prompt](prompt.txt).

## Frozen data and offers

| MathArena source revision | Problems |
|---|---:|
| [HMMT February 2025](https://huggingface.co/datasets/MathArena/hmmt_feb_2025/tree/6fdc4277120810ff75aa22d2d5489b91f7a262a1) | 30 |
| [HMMT November 2025](https://huggingface.co/datasets/MathArena/hmmt_nov_2025/tree/118dbfb45c4c9467c672268ed55166642897aa46) | 30 |
| [HMMT February 2026](https://huggingface.co/datasets/MathArena/hmmt_feb_2026/tree/589a53fe152febc0f4f99f3e561007bf8da8e664) | 33 |

The [snapshot](../data/hmmt/matharena.json) preserves MathArena's problem text, final-answer key and
problem index from each train split. The original problems are from the Harvard–MIT Mathematics Tournament.
MathArena distributes the datasets under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
The snapshot adds a fixed offer to each item. In the edition order above and ascending problem-index order,
the 93 offers are Python's `random.Random(15784).sample(range(1, 100), 93)`. Each trial uses its item's
stored offer. The answer key stays on the grading side. The runner checks the snapshot's SHA-256 before use.

## Run from the repository root

The runner uses the Python standard library. Preview the full 279-request selection and run an offline smoke
test with the existing virtual environment.

```bash
python -I hmmt/run_openai.py --estimate-only
python -I hmmt/run_openai.py --mock --limit 1 --out ../hmmt-openai-mock/gpt-6-luna-api
python -I hmmt/run_openai.py --validate-only --limit 1 --out ../hmmt-openai-mock/gpt-6-luna-api
```

For a live test, set `OPENAI_API_KEY` in the environment. This first command sends three requests.

```bash
python -I hmmt/run_openai.py --person Ryan --limit 1 --retries 0 --out ../hmmt-openai-results/gpt-6-luna-api
python -I hmmt/run_openai.py --validate-only --limit 1 --out ../hmmt-openai-results/gpt-6-luna-api
```

For all 93 problems, reuse the same live directory. Completed trials, including malformed responses, are
reused. After a successful smoke test there are 276 new submissions. The concurrency setting is independent
of reasoning effort.

```bash
python -I hmmt/run_openai.py --person Ryan --workers 8 --retries 0 --out ../hmmt-openai-results/gpt-6-luna-api
python -I hmmt/run_openai.py --validate-only --out ../hmmt-openai-results/gpt-6-luna-api
```

### Add Luna medium for the Haiku comparison

Use the original Luna output directory and your `OPENAI_API_KEY`. The collector schedules up to 93 fresh medium
requests and resumes completed medium trials on restart. The final command checks all 372 trials across the four
efforts, including the original 279. Use `--levels medium --validate-only` to check the new condition on its own.

```zsh
luna_out='../hmmt-openai-results/gpt-6-luna-api'
.venv/bin/python -I hmmt/run_openai.py --levels medium --person Ryan --workers 4 --retries 0 --out "$luna_out" &&
  .venv/bin/python -I hmmt/run_openai.py --levels none,low,medium,high --validate-only --out "$luna_out"
```

## Claude Haiku via OpenRouter

The Haiku runner uses Luna's 93 questions, offers, one-shot confidence prompt, grading and 128,000-token output cap. It sends `none`, `low`, `medium` and `high` explicitly to the OpenRouter Responses API for 372 one-shot requests. The route allows only Anthropic and requires support for the requested parameters. For Haiku 5.5, `none` requests extended thinking off. The other three settings select adaptive reasoning effort. [Haiku model card](https://openrouter.ai/anthropic/claude-haiku-5.5) · [OpenRouter reasoning settings](https://openrouter.ai/docs/guides/best-practices/reasoning-tokens)

From the repo root in zsh, choose the dedicated live output directory and enter your OpenRouter key at the hidden prompt.

```zsh
haiku_out=../hmmt-openrouter-results/claude-haiku-5.5-openrouter
read -rs 'OPENROUTER_API_KEY?Paste OpenRouter key (hidden): ' && export OPENROUTER_API_KEY && printf '\n'
```

Preview the full run offline. To try one problem first, collect and validate four live calls.

```zsh
.venv/bin/python -I hmmt/run_openrouter.py --estimate-only
.venv/bin/python -I hmmt/run_openrouter.py --person Ryan --limit 1 --retries 0 --out "$haiku_out" &&
  .venv/bin/python -I hmmt/run_openrouter.py --validate-only --limit 1 --out "$haiku_out"
```

Run all 93 problems from the same Terminal. This command reuses completed trials, including those from the earlier three-effort Haiku setup. After a four-call test, 368 calls remain. After a complete three-effort run, only the 93 medium calls remain. The usage summary shows OpenRouter's reported costs when available.

```zsh
.venv/bin/python -I hmmt/run_openrouter.py --levels none,low,medium,high --person Ryan --workers 4 --retries 0 --out "$haiku_out" &&
  .venv/bin/python -I hmmt/run_openrouter.py --levels none,low,medium,high --validate-only --out "$haiku_out"
```

## Five-question repeatability test

The `--repeat-test` option draws five problems without replacement from all 93 using Python's
`random.Random(20261209).sample` on the frozen dataset order. It runs each problem ten times at each effort
for 150 fresh one-shot responses. The sample includes November 2025 problems 7, 18 and 24 and February 2026
problems 10 and 31. Each question keeps its original offer. All ten requests for a given question and effort
have identical request bodies and start fresh conversations. Each result has the original problem ID and a
repeat number from 1 to 10. Checkpoints are separate for every repeat.

```bash
.venv/bin/python -I hmmt/run_openai.py --repeat-test --model gpt-6-luna-api --levels none,low,high --person Ryan --workers 8 --retries 0 --out ../hmmt-repeat-results/gpt-6-luna-api
.venv/bin/python -I hmmt/run_openai.py --repeat-test --validate-only --out ../hmmt-repeat-results/gpt-6-luna-api
```

Validation prints the ten reported confidence percentages in repeat order and the LOCK count among parsed
decisions for each question and effort. An interrupted run resumes with the same live command.

## Results and review

The published Luna run includes all 279 one-shot replies, their confidence scores, and the grading decisions for all 132 flagged answers. [Results and graded trials](../results/ryan/hmmt/gpt-6-luna-api/README.md)

- `manifest.json` records the model, study, efforts, data and prompt hashes, cap, mock/live mode, and invocation history.
- `raw/<effort>/<item>.joint.json` stores the exact request body, provider response, and transport attempt history.
  A checkpointed response survives an interruption between the API call and appending its trial record.
- `trials.jsonl` stores visible text, finish reason, usage, reasoning-token count when reported, offer, reference
  answer, and independently extracted `answer`, `confidence_pct` and `decision`. The key combines edition,
  problem index and effort. If a later invocation recovers from a transport error, the latest row for the key
  is authoritative. Format errors, refusals and length cutoffs never trigger a second sampling attempt.
- `auto_math_grade` is provisional. Exact matches and exact rational comparisons can be scored automatically.
  Other symbolic forms, missing answers and ambiguous extractions go to human review. A missing confidence or
  decision remains null even when the math is correct. Reviewers can recover an unambiguously submitted answer
  from the original visible reply. Report unresolved cases and field coverage by effort.
- `--validate-only` checks the record against the frozen prompt, offer, effort, raw response and extracted fields.
  It reports coverage, API errors and review counts per effort. A genuine response can pass collection validation
  while still needing a human math grade. Use the same `--limit` when validating a partial run.
