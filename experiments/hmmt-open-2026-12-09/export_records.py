#!/usr/bin/env python3
"""Make a compact copy of the finished HMMT open-model records, without the hidden reasoning text, for the team drive.

  OVERCONF_OUT=... python3 -I experiments/hmmt-open-2026-12-09/export_records.py [DEST]

Writes DEST/<design>/<model>/ (default DEST: $OVERCONF_OUT/hmmt-open-2026-12-09/export) with the layout of the run
directories, so the table scripts read it with HMMT_OPEN_RECORDS=DEST. Model outputs stay out of git. Per folder:
trials.jsonl (single turn) or solves.jsonl + twoturn.jsonl (two turns), graded_trials.jsonl, manifest.json. Every
field is kept except the `reasoning` text of each call (token counts stay). Only complete runs are exported: 93
problems per level or cell. The full records, with reasoning, stay under $OVERCONF_OUT/hmmt-open-2026-12-09/.
"""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = Path(os.environ["OVERCONF_OUT"]) / "hmmt-open-2026-12-09"
DST = Path(sys.argv[1]) if len(sys.argv) > 1 else SRC / "export"


def strip(o):
    if isinstance(o, dict):
        return {k: strip(v) for k, v in o.items() if k != "reasoning"}
    return o


def latest(path):
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            r = json.loads(line)
            out[r["key"]] = r
        except (ValueError, KeyError, TypeError):
            continue
    return list(out.values())


def main():
    for design in ("one", "two", "two-noconf"):
        for d in sorted(p for p in (SRC / design).glob("*/") if p.is_dir()):
            names = ["trials.jsonl"] if design == "one" else ["solves.jsonl", "twoturn.jsonl"]
            recs = {n: latest(d / n) for n in names if (d / n).exists()}
            main_file = recs.get(names[-1], [])
            cells = {}
            for r in main_file:
                c = r.get("effort") or (r.get("solve_effort"), r.get("decide_effort"))
                cells[c] = cells.get(c, 0) + 1
            if not cells or min(cells.values()) < 93 or (design != "one" and len(cells) < 4) or any(r.get("error") for r in main_file):
                print("skipped (not complete): %s/%s %s" % (design, d.name, dict(cells)))
                continue
            out = DST / design / d.name
            out.mkdir(parents=True, exist_ok=True)
            for n, rs in recs.items():
                text = "".join(json.dumps(strip(r), ensure_ascii=False) + "\n" for r in rs)
                for bad in ("/home/", "/data/user_data"):
                    if bad in text:
                        sys.exit("%s/%s/%s contains %r: not exported" % (design, d.name, n, bad))
                (out / n).write_text(text, encoding="utf-8")
            for n in ("graded_trials.jsonl", "manifest.json"):
                src = d / n if (d / n).exists() else SRC / "two" / d.name / n     # two-noconf is graded with two/
                if n == "manifest.json" and not (d / n).exists():
                    continue
                if src.exists():
                    (out / n).write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
            print("exported %s/%s: %s" % (design, d.name, ", ".join("%s %d" % (n, len(rs)) for n, rs in recs.items())))


if __name__ == "__main__":
    main()
