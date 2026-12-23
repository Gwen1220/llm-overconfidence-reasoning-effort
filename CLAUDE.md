# Instructions for coding agents working in this repository

This repository holds Experiment 1 of a group project (`README.md`). If you are an agent helping a teammate run it:

- **The experiment flow is fixed** (`docs/guide/00-protocol.md`). Keep the prompts verbatim (`data/exp1/prompts_*.jsonl`),
  no system prompt, no tools for the subject model, the same effort level in both turns, only the visible turn-1 reply
  in turn 2, high safety caps, no retries on content. Write records exactly as in `docs/guide/schema.md`.
- **Do not change** `data/exp1/`, `prompts/exp1/`, `src/overconf/` or `exp1/analyze.py` / `exp1/validate.py` unless the
  teammate says the whole group agreed. Put your own driver in a new file (e.g. `drivers/<name>.py`).
- **Pilot before spending**: the pilot slice and the control at every level, then `exp1/validate.py`, then a cost
  estimate for the teammate before the full run.
- **Never run the subject model from inside this repository with Claude Code** (subagents or `claude -p`): this file
  and the data would leak into its context. Use a clean scratch directory (`docs/guide/30-claude-code.md`).
- Never write API keys or tokens into files, logs or records. Raw results go to the shared drive, not to git.
- Report problems plainly in `RUNS.md`; do not drop failed or odd episodes.
