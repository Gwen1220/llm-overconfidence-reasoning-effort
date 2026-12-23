# Claude Code subagents and headless mode for a no-tools, fixed-prompt experiment (checked 2026-11-23)

A research note of 2026-11-23 (docs checked that day; some
pages were read through a summarizing fetch, so quoted wording should be checked against the live pages before the
guide is final; record `claude --version` with every run). Labels: [documented] stated on an official page;
[partial] documented in part or implied; [undocumented] not stated, test it.

## 1. Subagent frontmatter (`.claude/agents/<name>.md`)
- [documented] Fields: `name`, `description` (required); `tools`, `disallowedTools`, `model`, `effort`,
  `permissionMode`, `maxTurns`, `autoCompactWindow` (v2.1.296+), `skills`, `mcpServers`, `hooks`, `memory`,
  `background`, `omitClaudeMd` (v2.1.271+), `isolation`, `color`, `initialPrompt`, `experimental`. Unrecognized fields
  are ignored silently (a typo does nothing). https://code.claude.com/docs/en/sub-agents.md
- [documented] `model`: `sonnet`, `opus`, `haiku`, `fable`, a full model id (e.g. `claude-haiku-5-5`), or `inherit`. Pin
  the full id for reproducibility (aliases move). https://code.claude.com/docs/en/model-config.md
- [documented] `effort`: `low`, `medium`, `high`, `xhigh`, `max`; an unsupported level falls back to the highest
  supported level at or below it. Haiku 5.5 defaults to `medium`: set effort explicitly.
- [documented] No documented empty-list "no tools" syntax for subagents. Omitting `tools` inherits all tools.
  `disallowedTools` is applied first, then `tools` is resolved against what remains. `"*"` (remove every tool) is
  documented for the CLI `--disallowedTools` flag, not for frontmatter. Enforcement in frontmatter is [undocumented]:
  verify on the transcript.
- [documented] `background: false` makes the parent wait for the result (custom subagents spawned from the main
  conversation run in the background by default).
- [partial] `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1` reportedly overrides both frontmatter and per-call model (verify).

## 2. Per-spawn model and effort; subagent context
- [documented] Model precedence: Agent-tool `model` parameter (aliases only) > frontmatter `model` >
  `CLAUDE_CODE_SUBAGENT_MODEL` > parent's model. https://code.claude.com/docs/en/sub-agents.md
- [documented] Effort precedence: `CLAUDE_CODE_EFFORT_LEVEL` > spawning agent's/skill's effort >
  `CLAUDE_CODE_SUBAGENT_EFFORT` > session level; the Agent tool takes an `effort` parameter for non-fork subagents
  (v2.1.292+). https://code.claude.com/docs/en/env-vars.md
- [documented] A non-fork subagent starts with: a system prompt = the agent file's markdown body + environment details
  (not the Claude Code system prompt); the task message **written by the parent model** (validity risk: the fixed
  prompt is not guaranteed verbatim); the full CLAUDE.md hierarchy (user, project, local, managed); a git status
  snapshot; skills named in `skills`; memory only if `memory` is set. Not the parent's conversation history.
- [documented] `omitClaudeMd: true` skips user, project and local CLAUDE.md (managed policy files still load).
  Changing the working directory does not help (`~/.claude/CLAUDE.md` is user-level).
- [undocumented] Fixed context size; a Haiku pilot on 2026-11-21 measured about 30k tokens per subagent.

## 3. Continuing a subagent
- [documented] The parent continues a finished subagent with `SendMessage` (agent id or name); it keeps its full
  history, including tool calls, results and reasoning. Caveats: the parent writes the turn-2 text (verbatim not
  guaranteed); not documented whether model/effort are re-applied on resume.

## 4. What the parent receives; transcripts
- [documented] The parent receives the subagent's final result; usage/cost/thinking passed to the parent is not
  documented. Subagent usage counts toward the same plan limits; `/usage` attributes it.
  https://code.claude.com/docs/en/costs.md
- [documented] Transcripts: `~/.claude/projects/{project}/{sessionId}/subagents/agent-{agentId}.jsonl` plus
  `agent-{agentId}.meta.json`; deleted after `cleanupPeriodDays` (default 30) — raise it to keep them.
  https://code.claude.com/docs/en/claude-directory.md
- [partial] Per-message usage fields expected in transcripts (confirm on a pilot); whether thinking is written to
  disk is [undocumented].

## 5. Headless mode (`claude -p`)
- `--model <id or alias>`; `--effort low|medium|high|xhigh|max` (precedence: `CLAUDE_CODE_EFFORT_LEVEL` > session >
  `--effort` > settings > default; set the env var to make it unconditional).
- `--system-prompt` / `--system-prompt-file` replace the default system prompt (also drops the git status snapshot);
  on `--resume` the first request's system prompt is reused by default.
- Tools: `--tools ""` removes built-in tools (not MCP); add `--disallowedTools "*"` (removes every tool) or
  `"mcp__*"`; `--allowedTools` only auto-approves, it does not restrict.
- Settings and memory: `--bare` skips hooks, skills, subagents, plugins, MCP, auto memory and CLAUDE.md **but requires
  `ANTHROPIC_API_KEY` (no subscription)**. Subscription-compatible: `CLAUDE_CODE_DISABLE_CLAUDE_MDS=1`,
  `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`, `--setting-sources`, `--disable-slash-commands`, `--strict-mcp-config` with an
  empty `--mcp-config`, a fresh `CLAUDE_CONFIG_DIR`. Without `--bare`, `-p` runs project hooks and `.mcp.json`
  servers even in an untrusted folder; account-level connectors may load — disable MCP explicitly.
- `--max-turns N`; `--session-id <uuid>` then `--resume <uuid>` for turn 2 (avoid `--continue` in parallel runs).
- `--output-format json`: `result`, `session_id`, `total_cost_usd`, usage token counts (exact keys [partial]);
  reasoning tokens reported separately [undocumented]; on resumed sessions the reported total includes earlier spend.
- Subscription auth: used by `-p` without `--bare`, **unless `ANTHROPIC_API_KEY` is set (then the key is used)** —
  `unset ANTHROPIC_API_KEY`. `claude setup-token` creates a long-lived `CLAUDE_CODE_OAUTH_TOKEN`.
  https://code.claude.com/docs/en/authentication.md

## 6. Limits and parallelism
- [documented] Subscription usage is metered in rolling 5-hour and weekly windows (numbers not published; read
  `/usage`). Up to 20 concurrent subagents per session by default (`CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS`); 429s are
  retried automatically for subscription sign-ins. API-organization TPM/RPM tables do not apply.
- [undocumented] Guidance on many parallel `claude -p` processes: pilot, watch `/usage`, stagger.
- Not checked: plan terms on automated research use — check before running thousands of episodes.

## Recommendation (subagent's)
Prefer headless `claude -p` for controlled arms (exact prompt delivery, no tools, no CLAUDE.md, pinned model and
effort, JSON usage). If subagents are used, verify each transcript: delivered prompt byte-identical, no tool calls.
