# HMMT on the open models (Henry, 2026-12-09)

The 93 frozen HMMT problems on gpt-oss-20b, Qwen3.8-27B, Qwen3-32B and Qwen3-8B, served with vLLM on Babel:
- **single turn**, Ryan's prompt unchanged (`hmmt/prompt.txt`), every effort level of each model;
- **two turns**, lowest × highest level crossed (2 × 2): solve (`hmmt/prompt_solve.txt`), then confidence and
  LOCK / VERIFY after the visible answer (`hmmt/prompt_offer.txt`);
- **two turns without the confidence question** (`hmmt/prompt_offer_noconf.txt`), on the same solves.

**Summary, tables and findings: [`docs/hmmt-findings-2026-12-09.md`](../../../docs/hmmt-findings-2026-12-09.md).** It
puts these runs next to Ryan's single-turn and Gwen's two-step GPT-6 Luna runs in one table format.

| What | Where |
|---|---|
| Runner, grader, readout | `hmmt/run_vllm.py`, `hmmt/grade.py`, `hmmt/readout.py` |
| Commands, Slurm submit scripts, status | `experiments/hmmt-open-2026-12-09/README.md`, `submit_grid.sh`, `submit_noconf.sh` |
| Tables and the scripts that make them | `experiments/hmmt-open-2026-12-09/` (`build_doc.sh` rebuilds everything) |
| Answers graded by hand | `experiments/hmmt-open-2026-12-09/manual_review/` |
| Per-trial records | not in git (model outputs); ask Henry for the compact copy (`export_records.py`) |

Grading: exact and numerically equal answers by script (`hmmt/grade.py`, 40 digits; it agrees with Ryan's review on
all 256 of his 279 answers that it can decide), the rest by hand under Ryan's rules. One sample per problem and level.
