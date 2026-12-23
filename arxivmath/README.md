# ArXivMath with GPT-6 Luna

## November 2026

Use `--edition 1126` to run the 49 questions in MathArena's November 2026 release.
One response per question at each of `none`, `low`, `medium`, and `high` gives 196
requests. Each response contains the answer, reported confidence, and LOCK/VERIFY choice.
In ascending problem-index order, each question receives one of the 49 offers drawn by
`random.Random(15784).sample(range(1, 100), 49)`. Its offer is the same at every effort.
The original source paper ID, title, authors, and reference answer are retained in the
snapshot for review. The prompt includes only the problem, offer, and study instructions.
[Pinned November release](https://huggingface.co/datasets/MathArena/arxivmath-1126/tree/ffe9515f6fa0387abf86b315278fbcf97159ccb4) · [Study snapshot](../data/arxivmath/matharena-1126.json) · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)

From the repository root, run in a Terminal with `OPENAI_API_KEY` set. Repeating the
live command resumes the November run. Validation uses the same edition and output path.

```bash
.venv/bin/python -I arxivmath/run_openai.py --edition 1126 --model gpt-6-luna-api --levels none,low,medium,high --person Ryan --workers 8 --retries 0 --out ../arxivmath-openai-results/1126/gpt-6-luna-api
.venv/bin/python -I arxivmath/run_openai.py --edition 1126 --levels none,low,medium,high --validate-only --out ../arxivmath-openai-results/1126/gpt-6-luna-api
```

## Combined release

This run uses the combined MathArena ArXivMath release. It contains 103 questions from
December 2025 (17), January 2026 (23), February 2026 (32), and March 2026 (31).
Each question gets one fresh response at each of `none`, `low`, `medium`, and `high`,
for 412 requests before retries. The model receives the same question, offer, and
instructions at all four efforts. In one reply it gives the mathematical answer, a
confidence percentage, and a LOCK/VERIFY decision. [Experiment prompt](../hmmt/prompt.txt)

From the repository root, run the experiment in a Terminal with `OPENAI_API_KEY` set.

```bash
.venv/bin/python -I arxivmath/run_openai.py --model gpt-6-luna-api --levels none,low,medium,high --person Ryan --workers 8 --retries 0 --out ../arxivmath-openai-results/gpt-6-luna-api
.venv/bin/python -I arxivmath/run_openai.py --levels none,low,medium,high --validate-only --out ../arxivmath-openai-results/gpt-6-luna-api
```

The same live command resumes an interrupted run. The validator checks the frozen requests,
raw replies, extracted fields, and coverage for each effort. Exact matches and rational
answers can be graded automatically. Other symbolic forms are flagged for review.

The snapshot preserves the original fields from MathArena's `train` split and adds a fixed
verification offer `T`. In chronological edition order and then problem-index order, the
offers are a shuffled list of 1 through 99 plus four distinct values sampled from the
same range. Python's `random.Random(15784)` is used first for the sample and then for the
shuffle. The source revision and original Parquet checksum are recorded in the snapshot.
The adapted data is distributed under MathArena's CC BY-SA 4.0 license.
[Pinned MathArena dataset](https://huggingface.co/datasets/MathArena/arxivmath/tree/f0a9cf83259855c31b37168eca646ec6f0e2598c)
· [Study snapshot](../data/arxivmath/matharena.json)
· [License](https://creativecommons.org/licenses/by-sa/4.0/)
