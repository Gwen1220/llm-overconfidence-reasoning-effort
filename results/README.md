# Result summaries

One directory per contributor and model key: `results/<name>/<model-key>/` with the analyzer's output for that model
(`results.md`, `tables.md`, `cells.csv`, `effects.csv`) and a copy of its `manifest.json`. Raw records stay on the
shared drive (`exp1-results/<model-key>/`). `results/henry/open-models-2026-11-22/` holds the five open models of the
first run, analyzed together (core tier, 48k safety cap); `…-ctx131k/` the same after continuing the cut-off solves
of gpt-oss-20b and Qwen3.8-27B to 128k tokens.

`results/henry/hmmt-open-2026-12-09/` points to the HMMT runs on the open models; the summary is
`docs/hmmt-findings-2026-12-09.md`.

[Ryan’s OpenAI results](ryan/README.md) include the Luna and Sol core runs, the Sol hard pilot, and their per-call records.

[Gwen’s two-step HMMT results](guan/hmmt-twostep/gpt-6-luna-api/README.md) repeat Ryan’s one-shot HMMT study with solving and the LOCK/VERIFY decision in separate turns.
