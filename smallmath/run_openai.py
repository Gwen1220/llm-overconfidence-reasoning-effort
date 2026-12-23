#!/usr/bin/env python3
"""Run one SmallMath difficulty level with the shared one-shot LOCK/VERIFY protocol."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hmmt import run_openai
from smallmath import study


def main(argv=None):
    return run_openai.main(argv, dataset=study)


if __name__ == "__main__":
    sys.exit(main())
