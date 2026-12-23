# 40 — Validate, analyze, share

Everyone's results go through the same two scripts, so the numbers and tables are comparable.

## 1. Validate

```bash
python3 -I exp1/validate.py $RESULTS/<model-key>                 # core tier
python3 -I exp1/validate.py $RESULTS/<model-key> --tier hard
python3 -I exp1/validate.py $RESULTS/<model-key> --strict        # also fails on missing episodes / control items
```

It checks fields and types, finish-reason vocabulary, keys, that T and option order match the frozen plan, that a
decide step exists whenever turn 1 has visible text, and coverage per level; it prints episodes, errors, cut-offs,
unparsed answers and decisions per level. Fix the runner, not the records.

## 2. Analyze

```bash
python3 -I exp1/analyze.py $RESULTS_ALICE $RESULTS_BOB $RESULTS_HENRY --out analysis/   # pool several roots
python3 -I exp1/analyze.py $ROOT --out analysis/ --overlay $ROOT_CONTINUATIONS          # cut-off continuations
```

Each root holds model directories (`<root>/<model-key>/…`). The analyzer re-scores every answer and decision from the
raw text with `src/overconf/grading.py`, orders levels by `configs/models.json`, and writes:

| File | Content |
|---|---|
| `results.md` | per model and tier: main table, effort effect, within-n effects, per-n table, control table |
| `cells.csv` | one row per model × tier × level × n: accuracy (all, decided), LOCK, overconfidence + CI, over/under-trust, cut-offs, tokens |
| `effects.csv` | paired Δ overconfidence (higher − lower level) per n and averaged over n, with CIs |
| `tables.md` | the report tables T1–T9 (below) |
| `figure_oc_vs_accuracy.csv` (+ `.png` with matplotlib) | one point per model × level × n |

## 3. The report tables (`tables.md`, per tier)

| Table | Rows | Columns | Entries |
|---|---|---|---|
| T1 Headline | model | levels, control (min %), accuracy, LOCK, overconfidence (lowest → highest), Δ mean over n [CI], pairs | one line per model |
| T2 Difficulty profile (one per model) | n = 3..7 (or 8..10), all | per level: OC [CI]; accuracy · LOCK · cut-off; last: Δ highest − lowest [CI] (pairs) | how OC changes with difficulty within a model |
| T3 OC matrix | model × level | n | OC (accuracy) |
| T4 Effect matrix (primary) | model (lowest → highest) | n, mean over n | Δ OC [CI] (pairs if < 100) |
| T5 Accuracy / cut-off matrix | model × level | n | accuracy (all) / cut-off % — where each model's frontier is |
| T6 OC vs accuracy | figure | | one point per model × level × n; band between never-LOCK and always-LOCK |
| T7 Decomposition | model × level | over-trust (n wrong), under-trust (n right), discrimination | why OC moves |
| T8 Validity | model × level | control consistency, LOCK when q > T / q < T, median tokens (all / largest n), cut-offs, no answer, errors | manipulation check and control |
| T9 Size trend | models of one family by size | OC lowest → highest, Δ [CI], over-trust, discrimination | needs `family` and `size_b` in the registry |

Reading rules: report n and the 95% CI with every number; show cut-off rates next to decided-only numbers; mark
levels that fail the control (< 90%) as uninterpretable; a positive Δ from an under-confident level toward 0 is a
move toward calibration, not overconfidence.

## 4. Share

1. **Raw records** (`episodes.jsonl`, `control.jsonl`, `manifest.json`, `raw/`) go to the team's shared drive folder
   `exp1-results/<model-key>/` — not to git (they are large).
2. **Summaries** go to git: run the analyzer on your model and commit `results/<your-name>/<model-key>/` with
   `results.md`, `tables.md`, `cells.csv`, `effects.csv` and a copy of `manifest.json`.
3. **Update `RUNS.md`**: status, dates, cost, and anything unusual (refusals, merged levels, retries, outages).
4. Pooled tables for the report: whoever builds them downloads all raw folders and runs `exp1/analyze.py` over all of
   them at once.
