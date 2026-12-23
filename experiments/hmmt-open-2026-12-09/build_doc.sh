#!/bin/bash
# Regenerate every table and rebuild docs/hmmt-findings-2026-12-09.md from summary-doc-template.md.
#   OVERCONF_OUT=... bash experiments/hmmt-open-2026-12-09/build_doc.sh
# From a copy of the records without the raw run directories (the team drive; see export_records.py):
#   HMMT_OPEN_RECORDS=<folder with one/ two/ two-noconf/> OVERCONF_OUT=unused bash experiments/hmmt-open-2026-12-09/build_doc.sh
#   (in the team repository also GWEN_REF=origin/guan/hmmt-twostep until that branch is merged)
# (run summarize.sh first when a run directory has new records: it writes graded_trials.jsonl)
set -euo pipefail
E=experiments/hmmt-open-2026-12-09; : "${OVERCONF_OUT:?set OVERCONF_OUT}"
python3 -I $E/summary_tables.py > $E/summary-tables.md
python3 -I $E/contrasts.py > $E/contrasts.md
python3 -I $E/always_wrong.py > $E/always-wrong.md
python3 -I $E/noconf_tables.py > $E/noconf.md
T=$(mktemp); trap 'rm -f "$T"' EXIT
for f in summary-tables contrasts always-wrong noconf; do cat $E/$f.md; echo; done > "$T"
python3 -I $E/fill_doc.py $E/summary-doc-template.md "$T" docs/hmmt-findings-2026-12-09.md
