#!/usr/bin/env python3
"""Check the numbers quoted in the text of docs/hmmt-findings-2026-12-09.md against its own tables.

  python3 -I experiments/hmmt-open-2026-12-09/check_doc.py

Checks: every signed number; every estimate with its CI (verbatim); every "from X to Y, N problems" (a table row
"| N | X -> Y |"); every "A% -> B%" pair; no unfilled table marker. Prints what does not match; exit 1 if anything.
"""
import re
import sys
from pathlib import Path

d = (Path(__file__).resolve().parents[2] / "docs" / "hmmt-findings-2026-12-09.md").read_text(encoding="utf-8")
tables = "\n".join(l for l in d.splitlines() if l.startswith("|"))
prose = " ".join(l.strip() for l in d.splitlines() if not l.startswith("|"))
bad = {
    "unfilled table markers": re.findall(r"<!-- TABLE[^>]*-->", d),
    "signed numbers": [x for x in sorted(set(re.findall(r"[+−]\d+\.\d", prose))) if x not in tables],
    "estimates with CI": [m for m in re.findall(r"[+−]\d+\.\d \[[^\]]+\]", prose) if m not in tables],
    "from / to / problems": [t for t in re.findall(r"from ([+−]\d+\.\d) to ([+−]\d+\.\d), (\d+) problems", prose)
                             if "| %s | %s → %s |" % (t[2], t[0], t[1]) not in tables],
    "LOCK-rate pairs": [p for p in re.findall(r"(\d+%) → (\d+%)", prose) if "%s → %s" % p not in tables],
}
n = len(re.findall(r"[+−]\d+\.\d \[[^\]]+\]", prose)), len(re.findall(r"from [+−]\d+\.\d to [+−]\d+\.\d, \d+ problems", prose))
print("checked %d estimates with CI and %d from/to statements; tables: %s" % (n[0], n[1], ", ".join(re.findall(r"### (Table \d+)", d))))
for k, v in bad.items():
    if v:
        print("MISMATCH %s: %s" % (k, v))
print("still-running mentions:", len(re.findall(r"still running|Still running", d)))
sys.exit(1 if any(bad.values()) else 0)
