#!/usr/bin/env python3
"""Run ArXivMath with the shared one-response OpenAI runner."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from arxivmath import study
from hmmt import run_openai


def main(argv=None):
    return run_openai.main(argv, dataset=study)


if __name__ == "__main__":
    sys.exit(main())
