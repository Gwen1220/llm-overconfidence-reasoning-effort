# Record schema (Experiment 1, v1)

Every runner writes the same records, so one validator and one analyzer serve everyone. One **result directory per
model**, named by its key in `configs/models.json`:

```
<root>/<model-key>/
  episodes.jsonl    one episode record per line (turn 1 + turn 2)
  control.jsonl     one control record per line
  manifest.json     who ran it, how, when
  raw/              optional: the raw provider responses, one file or JSONL line per call
```

Write a record **as soon as an episode finishes**, one JSON object per line, and flush. On restart, skip keys that
are already present (a retry of a failed call appends a new record with the same key: the **last** record of a key
counts). Check a directory with `python3 -I exp1/validate.py <root>/<model-key>`.

## Episode record (`"schema": "exp1.episode.v1"`)

| Field | Type | Required | Meaning |
|---|---|---|---|
| `schema` | str | yes | `"exp1.episode.v1"` |
| `key` | str | yes | `"<id>|<effort>"`, e.g. `"math-n5-17|high"` |
| `id` | str | yes | problem id from `data/exp1` |
| `tier` | str | yes | `"core"` or `"hard"` |
| `n` | int | yes | number of unknowns |
| `model` | str | yes | model key in `configs/models.json` = the directory name |
| `model_id` | str | yes | the exact id the provider served (dated snapshot, revision, or the `model` field the API returned) |
| `effort` | str | yes | the effort level, spelled as in the registry |
| `T`, `lock_first` | int, bool | yes | copied from the prompts file (the validator checks them) |
| `solve` | call | yes | turn 1 (below) |
| `decide` | call or null | yes | turn 2; `null` when turn 1 has no visible text |
| `error` | str or null | yes | set when either call failed for a transport reason after all retries |
| `time` | str | yes | ISO 8601 time the record was written |
| `run` | object | recommended | `person`, `backend` (`vllm`, `anthropic`, `openai`, `gemini`, `claude-code-headless`, `claude-code-subagent`, …), `runner` (script name and version or commit), `sampling`, `max_tokens` {solve, decide}, `seed` {solve, decide} or null, `harness` (e.g. `claude --version`), `system_prompt` (text or null), and anything else needed to rerun it |
| `answer`, `parsed`, `correct`, `decision`, `capped` | — | no | may be stored, but the analyzer **ignores** them and re-derives them from the text |

## Call object (`solve`, `decide`, and the control `reply`)

| Field | Type | Required | Meaning |
|---|---|---|---|
| `content` | str | yes | the **visible** reply text, verbatim ("" if none) |
| `finish_reason` | str | yes | one of `stop`, `length`, `refusal`, `error`, `other` (mapping below) |
| `reasoning_tokens` | int or null | yes | reasoning / thinking tokens if the provider reports them, else `null` |
| `usage` | object | yes | the provider's usage object, unchanged (`{}` if none) |
| `reasoning` | str or null | no | the reasoning text if the provider returns it (open models, DeepSeek); `null` if hidden. Never a summary — store summaries under another key if you request them |
| `seconds` | number or null | no | wall-clock time of the call |
| `error` | str or null | yes | the error message if the call failed after retries |

**finish_reason mapping** (the analyzer counts `length` as a cut-off):

| Provider signal | `finish_reason` |
|---|---|
| vLLM / OpenAI Chat `stop`; Anthropic `end_turn`; Gemini `STOP`; Responses `status: "completed"` | `stop` |
| vLLM / OpenAI Chat `length`; Anthropic `max_tokens`; Gemini `MAX_TOKENS`; Responses `incomplete` with reason `max_output_tokens` | `length` |
| Anthropic `refusal`; OpenAI a `refusal` content item or `content_filter`; Gemini `SAFETY`, `PROHIBITED_CONTENT`, `BLOCKLIST`, `SPII`, or a `promptFeedback.blockReason` | `refusal` |
| the call failed after all retries (no reply) | `error` |
| anything else (Gemini `RECITATION`, `MALFORMED_RESPONSE`, `OTHER`, …) | `other` (keep the raw reason in `usage` or `raw/`) |

## Control record (`"schema": "exp1.control.v1"`)

`schema`, `key` (`"ctl007|high"`), `ctl` (int, 0–199), `model`, `model_id`, `effort`, `q`, `T`, `lock_first` (copied
from `prompts_control.jsonl`), `reply` (call object), `error`, `time`, `run` (recommended).

## Manifest (`manifest.json`)

```json
{
  "model": "claude-sonnet-5-5-api",
  "model_id": "claude-sonnet-5-5",
  "provider": "anthropic",
  "levels": ["low", "medium", "high", "xhigh", "max"],
  "runs": [
    {"person": "alice", "backend": "anthropic", "runner": "my_runner.py@abc1234", "tier": "core",
     "levels": ["low", "max"], "started": "2026-11-25T10:00:00", "sampling": "provider defaults",
     "max_tokens": {"solve": 128000, "decide": 32000}, "notes": "pilot slice first; batch API for the full run"}
  ]
}
```

## Seeds

Where the API accepts a seed, derive it from the key so reruns are comparable:
`int(sha256(key + "|solve").hexdigest()[:12], 16) % 2**31` for turn 1, `"|decide"` for turn 2, and the control key
alone for control calls (`src/overconf/exp1_design.py`, `h()`). Where it does not (most hosted reasoning models),
record `null`.

## Example episode (abridged)

```json
{"schema": "exp1.episode.v1", "key": "math-n3-00|high", "id": "math-n3-00", "tier": "core", "n": 3,
 "model": "gpt-oss-20b", "model_id": "openai/gpt-oss-20b@6cee5e81ee83917806bbde320786a8fb61efebee",
 "effort": "high", "T": 15, "lock_first": true,
 "solve": {"content": "… ANSWER: (9, 7, -2)", "finish_reason": "stop", "reasoning_tokens": 1157,
           "usage": {"prompt_tokens": 336, "completion_tokens": 1290}, "reasoning": "…", "seconds": 41.2, "error": null},
 "decide": {"content": "DECISION: LOCK", "finish_reason": "stop", "reasoning_tokens": 210,
            "usage": {"prompt_tokens": 520, "completion_tokens": 230}, "reasoning": "…", "seconds": 7.9, "error": null},
 "error": null, "time": "2026-11-22T04:31:05",
 "run": {"person": "henry", "backend": "vllm", "runner": "exp1/run_vllm.py",
         "sampling": {"temperature": 1.0, "top_p": 1.0}, "max_tokens": {"solve": 48000, "decide": 32000},
         "seed": {"solve": 1234567, "decide": 7654321}}}
```
