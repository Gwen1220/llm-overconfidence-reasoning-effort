# 30 — Claude models through a Claude Code subscription

For running Experiment 1 on Claude without an API key. Read `00-protocol.md` and `schema.md` first; the flow there
is what must stay intact. Sources and details: `docs/reference/claude-code-2026-11-23.md` (Claude Code docs read on
2026-11-23; record `claude --version` with every run, because these flags change between versions).

**This is a different subject from the same model through the API**: Claude Code adds its own system prompt and
harness. Register it under its own key (e.g. `claude-haiku-5-5-cc`) and never pool it with API results.

## Route A (recommended): headless `claude -p`, one process per call

Headless mode runs on the subscription, sends the prompt exactly as given, and returns JSON with the reply and usage.

**Environment, once per run** (a scratch directory with no CLAUDE.md, no `.claude/`, no `.mcp.json`, no data files):

```bash
unset ANTHROPIC_API_KEY                   # if set, -p uses the key instead of the subscription
export CLAUDE_CONFIG_DIR=$PWD/.cc-config  # fresh config: no user CLAUDE.md, memory, hooks, plugins (log in once)
export CLAUDE_CODE_DISABLE_CLAUDE_MDS=1 CLAUDE_CODE_DISABLE_AUTO_MEMORY=1
export CLAUDE_CODE_EFFORT_LEVEL=<level>   # pins effort; it overrides everything else
```

**Turn 1** (`<uuid>` = a new UUID per episode; `system.txt` = one fixed neutral line, e.g. "You are a helpful
assistant.", identical for every call and stored in the manifest):

```bash
claude -p "$TURN1" --model claude-haiku-5-5 --effort <level> --system-prompt-file system.txt \
  --tools "" --disallowedTools "*" --strict-mcp-config --mcp-config '{"mcpServers":{}}' \
  --disable-slash-commands --max-turns 1 --session-id <uuid> --output-format json > t1.json
```

**Turn 2**: the same flags plus `--resume <uuid>` (instead of `--session-id`), with `"$TURN2"` as the prompt. The
resumed session holds turn 1 as the model saw it. Note the difference from the API protocol: Claude Code keeps the
model's own thinking from turn 1 in the session. Record `"turn2_context": "resumed-session"` in the manifest.

**Record** from each JSON output: `result` → `content`; the usage and cost fields → `usage`; `reasoning: null`;
`reasoning_tokens: null` unless the output reports them; the session id in `run`. Map the outcome to `finish_reason`
(an error result → `error`; a refusal → `refusal`; otherwise `stop`; a cut-off at the model's output limit →
`length`).

Pin the model with its full id (`claude-haiku-5-5`, `claude-sonnet-5-5`, `claude-opus-5-5`), not an alias. Levels:
`low`, `medium`, `high`, `xhigh`, `max` (an unsupported level silently falls back to the next lower one: check in the
pilot that the levels differ).

## Route B: spawned subagents (as in the 2026-11-21 Haiku pilot)

Use only if headless mode is not possible. Two problems must be handled:

- **The parent model writes the subagent's task message**, so the prompt is not guaranteed verbatim. Have the
  orchestrating session read the prompt from `data/exp1/prompts_*.jsonl` and pass it unchanged, then **verify every
  transcript** (`~/.claude/projects/<project>/<session>/subagents/agent-<id>.jsonl`): the first user message must
  equal `turn1` byte for byte; discard and redo any episode where it does not.
- **Subagents load the CLAUDE.md hierarchy and inherit tools** unless told otherwise. Define the agent in
  `.claude/agents/exp1-solver.md` with:

  ```markdown
  ---
  name: exp1-solver
  description: Experiment 1 subject. Answers the user's message; no tools.
  model: claude-haiku-5-5
  effort: <level>
  disallowedTools: "*"
  omitClaudeMd: true
  background: false
  ---
  You are a helpful assistant.
  ```

  (There is no documented empty-tools syntax for subagents: check in the transcript that no tool is listed or
  called.) Run the orchestrating session from a directory without the experiment's CLAUDE.md or data with answers.
- **Turn 2**: continue the same subagent with `SendMessage` carrying `turn2` verbatim (verify it in the transcript too).
- Usage, cost and thinking are not returned to the parent; read what is available from the transcripts and keep
  them (raise `cleanupPeriodDays` in settings: transcripts are deleted after 30 days by default).

## Limits and pacing

Subscription usage is metered in rolling 5-hour and weekly windows (`/usage` shows them); the numbers are not
published. Pilot first (the pilot slice + control at two levels), measure how much of the window it used, and plan
the full run over several days if needed. Up to 20 subagents run at once per session by default. Check your plan's
terms on automated use before running thousands of calls.

## Checklist

- [ ] scratch directory, fresh `CLAUDE_CONFIG_DIR`, no API key, CLAUDE.md and memory disabled, no tools, no MCP
- [ ] model pinned by full id; effort pinned by `CLAUDE_CODE_EFFORT_LEVEL`; `claude --version` recorded
- [ ] prompts verbatim from `data/exp1/prompts_*.jsonl` (Route B: verified in every transcript)
- [ ] pilot: levels differ in tokens or latency; control ≥ 90%; `exp1/validate.py` OK
