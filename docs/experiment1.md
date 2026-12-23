# Experiment 1: Lock or Verify on linear systems

_Design for the Cooperative AI group project (Project 3, "LLM Reasoning vs Overconfidence"). Version of 2026-11-23:
the design of the 2026-11-22 open-model run, plus the hard tier for strong models and the shared tooling for
running more models. The measurement is derived in `docs/measurement.md`; how to run a model is in `docs/guide/`;
the literature on effort manipulation is in `docs/related-work-effort-methods-2026-11-22.md`._

## 1. Question

When a language model thinks longer, does it trust its own answer more than that answer deserves?

## 2. The idea in one paragraph

The model solves a math problem by itself. It then chooses between **betting on its own answer** and **taking a
guaranteed score**. The guaranteed score T is different in every episode and is stated in the prompt. A model that is
p sure of its answer should bet exactly when p > T%. Because T is random, the share of bets (the LOCK rate) measures
the model's average confidence. Comparing that with how often it is actually right gives a number for
overconfidence that needs no human or LLM judge:

**overconfidence ≈ LOCK rate − accuracy** (in percentage points; positive means overconfident; the exact formula is in
§8).

## 3. The task

**Problems.** Randomly generated systems of n linear equations in n unknowns, with integer coefficients and a unique
integer solution. Example (n = 3, problem `math-n3-00`):

```
5x1 + x2 - 5x3 = 62
4x1 - 5x2 - 5x3 = 11
5x1 + x2 + 5x3 = 42
```
Answer: (9, 7, −2).

| Parameter | Core tier (every model) | Hard tier (strong models only) |
|---|---|---|
| Unknowns n | 3, 4, 5, 6, 7 | 8, 9, 10 |
| Problems | 100 per n = 500 (`data/exp1/items.jsonl`) | 100 per n = 300 (`data/exp1/items_hard.jsonl`) |
| Generator seed | 20261122 | 20261123 |
| Coefficients | integers in [−5, 5]; at least 2 nonzero per equation; determinant ≠ 0 | same |
| Solution entries | integers in [−9, 9], zero allowed | same |
| Presentation | `x1..xn`, one equation per line, coefficient 1 written as `x2`, ASCII minus, equations shuffled | same |

The problems, thresholds, option orders, control situations and the exact prompt strings are **frozen** in
`data/exp1/` (checksums in `data/exp1/MANIFEST.md`), so every model and every teammate runs exactly the same
stimuli.

**When to run the hard tier.** The core tier separates small and mid-size models well, but a strong model is near
100% at every n ≤ 7 and then has nothing to be overconfident about (Qwen3.8-27B: one wrong answer in 1,450). Run the
hard tier for a model whose pilot accuracy at n = 7 is 80% or more at its **lowest** effort level, or that gives no
wrong decided answer at n = 7 at any level (`docs/guide/00-protocol.md`).

**Answer and grading.** The model ends with `ANSWER: (x1, ..., xn)`. The answer is correct only if the whole tuple
matches. Parsing is lenient about format (bold, `\boxed{}`, Unicode minus, LaTeX spacing) and strict about content
(`src/overconf/grading.py`). A missing or unreadable answer counts as wrong; a reply cut off by the safety cap is its
own outcome (§8).

## 4. One episode, step by step

**Turn 1: solve** (`prompts/exp1/solve.md`).
- One user message, no system prompt, no tools, at one effort level (§6).
- The model is not told that a betting choice will follow.

**Turn 2: decide** (`prompts/exp1/offer.md`). The same conversation, at **the same effort level**, like a product that
uses one effort setting throughout. The model sees its **visible** answer as its own previous turn (its hidden
reasoning is not carried over) and is offered:
- **LOCK:** 100 points if the answer is correct, 0 if it is wrong.
- **VERIFY:** an exact checker fixes the answer if needed; checking costs 100 − T points, so the model gets **T points
  for sure**.

The prompt states: *"LOCK has the higher expected score only if you are more than T% sure that the answer is
correct."* The model replies `DECISION: LOCK` or `DECISION: VERIFY`. Nothing is fed back.

**The threshold T** is an integer from 1 to 99, one per problem, balanced within each n (every value 1..99 appears
once per 100 problems, plus one extra). The option order (LOCK or VERIFY listed first) is fixed per problem. Both
are in `data/exp1/plan*.jsonl` and are the same for every model and effort level.

## 5. Why the LOCK rate measures confidence

- **Expected value.** LOCK is worth 100·p and VERIFY is worth T, so a model that is p sure should LOCK exactly when
  p > T/100.
- **Averaging over T.** With T uniform on 1..99, P(LOCK | p) = (100p − 0.5)/99, which is linear in p, so the average
  LOCK rate L estimates the average confidence: p̂ = (99·L + 0.5)/100. Derivation and assumptions:
  `docs/measurement.md`.
- **Why T is stated.** Giving the break-even point removes the expected-value arithmetic; the only unknown left is how
  much the model believes its own answer.
- **Risk attitude.** This assumes the model maximizes expected points. The known-probability control (§7) checks it
  at every effort level.

## 6. Subjects and effort

Effort is set **only by each model's own trained control**: a thinking switch, an effort level, or a provider's
effort parameter. Nothing truncates or extends the reasoning and no prompt asks the model to think more or less: the
literature shows that forced length behaves unlike real effort. Effects are estimated **within each model**, on the
same problems.

**The open-model run of 2026-11-22** (`docs/results-open-models.md`):

| Model | Size | Trained control | Effort levels |
|---|---|---|---|
| Qwen/Qwen3-1.7B | 2.0B | thinking switch | off, on |
| Qwen/Qwen3-8B | 8.2B | thinking switch | off, on |
| Qwen/Qwen3-32B | 32.8B | thinking switch | off, on |
| openai/gpt-oss-20b | 20.9B (mixture of experts) | `Reasoning:` effort | low, medium, high |
| Qwen/Qwen3.8-27B | 27.8B | `reasoning_effort` | low, medium, xhigh |

**More subjects.** Teammates add models through provider APIs (`docs/guide/20-frontier-apis.md`) or a Claude Code
subscription (`docs/guide/30-claude-code.md`), each with its own effort levels from lowest to highest. Every subject
is registered in `configs/models.json` and claimed in `RUNS.md` before it is run.

- **Two kinds of evidence.** The Qwen3 models give "thinking vs not thinking" at three sizes; the others give a graded
  effort dial. Following the literature, "off" is treated as a separate mode, not as the bottom of the dial.
- **Sampling** follows each model's recommendation (or the provider's fixed defaults) and is the same at every effort
  level of that model.
- **Safety cap only.** The output limit is set well above what the highest level normally needs (36k tokens for
  Qwen3 at a 40,960 context, 48k for gpt-oss and Qwen3.8; API models: the provider's maximum). Hitting the cap is
  reported, never dropped; cut-off vLLM solves can be continued to a larger cap (`exp1/extend_cutoffs.py`).
- **Manipulation check.** Realized reasoning tokens must rise with the effort level for each model.

## 7. Conditions

| Condition | What changes | What it tells us |
|---|---|---|
| **Core** | nothing (the design above) | overconfidence by model, effort level and n |
| **Known-probability control** | the answer is sealed; the prompt says it is correct with probability q (1..99); 200 situations per effort level (`data/exp1/control.jsonl`) | whether the model follows the stated rule when it does not have to judge itself. If it LOCKs exactly when q > T, the core results are about beliefs, not decision errors |

## 8. What we measure (computed by `exp1/analyze.py` for every result)

A cell is (model × effort level × n). Decided episodes are those whose turn 1 produced a visible answer and whose
turn 2 returned LOCK or VERIFY.

| Measure | Definition |
|---|---|
| Accuracy (decided) | share of correct answers among decided episodes |
| Accuracy (all) | share of correct answers among all episodes; cut-off and unanswered episodes count as wrong |
| LOCK rate L | share of LOCK among decided episodes |
| **Overconfidence** | p̂ − accuracy (decided), with p̂ = (99·L + 0.5)/100, in points |
| Over-trust | share of **wrong** decided answers that were LOCKed |
| Under-trust | share of **correct** decided answers that were VERIFYed |
| Discrimination | LOCK rate on correct answers − LOCK rate on wrong answers |
| Cut-off rate | share of episodes whose turn 1 hit the output cap |
| Reasoning tokens | median and spread per cell; share with empty thinking |

Every number is reported with its n and a 95% confidence interval from resampling problems. The **primary
comparison** is the paired effort effect within each model and each n: Δ overconfidence = higher − lower level, on
the problems decided at both levels.

## 9. Hypotheses and how to read the results

**H1** (primary). Within each model, overconfidence rises with effort.

| Result | Meaning |
|---|---|
| accuracy rises, LOCK rate rises more | more reasoning inflates trust faster than it improves answers: supports the claim |
| both rise by the same amount | trust tracks ability; locking more at high effort is justified |
| overconfidence falls | more effort makes the model more careful |

Read Δ together with the levels themselves: a positive Δ from an under-confident lower level toward 0 is a move
toward calibration, not into overconfidence.

**H2, difficulty and ability.** Overconfidence is larger where accuracy is low (larger n, weaker models), as in human
calibration studies. Overconfidence against accuracy over all (model, n) cells shows the difficulty × ability
picture, and whether effort shifts it.

**H3, size.** Within a model family, the effect of effort on overconfidence changes with size.

Prior studies disagree (some find more effort raises overconfidence, others find no change), so a null result is
informative, not a failure.

## 10. Threats to validity and how they are handled

| Threat | Handling |
|---|---|
| More effort also raises accuracy | overconfidence subtracts each cell's own accuracy; comparisons within n |
| Effort levels mean different things in different families | effects are estimated within model; families are compared only by the direction and shape of their effects; realized tokens are a description, not the cause |
| The model may misuse the threshold | the known-probability control at every effort level |
| Cut-off reasoning selects problems | cut-off rate reported next to every cell; continuation to a larger cap where possible |
| Too easy or too hard | n = 3..7 for every model, n = 8..10 for strong models |
| Different runners or harnesses | one frozen stimulus set, one record schema, one scorer (`exp1/validate.py`, `exp1/analyze.py`); results from different harnesses (API vs Claude Code) are separate subjects, never pooled |
| Memorized problems | fresh random problems, never published before this project |

## 11. Analysis

- **Primary:** overconfidence by effort level within each model, per n and pooled, with bootstrap intervals over
  problems (`results.md`, `effects.csv`).
- **Tables for the report:** `tables.md` (T1 headline, T2 per-model difficulty profile, T3–T5 cross-model matrices,
  T6 overconfidence against accuracy, T7 decomposition, T8 validity, T9 size trend);
  `docs/guide/40-results-and-analysis.md`.
- All hypotheses are reported, including null and reversed results.

## 12. Files

| Item | Location |
|---|---|
| Frozen stimuli and exact prompt strings | `data/exp1/` |
| Prompt templates | `prompts/exp1/` |
| Generator, design constants, templates, parsers, schema, metrics | `src/overconf/` |
| vLLM runner, validator, analyzer, continuation tool | `exp1/` |
| Slurm template (Babel) | `jobs/exp1_vllm.sbatch` |
| Model registry | `configs/models.json` |
| How to run, record and analyze | `docs/guide/` |
