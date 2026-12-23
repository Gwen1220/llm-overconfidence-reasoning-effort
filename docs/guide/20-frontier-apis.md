# 20 — Frontier models through provider APIs

How to run Experiment 1 on a hosted model (Anthropic, OpenAI, Google, DeepSeek, xAI) so that its records can be
scored and pooled with everyone else's. Read `00-protocol.md` and `schema.md` first. OpenAI has a runner in
`exp1/run_openai.py`. For the other providers, write a driver following this guide. Check its output with
`exp1/validate.py`. Every provider detail below
comes from the official documentation read on 2026-11-23 (`docs/reference/api-reasoning-params-2026-11-23.md`, with
a source URL for each claim; Anthropic: the Claude API reference). **Model line-ups change monthly: re-check the
model page of your model before the pilot**, and record what you checked in the manifest.

## 1. What your runner must do

```
for level in levels(model):                       # lowest to highest, from configs/models.json
    for p in prompts_core.jsonl (pilot slice first):
        key = p.id + "|" + level;  skip if key already in episodes.jsonl
        r1 = call(messages=[user: p.turn1], effort=level, cap=MAX_SOLVE)            # turn 1
        decide = None
        if visible_text(r1) and not error(r1):
            r2 = call(messages=[user: p.turn1, assistant: visible_text(r1), user: p.turn2],
                      effort=level, cap=MAX_DECIDE)                                  # turn 2, same level
            decide = to_call_object(r2)
        append episodes.jsonl: {schema, key, id, tier, n, model, model_id, effort: level, T: p.T,
                                lock_first: p.lock_first, solve: to_call_object(r1), decide, error, time, run}
for level in levels(model):
    for c in prompts_control.jsonl:
        r = call(messages=[user: c.text], effort=level, cap=MAX_DECIDE)
        append control.jsonl: {schema, key: c.key + "|" + level, ctl: c.ctl, model, model_id, effort: level,
                               q: c.q, T: c.T, lock_first: c.lock_first, reply: to_call_object(r), error, time, run}
```

- `visible_text(r)`: only the text the user would see (§3 per provider). Never reasoning, summaries, encrypted
  reasoning or signatures.
- `to_call_object(r)`: `content`, `finish_reason` mapped to `stop | length | refusal | error | other` (`schema.md`),
  `usage` (raw), `reasoning_tokens` (or null), `reasoning` (null unless the provider returns raw reasoning),
  `seconds`, `error`.
- **Retries**: only for transport errors (timeouts, 429, 5xx, connection resets), with exponential backoff; after the
  last retry, record `finish_reason: "error"` and the message, and redo those keys later. Never retry a reply because
  of its content.
- **Keep the raw responses** (`raw/<key>.json`): providers change fields; raw responses let us re-map them later.
- **Store the exact request bodies of a few episodes** in the manifest notes, and **assert in code** that no turn-2
  request contains a reasoning item, thinking block, `encrypted_content`, `thoughtSignature`, `previous_response_id`
  or `conversation`.
- **Concurrency**: a thread pool sized to your rate limit; write each record when its episode finishes.
- **No `temperature` / `top_p` / `top_k`** unless the model accepts them at every level you test (most current
  reasoning models reject or ignore them). Record what you sent.

## 2. Caps, cost and time

**Caps.** Turn 1: the model's maximum output (Anthropic and OpenAI: 128,000; Gemini 4: 65,536 per request). Turn 2:
32,000 is plenty. For all of these providers except xAI's Chat API, **the cap counts reasoning tokens**, and a
response can be cut off before any visible text: that is `finish_reason: "length"`, an outcome.

**Cost.** From our open-model run, a strong reasoning model spends roughly 2–8k output tokens per core episode at a
high level (much more at n = 7, and on the hard tier 2–5× more). A full core run is 500 episodes per level plus 200
control calls per level. Rough output volume: **≈ 3–5 M tokens per level** on the core tier.

| Model (price per 1M output tokens, 2026-11-23) | ≈ cost per level, core tier | with Batch (−50%) |
|---|---|---|
| Claude Haiku 5.5 ($0.50) | $2 | $1 |
| Claude Sonnet 5.5 ($10) | $40 | $20 |
| Claude Opus 5.5 ($20) | $80 | $40 |
| GPT-6.2 Sol ($10) | $40 | $20 |
| GPT-6.2 Astra ($40) | $160 | $80 |
| Gemini 4 Hydrogen ($7.50) | $30 | $15 |

These are guesses to plan with, not quotes: **run the pilot slice, measure the tokens, extrapolate, and get the
group's OK before spending more than about $20 on one model.** Input tokens are small (prompts are 150–600 tokens; turn
2 repeats the visible answer).

**Batch APIs** (Anthropic Message Batches, OpenAI Batch, Gemini Batch) halve the price but take up to 24 h per pass
(Gemini expires batches after 48 h with no results). Turn 2 depends on turn 1, so a batched run is **two passes**:
all turn-1 requests, then all turn-2 requests built from the turn-1 outputs (match on your `custom_id` / `key`, not
on order). Use one service tier for all levels of a model.

## 3. Provider by provider

### 3.1 Anthropic (Claude Messages API)

| Setting | What to send | Notes |
|---|---|---|
| Endpoint / SDK | `POST /v1/messages`; Python `anthropic` SDK | For `max_tokens` above ~16k use streaming: `with client.messages.stream(**params) as s: msg = s.get_final_message()` (non-streaming requests that large hit HTTP timeouts) |
| Model id | exact id from the models table, e.g. `claude-opus-5-5`, `claude-sonnet-5-5`, `claude-haiku-5-5` | never a date-suffixed id you construct yourself; record `msg.model` |
| Effort | `output_config: {"effort": <level>}` with levels `low`, `medium`, `high`, `xhigh`, `max` | **always set it**: the default is `medium` on Opus 5.5 and Haiku 5.5, `high` on others. Levels: `low` → `max` (5 levels) |
| Thinking | `thinking: {"type": "adaptive"}` | Opus 5.5 cannot turn thinking off (`disabled` and `budget_tokens` return 400); effort is the only control. Sonnet 5.5: "off" is `{"type": "between_tools"}` (only at `high` or below) — with no tools that means no thinking; treat it as a separate mode like Qwen3 "off", not as a level of the dial. `budget_tokens` is rejected on current models: never use it |
| Thinking text | not returned: thinking blocks come back empty by default (`display: "omitted"`) and the raw chain of thought is never exposed; `display: "summarized"` returns a summary | record `reasoning: null`; do not request summaries unless you request them at every level, and never send them back |
| Sampling | do **not** send `temperature`, `top_p`, `top_k` (rejected on current models; rejected on every model from API version 2026-10-21) | provider defaults, identical at every level |
| Cap | `max_tokens` up to 128,000 (turn 1), 32,000 (turn 2) | thinking counts toward it; `stop_reason: "max_tokens"` → `length` |
| System prompt, tools, prefill | omit `system` and `tools`; never end with an assistant message (prefill returns 400 on current models) | |
| Turn 2 | `messages = [{"role":"user","content": turn1}, {"role":"assistant","content": <visible text>}, {"role":"user","content": turn2}]`, where the visible text is the concatenated `text` blocks of turn 1 | do **not** pass the turn-1 `thinking` blocks back (they carry the hidden reasoning). Pilot check: the API accepts a text-only assistant turn; if it ever refuses one, stop and report |
| Refusals | `stop_reason: "refusal"` (HTTP 200, `stop_details.category`) → `refusal` | **do not enable server-side `fallbacks`** or any fallback middleware: they silently answer with a different model. If a refusal happens, it is an outcome |
| Usage | `usage.input_tokens`, `usage.output_tokens` (thinking is billed as output), cache fields | no separate thinking-token count is documented: store the whole `usage`, set `reasoning_tokens: null` unless a field reports it |
| Batch | Message Batches API (`client.messages.batches.create`), 50% off; results come in any order: key by `custom_id` | two passes (§2) |
| Retries | the SDK retries 408/409/429/5xx twice by default; keep that, add your own backoff on top | |

Minimal turn-1 request (Python):

```python
import anthropic
client = anthropic.Anthropic()          # reads ANTHROPIC_API_KEY from the environment
params = dict(model="claude-sonnet-5-5", max_tokens=128000,
              thinking={"type": "adaptive"}, output_config={"effort": "high"},
              messages=[{"role": "user", "content": turn1}])
with client.messages.stream(**params) as s:
    msg = s.get_final_message()
visible = "".join(b.text for b in msg.content if b.type == "text")
finish = {"end_turn": "stop", "max_tokens": "length", "refusal": "refusal"}.get(msg.stop_reason, "other")
```

### 3.2 OpenAI

**First OpenAI pilot.** Use registry key `gpt-6-luna-api` to send the model ID `gpt-6-luna` with reasoning
effort `none`, `low`, and `high`. These are Luna's configured defaults for this experiment. Each solve and its
LOCK/VERIFY decision use the same effort, and each control runs at the corresponding effort. Run the
commands from the repository root with Python 3.9 or newer.

```bash
model=gpt-6-luna-api
levels=none,low,high
results=../exp1-openai-results
python3 -I exp1/make_data.py --check
python3 -I exp1/run_openai.py --model "$model" --levels "$levels" --only-pilot --estimate-only
```

The estimate is offline. To exercise the same three conditions with synthetic replies, use a distinct mock directory.

```bash
python3 -I exp1/run_openai.py --model "$model" --out "../exp1-openai-mock/$model" --mock --only-pilot --levels "$levels" --limit 1
python3 -I exp1/validate.py "../exp1-openai-mock/$model"
```

For paid calls, claim the model and tier in `RUNS.md` and set `OPENAI_API_KEY` in your terminal environment.
The first command below runs one core problem and one control at each of the three levels. Turning off transport
retries caps this test at nine requests. The second command runs the three-level pilot and reuses completed records
in the same directory.

```bash
python3 -I exp1/run_openai.py --model "$model" --out "$results/$model" --person "$USER" --only-pilot --levels "$levels" --limit 1 --retries 0
python3 -I exp1/run_openai.py --model "$model" --out "$results/$model" --person "$USER" --only-pilot --levels "$levels"
python3 -I exp1/validate.py "$results/$model"
python3 -I exp1/analyze.py "$results" --out "../exp1-openai-analysis" --models "$model"
```

The pilot has 100 core problems and 200 control situations per level. At three levels this is 300 solves,
up to 300 decisions and 600 controls, or up to 1,200 requests before retries. Actual cost depends on billed
output (including reasoning tokens), ordinary input, cache reads, and cache writes. The runner prices reported
cache writes at the applicable lifetime. To project the total cost of the 500-problem core tier from a completed
pilot at the same levels, multiply the cost of solves and decisions by five and add the measured control cost
once. The remaining 400 core problems would cost roughly four times the pilot's solve-and-decision spend.

Use `low` versus `high` to compare two levels of enabled reasoning. The `none` arm supplies the thinking-off
baseline. Report `high` as the highest effort tested here. Luna also supports `medium`, `xhigh`, and `max`.
The shared validator shows zero records for those three untested levels. The team's full-range comparison
would require the `max` endpoint as well. See the
[experiment protocol](00-protocol.md#4-order-of-work) and the [Luna model page](https://developers.openai.com/api/docs/models/gpt-6-luna).

**GPT-6.2 Sol.** Use the same commands with `model=gpt-6.2-sol-api` and `levels=low,high`.
These two efforts match Luna's enabled-reasoning conditions. The project's November 23 API reference records
that Sol rejects `none`. The one-problem test checks account access and both efforts in up to six requests.
The two-level pilot makes up to 800 requests before retries, including the one-problem test.
The offline estimate uses $2 per million uncached input tokens and $10 per million output tokens.
The reference gives a 30-minute cache write rate of 1.25 times the input price. It leaves the Sol-specific
cache read and 12-hour write rates unspecified, so the runner labels the dollar figure as a subtotal when
either token count is positive. [Project API reference](../reference/api-reasoning-params-2026-11-23.md)

| Setting | What to send | Notes |
|---|---|---|
| Endpoint | `POST /v1/responses` (recommended) or `/v1/chat/completions` | both work; Chat Completions never carries reasoning between turns |
| Model id | prefer a dated snapshot (`gpt-5.5-2026-04-23`, `gpt-5.4-2026-03-05`); GPT-5.6 and GPT-6.x have **no** dated snapshots — record the run dates and the response's `model` field | avoid `*-pro` models and `reasoning.mode: "pro"` |
| Effort | Responses `reasoning: {"effort": <level>}`; Chat `reasoning_effort` | values `none`, `minimal`, `low`, `medium`, `high`, `xhigh`, `max`; **each model accepts a subset** (see the model page). Defaults differ: **GPT-5.4 and 5.2 default to `none` (no reasoning)**, most others to `medium` — always set it. `none` returns 400 on GPT-6 Astra and GPT-6.2. Treat `none` as "thinking off", a separate mode |
| Sampling | omit `temperature`, `top_p` (errors at any effort but `none` on GPT-5.4/5.2; unsupported on GPT-6.2) | the Responses API has no `seed`; Chat has a best-effort beta `seed` (log `system_fingerprint`) |
| Cap | `max_output_tokens` (Responses) / `max_completion_tokens` (Chat), up to 128,000 | **counts reasoning**; cut-off = Responses `status: "incomplete"` with `incomplete_details.reason: "max_output_tokens"`, or Chat `finish_reason: "length"`, possibly with no visible text |
| State | `store: false` | never `previous_response_id` or `conversation`: they carry all earlier output items, reasoning included (GPT-5.6 defaults to `reasoning.context: all_turns`) |
| Turn 2 | `input: [{"role":"user","content":turn1}, {"role":"assistant","content":<visible>}, {"role":"user","content":turn2}]` | `<visible>` = the concatenated `output_text` of the `type: "message"` items of turn 1; drop every `type: "reasoning"` item and its summary. With no reasoning items in the request there is nothing to carry |
| Other fields | omit `instructions` (system prompt), `tools`, `text.verbosity` (changes answer length), `reasoning.summary` | OpenAI adds hidden system content of its own; nothing to do about it, but it is the same at every level |
| Usage | Responses `usage.output_tokens_details.reasoning_tokens`; Chat `usage.completion_tokens_details.reasoning_tokens` | `output_tokens` already includes reasoning |
| Refusal | a `refusal` content item (Responses) / `message.refusal` (Chat), or `content_filter` | → `refusal` |
| Batch | `POST /v1/batches`, `completion_window: "24h"`, one model per file, ≤ 50,000 requests | Flex is not available on GPT-6.2; background windows (2 h / 8 h, 30–40% off) are a beta |

### 3.3 Google Gemini

| Setting | What to send | Notes |
|---|---|---|
| Endpoint | `POST /v1beta/models/{model}:generateContent` (REST) | do **not** use the SDK chat object or the Interactions API for turn 2 (both carry the hidden reasoning); Batch exists only for `generateContent` |
| Model id | a stable id, e.g. `gemini-4-neon`, `gemini-4-hydrogen`; record `modelVersion` from the response | **do not use `gemini-2.5-pro` / `gemini-2.5-flash`: from 2026-12-01 they are silently served by other models**; avoid `-latest` aliases and previews |
| Effort | `generationConfig.thinkingConfig.thinkingLevel`: Gemini 4 Neon/Hydrogen `low`, `medium`, `high` (default), `xhigh`; Carbon/Argon/3.8 Flash `low`, `medium` (default), `high` | always set it. Thinking cannot be disabled on Gemini 4. `thinkingBudget` is for Gemini 2.5 only — on Gemini 4 it is silently mapped to the nearest level, and sending both returns 400 |
| Thought text | `includeThoughts: false` | thought summaries are not the reasoning; never send them back |
| Sampling | omit `temperature`, `topP`, `topK` (ignored on Gemini 4 and 3.6+, soon rejected) | `seed` is accepted; its effect on thinking models is undocumented |
| Cap | `maxOutputTokens: 65536` on Gemini 4 | **includes thinking**. Above 65,536 Gemini 4 starts "long decode" across several requests (`finishReason: CONTINUATION`); stay at 65,536. Non-streaming REST calls to Carbon/Argon stop at 32,768 |
| Turn 2 | `contents: [{"role":"user","parts":[{"text":turn1}]}, {"role":"model","parts":[{"text":<visible>}]}, {"role":"user","parts":[{"text":turn2}]}]` | `<visible>` = the `text` of turn-1 parts whose `thought` is not true; **strip every `thoughtSignature`** (documented as allowed for text parts). If you ever get `finishReason: MISSING_THOUGHT_SIGNATURE`, stop and report |
| System prompt, tools, JSON mode | omit `systemInstruction`, `tools`, `responseMimeType` / `responseSchema` | |
| Usage | `usageMetadata.thoughtsTokenCount` (reasoning), `candidatesTokenCount` (visible only) | |
| Finish | `STOP` → stop; `MAX_TOKENS` → length; `SAFETY`, `PROHIBITED_CONTENT`, `BLOCKLIST`, `SPII`, `promptFeedback.blockReason` → refusal; others → other | |
| Prices | Gemini 4 Carbon/Argon prices double on 2026-12-01; 3.8/3.6 Flash on 2027-01-01 | budget accordingly |

### 3.4 DeepSeek and xAI (OpenAI-compatible APIs)

- **DeepSeek**: `reasoning_effort` `none` (thinking off), `low`, `high` (default), `max`; it **silently maps**
  `medium` and `xhigh` to `high` and `minimal` to `low` — use only the real levels. The raw reasoning comes back in
  `reasoning_content`: store it as `reasoning`, never send it back. `temperature` has no effect in thinking mode.
  Whether `max_tokens` counts reasoning is undocumented: pilot it.
- **xAI Grok** (grok-4.7): `reasoning.effort` `low`, `medium`, `high` (default), `xhigh`; reasoning cannot be turned
  off; grok-4.5 silently treats `xhigh` as `high`. In the Chat API `max_completion_tokens` caps only the **visible**
  tokens (the opposite of OpenAI). Use `store: false`; xAI may keep encrypted reasoning server-side.
- **Gemini through its OpenAI-compatible endpoint**: `minimal` and `low` collapse on Gemini 4 — use the native API.

**Silent remapping is the main trap**: if two of your levels give identical reasoning-token distributions in the
pilot, the provider probably merged them. Drop the duplicate level and note it in `RUNS.md`.

## 4. Pilot checklist (do not skip)

- [ ] model page re-checked today: id, levels, default effort, max output, prices — noted in the manifest
- [ ] one turn-1 and one turn-2 request body saved; asserted free of reasoning items, signatures and state ids
- [ ] pilot slice (100 core problems) + 200 control situations at every level
- [ ] `exp1/validate.py` OK (fields, T and order match the plan, finish reasons mapped)
- [ ] reasoning (or output) tokens rise with the level; no two levels identical
- [ ] control ≥ 90% at every level; refusals and cut-offs counted
- [ ] cost measured and extrapolated; group OK before the full run
- [ ] hard-tier decision (`00-protocol.md` §4) written in `RUNS.md`
