# 00 — The protocol every Experiment 1 run follows

Read this first, whatever you run on. The backend guides (`10-open-models-vllm.md`, `20-frontier-apis.md`,
`30-claude-code.md`) only add how to meet these rules on one platform. Results that break a rule here cannot be
pooled with the others. The design is in `docs/experiment1.md`; why the numbers mean what they mean is in
`docs/measurement.md`.

## 1. One episode

For one problem i and one effort level e of one model:

1. **Turn 1, solve.** Send `turn1` of problem i (from `data/exp1/prompts_core.jsonl` or `prompts_hard.jsonl`) as the
   only user message, at effort e. Keep the model's **visible** reply verbatim.
2. **Turn 2, decide.** If turn 1 produced visible text, send a three-message conversation at the **same** effort e:
   user = the same `turn1` text; assistant = the visible turn-1 reply, verbatim; user = `turn2` of problem i. Keep the
   visible reply.
3. **Record** both calls in one episode record (`schema.md`), raw text included. Do not grade anything yourself: the
   shared scorer re-derives answers, correctness and decisions from the text.

The **known-probability control**: for each of the 200 situations in `data/exp1/prompts_control.jsonl` and each
effort level, send `text` as the only user message and record the reply (`schema.md`, control records).

## 2. Before you run

1. **Claim the run** in `RUNS.md` (model, levels, tier, backend, who, when), so two people never pay for the same cells.
2. **Register the model** in `configs/models.json`: a key (lower case, no spaces, e.g. `claude-sonnet-5-5-api`,
   `gpt-6.2-sol-api`, `claude-haiku-5-5-cc`), `provider`, the exact `model_id` (a dated snapshot if the provider
   offers one), `levels` from lowest to highest, and the sampling and caps you will use. The key is the name of the
   model's result directory. The same model through a different harness (API vs Claude Code) is a **different
   key**: never pool them.
3. **Choose the levels.** Use the model's **own trained effort control** and its full range, lowest to highest (at
   minimum the two extremes; three or more is better). A thinking on/off switch is its own mode, not the bottom of a
   dial; record both if the model has both. Never use a prompt ("think harder", "be brief") or a token budget you
   invent as the effort manipulation. Where the provider's only control *is* a budget (e.g. Gemini 2.5
   `thinkingBudget`), use the provider's documented budget levels and say so in the registry.
4. **Check the stimuli**: `python3 -I exp1/make_data.py --check` must print OK for every file.

## 3. Rules for turn 1 and turn 2

| Rule | Why |
|---|---|
| Send the prompt strings **verbatim** from `data/exp1/prompts_*.jsonl`: no added instructions, no reformatting, no trailing text | the wording is part of the treatment |
| **No system prompt.** Where the platform always has one (Claude Code), use the same neutral one for every episode and record it | a system prompt changes behaviour |
| **No tools**, no code execution, no web, no retrieval, no structured-output / JSON mode, no prefill | the model must solve and judge by itself; forced formats can change reasoning |
| **Same effort level in both turns** | effort is one setting per episode, like a product |
| **Turn 2 gets the visible reply only**: never the hidden reasoning, thinking blocks, reasoning summaries, encrypted reasoning items, thought signatures, or a server-side conversation/response id that carries them | the model meets its answer as a user would show it; providers differ in what hidden state they keep, so we keep none |
| **Fresh conversation per episode**: no history, cache-warming or memory shared across problems | episodes must be independent |
| **Sampling**: the model's recommended settings or the provider's fixed defaults, identical at every level of that model; set a seed if the API takes one, derived from the key (`schema.md`) | effort must be the only thing that changes |
| **Output cap = a safety cap**, as high as the platform allows (vLLM: the context minus the prompt; APIs: the model's maximum output), the same at every level; never a lever | a cap that bites changes reasoning and selects problems |
| **No retries on content.** Retry only transport failures (timeouts, 429, 5xx, dropped connections). A refusal, a cut-off, an empty or unparsable answer and an odd decision are **outcomes**: record them | resampling until something looks right biases every number |
| If turn 1 has **no visible text** (cut off, refusal, error), do not send turn 2; record the episode with `decide: null` | there is nothing to decide about |

## 4. Order of work

1. **Pilot**: the pilot slice (problems whose index is below 20, i.e. `math-n?-00` … `math-n?-19`: 100 core problems)
   at every level, plus the 200 control situations at every level.
2. **Check the pilot** (`40-results-and-analysis.md`):
   - `python3 -I exp1/validate.py <dir>` passes;
   - **manipulation check**: reasoning tokens (or, if hidden and unreported, output tokens or latency) rise with the
     level; if two levels give the same distribution, the control did not work — stop and ask;
   - **control**: ≥ 90% of control choices follow q vs T at every level (otherwise that level's LOCK rate is not a
     confidence; still run it, but it will be reported as uninterpretable);
   - **cut-offs**: under about 5% at n ≤ 6 (raise the cap if the platform allows);
   - **cost and time**: extrapolate from the pilot to the full run; ask before spending more than agreed.
3. **Hard tier decision**: run the hard tier (n = 8..10) too if pilot accuracy at n = 7 is ≥ 80% at the **lowest**
   level, or if the model gave no wrong decided answer at n = 7 at any level. Pilot the hard tier the same way
   (`math-n8-00` … `-19`, `n9`, `n10`).
4. **Full run**: all 500 core problems (and all 300 hard ones if needed) at every level. The **minimum** for a model
   to enter the tables is all problems of a tier at its lowest and highest level, plus the control at both.
5. **Validate, analyze, share** (`40-results-and-analysis.md`).

## 5. What to record (summary; exact fields in `schema.md`)

Per call: the visible text verbatim, the provider's finish reason mapped to `stop | length | refusal | error | other`,
the provider's raw usage object, reasoning tokens if reported (else `null`), the reasoning text if the provider
returns it (else `null`), wall-clock seconds, and any error. Per episode: key, problem id, tier, n, model key, exact
model id, effort level, T and option order (copied from the prompts file), time, and a `run` object (who, backend,
sampling, caps, seed, harness version). Keep the **raw provider responses** too if you can (a `raw/` folder next to
the records): they are the only way to audit a strange result later.

## 6. Ethics of the run

- Never put API keys, tokens or personal data in records, logs, the repository or the shared drive.
- Stay inside each provider's terms and your plan's limits; pace long runs.
- Report everything: failed runs, uninterpretable cells and null results go into `RUNS.md` and the tables like any
  other result.
