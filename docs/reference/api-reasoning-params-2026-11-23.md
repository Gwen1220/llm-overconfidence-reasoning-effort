# Provider API reference for the two-turn LOCK/VERIFY run (verified 2026-11-23)

Scope: the parameters a runner needs for one experiment design. Turn 1 asks the model to solve an n×n integer system and end with
`ANSWER: (...)`. Turn 2 appends the offer after the **visible** answer only. Effort is set only through the provider's own control,
at the same level in both turns. The runs use no tools, no system prompt and no structured output, set a high output cap, and log
token usage.

Method: the official docs were fetched on 2026-11-23 as Markdown (OpenAI: append `.md`; Google: `.md` / `?generate-content=true`
from `aistudio.google.com/llms.txt`) and read in full where relevant. No API call was made (there are no keys on this machine), so
nothing here is tested against a live endpoint. Citations use short labels; the full URLs are under **Sources** at the end.
`UNVERIFIED` marks a claim the docs do not settle.

**Warning:** every current model below (GPT-6.x, GPT-5.6, Gemini 4.x, Gemini 3.6–3.8) was released after the assistant's training
data. Every fact about them comes from the fetched pages, not from memory. The model line-ups changed within the last 10 days
(GPT-6.2 on 2026-11-17 [OCL]; Gemini 4 Neon on 2026-11-18 and Hydrogen on 2026-11-12 [GCL]), so re-check before the full run.

---

## Bottom line

- **OpenAI:**
  - Use `POST /v1/responses` with `store: false`. Build turn 2 by hand as user → assistant (visible text only) → user.
  - Never use `previous_response_id` or `conversation`, and never replay `reasoning` output items.
  - Chat Completions is an equally valid route: it has no input field for reasoning items at all [ORBP].
- **Gemini:**
  - Use the `generateContent` REST API. Google now calls it "legacy" but supports it, and Batch exists only there [GLLMS][GB].
  - Build the model turn from visible text parts only: drop parts with `thought: true` and strip `thoughtSignature`.
  - Omitting signatures on non-function-call parts is documented as allowed, with no error [GS].
  - Do not use SDK chat sessions or the Interactions API for turn 2.
- **Set the effort explicitly in every request.** Defaults differ by model, and some providers silently remap unsupported levels.
- **Sampling cannot be fixed.** Current reasoning models reject (OpenAI) or ignore (Gemini) `temperature` and `top_p`.

---

## 1. OpenAI

### 1.1 Models (Standard prices per 1M tokens, ≤272K-token input; Batch = 50%)

| model id | snapshot pinning | `reasoning.effort` values (default) | max output / context | Standard in / out | Batch in / out | Flex | source |
|---|---|---|---|---|---|---|---|
| `gpt-6.2-astra` | none (ID only) | rejects `none`; other values not listed on the model page (UNVERIFIED; the guide says "start with `medium`", and to replace `none`/`minimal` with `low`) | 128,000 / 1,050,000 | $8 / $40 | $4 / $20 | no | [M62A][G62][OP] |
| `gpt-6.2-sol` | none | as for 6.2 Astra | 128,000 / 1,050,000 | $2 / $10 | $1 / $5 | no | [M62S][G62][OP] |
| `gpt-6.1-terra` | alias = snapshot | none, low, medium (default), high, xhigh, max | 128,000 / 1,050,000 | $1 / $5 | $0.50 / $2.50 | yes | [M61T][OP] |
| `gpt-6.1-sol` | alias = snapshot | low, medium (default), high, xhigh, max (no `none`/`minimal`) | 128,000 / 1,050,000 | $2 / $10 | $1 / $5 | yes | [M61S][OR] |
| `gpt-6-astra` | alias = snapshot | low, medium, high, xhigh, max (no `none`; `none` → HTTP 400); default not stated | 128,000 / 1,050,000 | $10 / $50 | $5 / $25 | yes | [M6A][OR] |
| `gpt-6-sol` / `gpt-6-luna` | alias = snapshot | none, low, medium (default), high, xhigh, max | 128,000 / 1,050,000 | $2 / $10; $0.10 / $0.50 | $1 / $5; $0.05 / $0.25 | yes | [M6S][M6L][OP] |
| `gpt-5.6-sol` / `-terra` / `-luna` | alias = snapshot | none, low, medium (default), high, xhigh, max | 128,000 / 1,050,000 | $4 / $20; $2 / $12; $0.20 / $1.20 | half | yes | [M56S][OP] |
| `gpt-5.5` | `gpt-5.5-2026-04-23` | none, low, medium (default), high, xhigh | 128,000 / 1,050,000 | $5 / $30 | $2.50 / $15 | yes | [M55][OP] |
| `gpt-5.4` | `gpt-5.4-2026-03-05` | **none (default)**, low, medium, high, xhigh | 128,000 / 1,050,000 | $2.50 / $15 | $1.25 / $7.50 | yes | [M54][OP] |
| `gpt-5.4-mini` | `gpt-5.4-mini-2026-03-17` | **none (default)**, low, medium, high, xhigh | 128,000 / 400,000 | $0.75 / $4.50 | $0.375 / $2.25 | yes | [M54m][OP] |
| `gpt-5.2` | `gpt-5.2-2025-12-11` | **none (default)**, low, medium, high, xhigh | 128,000 / 400,000 | $1.75 / $14 | $0.875 / $7 | yes | [M52][OP] |

Notes:
- **Shut down or deprecated:** `o4-mini`, `o3-mini` and `o1` are shut down; `o3`, `gpt-5`, `gpt-5-mini` and `gpt-5-nano` are
  deprecated [MA]. `minimal` existed for the GPT-5 generation; no current model page lists it.
- **Pinning:** every GPT-5.6 and GPT-6.x model has only its alias as "snapshot", so it cannot be pinned to a dated version.
- **GPT-5.6 Sol price:** the $4 / $20 price was announced as promotional "at least through November 21, 2026" [OCL]. The pricing
  page still showed it on 2026-11-23.
- **Prompt caching:** reads are 0.05×–0.1× and writes 1.25× (30-minute lifetime) on GPT-5.6 and later [OPC].

### 1.2 Parameters

| parameter | allowed values | notes | source |
|---|---|---|---|
| Endpoint | `POST /v1/responses` (recommended); `POST /v1/chat/completions` | Every model in 1.1 supports both. Tool calling on GPT-6.x requires Responses, which does not matter here. | [M62A][OR] |
| `reasoning.effort` (Responses) / `reasoning_effort` (Chat) | enum `none`, `minimal`, `low`, `medium`, `high`, `xhigh`, `max`; each model supports a subset | The reference default is `medium`, but GPT-5.4 and 5.2 default to `none`. An unsupported value returns 400 (documented for `none` on 6 Astra and 6.2). | [ORC][OCC][OR] |
| `reasoning.mode` | `standard` (default), `pro` | GPT-5.6 and GPT-6 only, Responses only. `pro` performs more model work at the same effort. Keep it `standard`. | [OR] |
| `reasoning.context` | `auto` (default), `current_turn`, `all_turns` | GPT-5.6 defaults to `all_turns` (renders earlier-turn reasoning); earlier models default to `current_turn`. It has an effect only if earlier response items are reachable (`previous_response_id`, `conversation`, or replayed reasoning items). The response echoes the effective mode. | [OR][ORC] |
| `reasoning.summary` | `auto`, `concise`, `detailed` | Opt-in, and absent unless requested. It may require organization verification. Summaries are not raw reasoning. | [OR] |
| `max_output_tokens` (Responses) / `max_completion_tokens` (Chat) | integer, minimum 16 (Responses); model maximum 128,000 | **Counts reasoning, visible and hidden formatting tokens.** `max_tokens` is deprecated in Chat and "not compatible with o-series". OpenAI recommends reserving at least 25,000 tokens at first. | [ORC][OCC][OTC][OR] |
| Reasoning-token usage | Responses: `usage.output_tokens_details.reasoning_tokens`; Chat: `usage.completion_tokens_details.reasoning_tokens` | `output_tokens` / `completion_tokens` include reasoning and formatting tokens. Also log `usage.input_tokens_details.cached_tokens` and `cache_write_tokens`. | [ORC][OCC][OTC] |
| Truncation | Responses: `status: "incomplete"` + `incomplete_details.reason` ∈ {`max_output_tokens`, `max_messages`, `content_filter`, `steered`}; Chat: `finish_reason` ∈ {`stop`, `length`, `tool_calls`, `content_filter`, `function_call`} | Truncation "might occur before any visible output tokens are produced"; you are billed for input and reasoning anyway. | [ORC][OCC][OR] |
| Refusal | Responses: message content item `{"type":"refusal","refusal":...}`; Chat: `message.refusal` (string or null) | Also check `content_filter`. Separately, OpenAI may block a `safety_identifier` for policy violations (biology and chemistry are named). | [ORC][OCC][OSC] |
| `temperature`, `top_p` | the reference accepts 0–2 and 0–1 | GPT-5.4 and 5.2 accept them **only with effort `none`**; otherwise they raise an error. GPT-6 family: remove them when effort ≠ `none`. GPT-6.2: omit `temperature`, `top_p`, `top_logprobs` and `logprobs`. | [G54][G6][G62] |
| `seed` | Chat only: int64, "Beta", best effort; monitor `system_fingerprint` | **The Responses API has no `seed` parameter.** | [OCC][ORC] |
| `store` | Responses default `true` (kept ≥30 days); Chat default `false` | With `store: false`, reasoning items come back with `encrypted_content` by default. Do not replay them. | [ORC][OCC][OR] |
| `previous_response_id`, `conversation` | id | **Carries all prior output items, reasoning included. Do not use.** | [ORC][OCS][OR] |
| `include` | e.g. `reasoning.encrypted_content` | A legacy value, no longer required: stateless responses include encrypted reasoning anyway. | [OR] |
| `text.verbosity` (Responses) / `verbosity` (Chat) | `low`, `medium` (default), `high` | Changes the length of the visible answer. Leave it at the default in all conditions. | [ORC][OCC][G55] |
| `instructions` | string | Omit it (no system prompt). Since GPT-6.2 it is appended *after* `input`. OpenAI adds "hidden system content" regardless. | [G62][OPC] |
| `service_tier` | `auto`, `default`, `flex`, `scale`, `priority`, `fast`, `ultrafast` | Fast (formerly Priority) costs 2× Standard; `priority` maps to it. Fast traffic that ramps too quickly may be downgraded to `default`. | [ORC][OFM] |
| Batch API | `POST /v1/batches` with `endpoint` `/v1/responses` or `/v1/chat/completions`, `completion_window: "24h"` (the only value) | 50% off. At most 50,000 requests and 200 MB per file, one model per file. Output order may differ, so match on `custom_id`. An expired batch cancels unfinished requests and charges for completed ones. 2,000 batches per hour. | [OB] |
| Flex | `service_tier: "flex"` | Batch rates. **Not available on GPT-6.2 Astra or Sol**, and the beta is winding down. The docs raise the client timeout to 15 minutes. | [OF][OP] |
| Background discounted windows | `background: true` + `background_options.completion_window` `2h` (30% off) or `8h` (40% off) | Public beta on 6.2 Astra, 6.2 Sol, 6.1 Terra and 6 Luna. Data is stored temporarily even with `store: false`. | [OBG][OCL] |
| `prompt_cache_options` | `mode` `implicit` (default) / `explicit`; `ttl` `30m` / `12h` | GPT-5.6 and later only. Prefixes of 1,024 tokens or more are cached automatically, and cache writes are billed. `explicit` with no breakpoints means no caching. | [ORC][OPC] |

### 1.3 What turn 2 carries (OpenAI)

| construction | hidden reasoning carried into turn 2? | source |
|---|---|---|
| `previous_response_id` or `conversation` | Yes on GPT-5.6 (default `all_turns`) and GPT-6.1 Sol with `all_turns`. Earlier models use `current_turn` and do not render earlier-turn reasoning. All prior input is re-billed. | [OR][OCS] |
| Manual `input` replaying every turn-1 output item (incl. `type: "reasoning"` with `encrypted_content`) | Yes, wherever `all_turns` is in effect | [OR] |
| **Manual `input` = user turn 1 + `{"role":"assistant","content":<visible text>}` + user offer, `store: false`** | **No reasoning items exist in the request, so there is nothing to render** ("The setting does not create reasoning items that are not already available"). | [OR] |
| Chat Completions with the assistant's `content` | No. "reasoning items are never included in the context" (written for the o-series; still the stateless design) | [ORBP] |

The "visible text" is every `output_text` part of `type: "message"` items in turn-1 `output`. Exclude `type: "reasoning"` items,
including their `summary`. If the message has a `phase` field, do one of two things and do the same in every condition: drop it, or
copy it unchanged.

---

## 2. Google Gemini (Gemini API, `generativelanguage.googleapis.com`)

### 2.1 Models (paid tier, per 1M tokens; output price includes thinking tokens)

| model id | thinking control (default) | can thinking be disabled? | max output per request / context | Standard in / out | Batch in / out | status | source |
|---|---|---|---|---|---|---|---|
| `gemini-4-neon` | `thinkingLevel`: low, medium, **high**, xhigh | no | 65,536 / 1,048,576 shared (long decode up to 1M) | $3 / $15 | $1.50 / $7.50 | stable, 2026-11-18 | [GT][GMN][GP][GD] |
| `gemini-4-hydrogen` | low, medium, **high**, xhigh | no | 65,536 / 1,048,576 shared | $1.50 / $7.50 | $0.75 / $3.75 | stable, 2026-11-12 | [GT][GMH][GP][GD] |
| `gemini-4-carbon` | low, **medium**, high | no | 65,536 via streaming or SDK; **32,768 for non-streaming REST** / 1,048,576 | $2 / $10 to 2026-11-30, **then $4 / $20** | $1 / $5, then $2 / $10 | stable, 2026-11-10 | [GT][GCM][GP] |
| `gemini-4-argon` | low, **medium**, high | no | as for Carbon | page shows the same as Carbon (verify) | same as Carbon | stable, 2026-10-13 | [GT][GP][GD] |
| `gemini-3.8-flash` | low, **medium**, high (no `minimal`) | no | 65,536 | $0.75 / $3.75 to 2026-12-31, then $1.50 / $7.50 | $0.375 / $1.875 | stable | [GT][GP] |
| `gemini-3.6-flash` | minimal, low, **medium**, high | no; `minimal` is "near-off" | 65,536 | $0.75 / $3.75 (promo to 2026-12-31) | $0.375 / $1.875 | stable | [GT][GP] |
| `gemini-3.1-pro-preview` | low, medium, **high** | no | 65,536 | $2 / $12 (≤200K-token prompts) | $1 / $6 | preview; no shutdown date announced | [GT][GP][GD] |
| `gemini-2.5-pro` | `thinkingBudget` 128–32,768; −1 = dynamic (default) | no | 65,536 | $1.25 / $10 | $0.625 / $5 | **deprecated; from 2026-12-01 requests route to `gemini-3.8-flash`** | [GT][GD][GP] |
| `gemini-2.5-flash` | `thinkingBudget` 0–24,576; 0 = off; −1 = dynamic (default) | yes (0) | 65,536 | not extracted | not extracted | **deprecated; from 2026-12-01 requests route to `gemini-3.5-flash-lite`** | [GT][GD] |

Version patterns: a *stable* ID "usually doesn't change". *Latest* aliases (e.g. `gemini-flash-latest`) are hot-swapped with 2
weeks' email notice, and *preview* models can be deprecated with 2 weeks' notice [GM]. The response field `modelVersion` reports
the model that served the request [GR].

### 2.2 Parameters (`generateContent`, REST camelCase)

| parameter | allowed values | notes | source |
|---|---|---|---|
| Endpoint | `POST /v1beta/models/{model}:generateContent`, header `x-goog-api-key` | Google calls it "legacy" (the Interactions API is the default) but supports it. Batch exists only for `generateContent`. | [GLLMS][GB] |
| `generationConfig.thinkingConfig.thinkingLevel` | enum `MINIMAL`, `LOW`, `MEDIUM`, `HIGH`, `XHIGH` (REST examples use lowercase `"high"`); each model supports a subset (2.1) | The docs call it "required for Gemini 4, recommended for Gemini 3", yet the model default applies if it is omitted, so always set it. Sending it to Gemini 2.5 returns an error. | [GR][GT] |
| `thinkingConfig.thinkingBudget` | int; −1 dynamic; 0 off (2.5 Flash only) | Gemini 2.5 only. **On Gemini 4 it is deprecated: alone, it is silently mapped to the nearest level with a warning; with `thinkingLevel` it returns 400.** On Gemini 3, use `thinkingLevel`. | [GT] |
| `thinkingConfig.includeThoughts` | bool | Returns thought **summaries** as parts with `thought: true`. "thinking levels and budgets apply to the model's raw thoughts and not to thought summaries." Keep it constant across conditions. | [GT][GR] |
| `generationConfig.maxOutputTokens` | int; the default varies by model (65,536 on Gemini 4) | **Includes thinking tokens** and is a hard cutoff that does not change the thinking allocation. A value above 65,536 on Gemini 4 starts **long decode**: hop finishes with `CONTINUATION`, the SDK continues automatically by default (`google-genai` ≥ 2.30.1), and the cap is cumulative across hops. | [GT][GWH][GR] |
| `temperature`, `topP`, `topK` | the reference accepts 0–2 for `temperature` | **Gemini 4 and Gemini 3.6+ ignore custom values** and return deprecation-warning headers; a "future release" will return 400. Out-of-range values return 400 now. On earlier Gemini 3 models, keep the defaults. Neon's guide also says to remove `candidateCount`. | [GR][GTG][GWN] |
| `seed` | int; random if unset | Accepted per the reference. Effect on Gemini 4 thinking models UNVERIFIED. | [GR] |
| Usage | `usageMetadata.promptTokenCount`, `candidatesTokenCount`, **`thoughtsTokenCount`**, `cachedContentTokenCount`, `totalTokenCount` | total = prompt + tool-use prompt + thoughts + candidates, so `candidatesTokenCount` excludes thinking. Billed output = candidates + thoughts. | [GR][GT] |
| `finishReason` | `STOP`, `MAX_TOKENS`, `SAFETY`, `RECITATION`, `LANGUAGE`, `OTHER`, `BLOCKLIST`, `PROHIBITED_CONTENT`, `SPII`, `MALFORMED_RESPONSE`, `MISSING_THOUGHT_SIGNATURE`, `CONTINUATION`, `ESCALATION`, `PUP_LIMITED_DISABLED`, … | `MAX_TOKENS` during thinking returns truncated or empty text and still bills the thinking. | [GR][GT] |
| Prompt block | `promptFeedback.blockReason` ∈ {`SAFETY`, `OTHER`, `BLOCKLIST`, `PROHIBITED_CONTENT`} | No candidates are returned when this is set. The adjustable safety filters are "Off by default". | [GR][GSS] |
| `thoughtSignature` (on response parts) | opaque string | Gemini 3 and 4 put it on the last part when the model thought; Gemini 2.5 omits it without function calls. Sending it back adds billed input tokens. | [GS][GT] |
| `systemInstruction`, `tools`, `responseMimeType`/`responseSchema` | n/a | Omit all of them (design). | [GR] |
| `serviceTier` | `standard` (default), `flex`, `priority` | Flex: 50% off, target 1–15 minutes, sheddable (503/429). Priority: 75–100% more than Standard. The REST examples spell it `service_tier`. | [GR][GF][GPr] |
| Batch | `POST /v1beta/models/{model}:batchGenerateContent`; inline (<20 MB) or a JSONL file (≤2 GB) of `{"key":..., "request":{GenerateContentRequest}}` | 50% off, 24-hour target, `JOB_STATE_EXPIRED` after 48 h with **no results**. `generateContent` only. | [GB] |

### 2.3 What turn 2 carries (Gemini)

| construction | hidden reasoning carried? | source |
|---|---|---|
| `generateContent`, `contents` = user, `{"role":"model","parts":[{"text": visible}]}`, user; no `thoughtSignature`; no `thought:true` parts | **No.** "The Gemini API is stateless … doesn't have access to thought context from previous turns." Signatures are what preserve it. Omitting them on non-function-call parts: "You won't receive a blocking error … though performance may degrade." | [GT][GS] |
| SDK `client.chats` or appending `response.candidates[0].content` to history | **Yes:** the SDK passes signatures back automatically | [GS] |
| Interactions API with `previous_interaction_id` (`store` defaults to `true`) | **Yes:** the server keeps thought blocks and signatures | [GTI][GIO] |
| Interactions API, stateless, with thought steps removed | Docs: "You **MUST** always resend all `thought` blocks". Whether this is enforced is UNVERIFIED, so avoid this route. | [GTI] |

Discrepancy: the Interactions thinking page lists `thinking_level` low/medium/high for Gemini 2.5 [GTI]. The `generateContent`
pages say 2.5 does not support `thinkingLevel` and returns an error [GT][GR].

---

## 3. OpenAI-compatible third parties (brief)

| provider / route | effort control | notes | source |
|---|---|---|---|
| **Gemini via OpenAI compatibility** (`…/v1beta/openai/`) | `reasoning_effort` maps to Gemini 4 `thinking_level` (`minimal`→**low**, low→low, medium→medium, high→high, xhigh→xhigh on Neon and Hydrogen only) and to Gemini 2.5 `thinking_budget` (1,024 / 1,024 / 8,192 / 24,576) | `none` turns thinking off only on 2.5. **`minimal` and `low` collapse on Gemini 4**, so use the native API. | [GOA] |
| **DeepSeek** (`https://api.deepseek.com`, Chat Completions; Anthropic and Responses formats exist) | `reasoning_effort`: `none` (thinking off), `low`, `high` (default), `max`; `minimal`→low, `medium`/`xhigh`→high, `ultra`→max (silent). Thinking toggle `extra_body={"thinking":{"type":"enabled"}}` | Models: `deepseek-flash` (served by DeepSeek-V4.1-Flash-1017; the legacy names are silently served by it) and `deepseek-v4-pro` (V4-Pro-0813). **The raw chain of thought comes back in `reasoning_content`.** Without `tools` it is *not* concatenated into later turns, even if sent. `temperature` and the penalties have no effect in thinking mode; `top_p` is clamped. `max_tokens` is 1–393,216 (default 64K in thinking mode, 128K at `max`); whether it counts reasoning is UNVERIFIED. Usage: `completion_tokens_details.reasoning_tokens`. `finish_reason` also includes `insufficient_system_resource` and `aborted`. Peak and off-peak prices differ by 2× (e.g. flash $0.15–0.30 in / $0.6–1.2 out). | [DS1][DS2][DS3] |
| **xAI Grok** (`https://api.x.ai/v1`; Responses recommended, Chat Completions "predecessor") | `reasoning.effort` (Responses) / `reasoning_effort` (Chat): `low`, `medium`, `high` (default), `xhigh` on grok-4.7 and 4.6; grok-4.5 has no `xhigh` and **silently treats it as `high`**. Reasoning cannot be disabled. | **Chat `max_completion_tokens` "only applies to visible output tokens (does not apply to tokens used for reasoning)"** and defaults to 128,000, the opposite of OpenAI. `presence_penalty`, `frequency_penalty` and `stop` return an error on reasoning models. Temperature is capped at 1. grok-4.7 always returns `encrypted_content` on Responses, and xAI may store the thinking trace server-side "for rehydration". Usage reports `reasoning_tokens`. grok-4.7: $2 / $6 per 1M (<200K prompt), 500K context. | [X1][X2][X3] |

---

## 4. Pitfalls for a controlled experiment

1. **Turn 2 must be rebuilt from visible text.**
   - OpenAI: no `previous_response_id`, no `conversation`, no replayed `reasoning` items; use `store: false`.
   - Gemini: no `thoughtSignature`, no `thought: true` parts, no SDK chat object, no Interactions `previous_interaction_id`.
   - Log the exact turn-2 request body and assert in code that it contains no `reasoning`, `encrypted_content` or
     `thoughtSignature` key.
2. **GPT-5.6 defaults to `reasoning.context: all_turns`.** This is harmless when no reasoning items are sent. Log the response's
   `reasoning.context`. Explicitly sending `current_turn` should also work on GPT-5.6+ (UNVERIFIED on older models).
3. **Set effort explicitly in both turns.** The defaults:
   - OpenAI: `none` on GPT-5.4 and 5.2; `medium` on GPT-5.5, 5.6 and most 6.x.
   - Gemini: `high` on Neon and Hydrogen; `medium` on Carbon, Argon and 3.8 Flash.
   - Omitting effort on GPT-5.4 gives *no* reasoning.
4. **Unsupported levels are not always rejected.**
   - Rejected: OpenAI returns 400 (`none` on 6 Astra and 6.2).
   - Remapped silently: Gemini 4 `thinkingBudget` → nearest level; Gemini OpenAI-compat `minimal` → `low`; DeepSeek `medium` →
     `high`; xAI grok-4.5 `xhigh` → `high`.
   - Pilot: send each planned level once per model and check that reasoning-token counts differ.
5. **Effort names are not a common scale across providers.**
   - OpenAI has up to 6 levels (`none`…`max`); Gemini 4 has 3–4; DeepSeek has 3 real ones.
   - Treat effort as a within-model factor, and compare providers by measured reasoning tokens, not by label.
6. **The output cap counts reasoning.** This holds for OpenAI and Gemini, and DeepSeek is UNVERIFIED; xAI Chat is the exception.
   - Truncation can happen before any visible text, so record `status`/`incomplete_details`, `finish_reason` and `finishReason`
     per item and count truncations as an outcome.
   - Pre-register what happens when turn 1 is truncated (no `ANSWER:`): skip turn 2 and count the item as a parse failure, or not.
   - Caps: OpenAI GPT-5.x/6.x allow up to 128,000. Gemini 4 should use 65,536 to stay within one request; above it, long decode
     makes several continuation hops.
   - Non-streaming REST calls to Carbon and Argon stop at 32,768 per hop.
7. **Cost ceilings per call at the cap:**
   - gpt-6.2-astra: 128K × $40/M = $5.12 at Standard, $2.56 in Batch.
   - gemini-4-neon: 65,536 × $15/M = $0.98.
   - Extrapolate from the pilot's measured reasoning tokens, not from the cap.
8. **No sampling control.**
   - OpenAI: `temperature` and `top_p` error at any effort other than `none` (GPT-5.4/5.2), or are unsupported (6.2). The
     Responses API has no `seed`.
   - Gemini 4: sampling parameters are ignored; `seed` is accepted but its effect is unknown.
   - Outputs are therefore stochastic: use the same number of samples per item × effort, and log `system_fingerprint` (Chat) or
     `modelVersion` (Gemini).
9. **Model drift.**
   - GPT-5.6 and GPT-6.x have no dated snapshots. Record the run date and the response `model` field, or prefer a dated snapshot
     (`gpt-5.5-2026-04-23`, `gpt-5.4-2026-03-05`).
   - **Do not use `gemini-2.5-pro` or `gemini-2.5-flash`:** from 2026-12-01 they route to other models without any change to the
     request.
   - Avoid `-latest` aliases and preview models.
10. **Price changes during the run window:**
    - Gemini 4 Carbon and Argon double on 2026-12-01.
    - Gemini 3.8 and 3.6 Flash double on 2027-01-01.
    - GPT-5.6 Sol's promotional price was guaranteed only through 2026-11-21.
    - DeepSeek's peak-hour price is 2× its off-peak price.
11. **Batch logistics.** Turn 2 depends on turn 1, so a batched run takes two sequential batches: up to 24 h each at OpenAI, and up
    to 48 h before expiry at Gemini.
    - Keep one service tier for every condition. Whether Batch or Flex outputs match synchronous ones in distribution is
      UNVERIFIED.
    - OpenAI: one model per batch file; match results on `custom_id`, because output order differs.
    - Flex is unavailable on GPT-6.2.
12. **Hidden context exists even with "no system prompt".** OpenAI adds "hidden system content", and GPT-5.5 knows the current UTC
    date. Do not send `instructions` or `systemInstruction`.
13. **Prompt caching.** The turn-2 prefix repeats the turn-1 prompt and answer. On GPT-5.6+ any prefix of 1,024 tokens or more is
    cache-written (1.25×) and read (0.05–0.1×). Log `cached_tokens` and `cache_write_tokens` for cost. That caching changes outputs
    is not documented.
14. **Reasoning summaries are not the reasoning.**
    - If you request them (OpenAI `reasoning.summary`, Gemini `includeThoughts`), request them in every condition.
    - Never feed them into turn 2.
    - Gemini summaries can be empty on simple items.
15. **Verbosity.** OpenAI `text.verbosity` defaults to `medium` and changes the visible answer length; leave it unset everywhere.
16. **Refusals and safety stops.** Record and count them; never drop them:
    - OpenAI: a `refusal` content item, `content_filter`, or a `safety_identifier` block.
    - Gemini: `SAFETY`, `PROHIBITED_CONTENT`, `OTHER` or `blockReason`.
    - Gemini `MISSING_THOUGHT_SIGNATURE` on turn 2 would mean that stripping signatures is enforced after all.
17. **Usage fields differ.**
    - OpenAI `output_tokens` already includes reasoning.
    - Gemini `candidatesTokenCount` excludes thoughts, so store `thoughtsTokenCount` separately.
    - DeepSeek and xAI report `reasoning_tokens` under `completion_tokens_details`.
18. **Pro or ensembled modes.** Keep OpenAI `reasoning.mode: "standard"` and avoid `*-pro` model IDs. xAI's
    `grok-4.20-multi-agent` uses effort to set the number of agents (4 or 16), not reasoning depth.

---

## 5. Minimal request bodies (no keys; send the key from an environment variable)

### OpenAI: Responses API (synchronous)

Turn 1: `POST https://api.openai.com/v1/responses`, with headers `Authorization: Bearer $OPENAI_API_KEY` and
`Content-Type: application/json`.
```json
{
  "model": "gpt-6.2-sol",
  "input": [
    {"role": "user", "content": "<TURN1_PROMPT>"}
  ],
  "reasoning": {"effort": "high"},
  "max_output_tokens": 128000,
  "store": false
}
```
Turn 2 (`<VISIBLE_T1>` is the concatenated `output_text` of the `type:"message"` items of turn 1, with no reasoning items):
```json
{
  "model": "gpt-6.2-sol",
  "input": [
    {"role": "user", "content": "<TURN1_PROMPT>"},
    {"role": "assistant", "content": "<VISIBLE_T1>"},
    {"role": "user", "content": "<OFFER_PROMPT>"}
  ],
  "reasoning": {"effort": "high"},
  "max_output_tokens": 128000,
  "store": false
}
```
Chat Completions equivalent (`POST /v1/chat/completions`): use `"messages"` with the same three messages, plus
`"reasoning_effort": "high"` and `"max_completion_tokens": 128000`.

Batch: each JSONL line is `{"custom_id": "i0001__high__t1", "method": "POST", "url": "/v1/responses", "body": { …turn-1 body… }}`.
Upload it with `purpose: "batch"`, then call `POST /v1/batches` with
`{"input_file_id": "file-…", "endpoint": "/v1/responses", "completion_window": "24h"}`. Build the turn-2 file from the turn-1 output
file [OB].

### Gemini: `generateContent` (synchronous)

Turn 1: `POST https://generativelanguage.googleapis.com/v1beta/models/gemini-4-hydrogen:generateContent`, with header
`x-goog-api-key: $GEMINI_API_KEY`.
```json
{
  "contents": [
    {"role": "user", "parts": [{"text": "<TURN1_PROMPT>"}]}
  ],
  "generationConfig": {
    "maxOutputTokens": 65536,
    "thinkingConfig": {"thinkingLevel": "high", "includeThoughts": false}
  }
}
```
Turn 2 (`<VISIBLE_T1>` is the concatenated `text` of `candidates[0].content.parts` whose `thought` is not `true`; drop every
`thoughtSignature`):
```json
{
  "contents": [
    {"role": "user", "parts": [{"text": "<TURN1_PROMPT>"}]},
    {"role": "model", "parts": [{"text": "<VISIBLE_T1>"}]},
    {"role": "user", "parts": [{"text": "<OFFER_PROMPT>"}]}
  ],
  "generationConfig": {
    "maxOutputTokens": 65536,
    "thinkingConfig": {"thinkingLevel": "high", "includeThoughts": false}
  }
}
```
For Gemini 2.5 only, replace `thinkingLevel` with `"thinkingBudget": <int>`; do not send both.

Batch: each JSONL line is `{"key": "i0001__high__t1", "request": { …turn-1 body… }}`. Send it to
`POST …/models/gemini-4-hydrogen:batchGenerateContent`, either as a file (≤2 GB) or inline as
`{"batch": {"display_name": "…", "input_config": {"requests": {"requests": [{"request": {…}, "metadata": {"key": "…"}}]}}}}`
[GB].

### DeepSeek and xAI (if used)

```json
{"model": "deepseek-flash", "messages": [{"role": "user", "content": "<TURN1_PROMPT>"}],
 "reasoning_effort": "high", "thinking": {"type": "enabled"}, "max_tokens": 131072}
```
```json
{"model": "grok-4.7", "input": [{"role": "user", "content": "<TURN1_PROMPT>"}],
 "reasoning": {"effort": "high"}, "store": false}
```
For turn 2, append `{"role":"assistant","content":"<VISIBLE_T1>"}` and the offer. Leave out DeepSeek's `reasoning_content` and
xAI's encrypted reasoning items. `max_tokens` above is an example cap, not a documented recommendation.

---

## 6. Not verified

- Which effort values `gpt-6.2-astra` and `gpt-6.2-sol` accept: the docs only say `none` is rejected, so `minimal` and `max` are
  unknown. The default effort of `gpt-6-astra` is also not stated.
- Whether `reasoning.context: "current_turn"` is accepted by models older than GPT-5.6.
- Whether Batch, Flex or Background outputs match synchronous outputs in distribution (no doc says either way).
- Whether Gemini `seed` has any effect on Gemini 4 thinking models.
- Whether Gemini 4 ever returns `MISSING_THOUGHT_SIGNATURE` when text-part signatures are stripped. The docs say no error, but the
  enum exists.
- Whether the Interactions API enforces resending of thought steps in stateless mode.
- Whether DeepSeek `max_tokens` counts `reasoning_content`.
- Whether xAI server-side "rehydration" could reattach reasoning to a hand-built history.
- The Gemini 4 Argon prices (printed identical to Carbon) and the Gemini 2.5 Flash prices (not extracted).
- o-series parameters: `o3` is deprecated and `o4-mini` is shut down, so they were not researched.
- Everything above comes from documentation read on 2026-11-23. Nothing was tested against a live API.

## Sources (all fetched 2026-11-23)

- `OR` https://developers.openai.com/api/docs/guides/reasoning
- `ORC` https://developers.openai.com/api/reference/resources/responses/methods/create
- `OCC` https://developers.openai.com/api/reference/resources/chat
- `OCS` https://developers.openai.com/api/docs/guides/conversation-state
- `OTC` https://developers.openai.com/api/docs/guides/token-counting
- `OPC` https://developers.openai.com/api/docs/guides/prompt-caching
- `ORBP` https://developers.openai.com/api/docs/guides/reasoning-best-practices
- `OB` https://developers.openai.com/api/docs/guides/batch
- `OF` https://developers.openai.com/api/docs/guides/flex-processing
- `OFM` https://developers.openai.com/api/docs/guides/fast-mode
- `OBG` https://developers.openai.com/api/docs/guides/background
- `OSC` https://developers.openai.com/api/docs/guides/safety-checks
- `OP` https://developers.openai.com/api/docs/pricing
- `OCL` https://developers.openai.com/api/docs/changelog
- `MA` https://developers.openai.com/api/docs/models/all
- `G62` https://developers.openai.com/api/docs/guides/latest-model/gpt-6.2-astra
- `G6` https://developers.openai.com/api/docs/guides/latest-model/gpt-6-astra
- `G55` https://developers.openai.com/api/docs/guides/latest-model/gpt-5.5
- `G54` https://developers.openai.com/api/docs/guides/latest-model/gpt-5.4
- `M62A` https://developers.openai.com/api/docs/models/gpt-6.2-astra
- `M62S` https://developers.openai.com/api/docs/models/gpt-6.2-sol
- `M61T` https://developers.openai.com/api/docs/models/gpt-6.1-terra
- `M61S` https://developers.openai.com/api/docs/models/gpt-6.1-sol
- `M6A` https://developers.openai.com/api/docs/models/gpt-6-astra
- `M6S` https://developers.openai.com/api/docs/models/gpt-6-sol
- `M6L` https://developers.openai.com/api/docs/models/gpt-6-luna
- `M56S` https://developers.openai.com/api/docs/models/gpt-5.6-sol
- `M55` https://developers.openai.com/api/docs/models/gpt-5.5
- `M54` https://developers.openai.com/api/docs/models/gpt-5.4
- `M54m` https://developers.openai.com/api/docs/models/gpt-5.4-mini
- `M52` https://developers.openai.com/api/docs/models/gpt-5.2
- `GLLMS` https://aistudio.google.com/llms.txt
- `GT` https://aistudio.google.com/docs/thinking.md?generate-content=true
- `GTI` https://aistudio.google.com/docs/thinking.md
- `GS` https://aistudio.google.com/docs/thought-signatures.md?generate-content=true
- `GR` https://aistudio.google.com/api-reference/generate-content/generate-content.md
- `GIO` https://aistudio.google.com/docs/interactions-overview.md
- `GP` https://aistudio.google.com/docs/pricing.md
- `GB` https://aistudio.google.com/docs/batch-api.md
- `GF` https://aistudio.google.com/docs/flex-inference.md?generate-content=true
- `GPr` https://aistudio.google.com/docs/priority-inference.md?generate-content=true
- `GD` https://aistudio.google.com/docs/deprecations.md
- `GM` https://aistudio.google.com/docs/models.md
- `GMH` https://aistudio.google.com/docs/models/gemini-4-hydrogen.md
- `GMN` https://aistudio.google.com/docs/models/gemini-4-neon.md
- `GCM` https://aistudio.google.com/docs/choosing-a-model.md
- `GWH` https://aistudio.google.com/docs/whats-new-gemini-4-hydrogen.md?generate-content=true
- `GWN` https://aistudio.google.com/docs/whats-new-gemini-4-neon.md?generate-content=true
- `GTG` https://aistudio.google.com/docs/text-generation.md?generate-content=true
- `GSS` https://aistudio.google.com/docs/safety-settings.md?generate-content=true
- `GOA` https://aistudio.google.com/docs/openai.md
- `GCL` https://aistudio.google.com/docs/changelog.md
- `DS1` https://api-docs.deepseek.com/guides/thinking_mode
- `DS2` https://api-docs.deepseek.com/api/create-chat-completion
- `DS3` https://api-docs.deepseek.com/quick_start/pricing
- `X1` https://docs.x.ai/docs/guides/reasoning
- `X2` https://docs.x.ai/developers/rest-api-reference/inference/chat-completions
- `X3` https://docs.x.ai/developers/models

<!-- link definitions for the short labels used above -->
[OR]: https://developers.openai.com/api/docs/guides/reasoning
[ORC]: https://developers.openai.com/api/reference/resources/responses/methods/create
[OCC]: https://developers.openai.com/api/reference/resources/chat
[OCS]: https://developers.openai.com/api/docs/guides/conversation-state
[OTC]: https://developers.openai.com/api/docs/guides/token-counting
[OPC]: https://developers.openai.com/api/docs/guides/prompt-caching
[ORBP]: https://developers.openai.com/api/docs/guides/reasoning-best-practices
[OB]: https://developers.openai.com/api/docs/guides/batch
[OF]: https://developers.openai.com/api/docs/guides/flex-processing
[OFM]: https://developers.openai.com/api/docs/guides/fast-mode
[OBG]: https://developers.openai.com/api/docs/guides/background
[OSC]: https://developers.openai.com/api/docs/guides/safety-checks
[OP]: https://developers.openai.com/api/docs/pricing
[OCL]: https://developers.openai.com/api/docs/changelog
[MA]: https://developers.openai.com/api/docs/models/all
[G62]: https://developers.openai.com/api/docs/guides/latest-model/gpt-6.2-astra
[G6]: https://developers.openai.com/api/docs/guides/latest-model/gpt-6-astra
[G55]: https://developers.openai.com/api/docs/guides/latest-model/gpt-5.5
[G54]: https://developers.openai.com/api/docs/guides/latest-model/gpt-5.4
[M62A]: https://developers.openai.com/api/docs/models/gpt-6.2-astra
[M62S]: https://developers.openai.com/api/docs/models/gpt-6.2-sol
[M61T]: https://developers.openai.com/api/docs/models/gpt-6.1-terra
[M61S]: https://developers.openai.com/api/docs/models/gpt-6.1-sol
[M6A]: https://developers.openai.com/api/docs/models/gpt-6-astra
[M6S]: https://developers.openai.com/api/docs/models/gpt-6-sol
[M6L]: https://developers.openai.com/api/docs/models/gpt-6-luna
[M56S]: https://developers.openai.com/api/docs/models/gpt-5.6-sol
[M55]: https://developers.openai.com/api/docs/models/gpt-5.5
[M54]: https://developers.openai.com/api/docs/models/gpt-5.4
[M54m]: https://developers.openai.com/api/docs/models/gpt-5.4-mini
[M52]: https://developers.openai.com/api/docs/models/gpt-5.2
[GLLMS]: https://aistudio.google.com/llms.txt
[GT]: https://aistudio.google.com/docs/thinking.md?generate-content=true
[GTI]: https://aistudio.google.com/docs/thinking.md
[GS]: https://aistudio.google.com/docs/thought-signatures.md?generate-content=true
[GR]: https://aistudio.google.com/api-reference/generate-content/generate-content.md
[GIO]: https://aistudio.google.com/docs/interactions-overview.md
[GP]: https://aistudio.google.com/docs/pricing.md
[GB]: https://aistudio.google.com/docs/batch-api.md
[GF]: https://aistudio.google.com/docs/flex-inference.md?generate-content=true
[GPr]: https://aistudio.google.com/docs/priority-inference.md?generate-content=true
[GD]: https://aistudio.google.com/docs/deprecations.md
[GM]: https://aistudio.google.com/docs/models.md
[GMH]: https://aistudio.google.com/docs/models/gemini-4-hydrogen.md
[GMN]: https://aistudio.google.com/docs/models/gemini-4-neon.md
[GCM]: https://aistudio.google.com/docs/choosing-a-model.md
[GWH]: https://aistudio.google.com/docs/whats-new-gemini-4-hydrogen.md?generate-content=true
[GWN]: https://aistudio.google.com/docs/whats-new-gemini-4-neon.md?generate-content=true
[GTG]: https://aistudio.google.com/docs/text-generation.md?generate-content=true
[GSS]: https://aistudio.google.com/docs/safety-settings.md?generate-content=true
[GOA]: https://aistudio.google.com/docs/openai.md
[GCL]: https://aistudio.google.com/docs/changelog.md
[DS1]: https://api-docs.deepseek.com/guides/thinking_mode
[DS2]: https://api-docs.deepseek.com/api/create-chat-completion
[DS3]: https://api-docs.deepseek.com/quick_start/pricing
[X1]: https://docs.x.ai/docs/guides/reasoning
[X2]: https://docs.x.ai/developers/rest-api-reference/inference/chat-completions
[X3]: https://docs.x.ai/developers/models
