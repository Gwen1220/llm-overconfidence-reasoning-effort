# GPT-6 Luna on HMMT

GPT-6 Luna answered the same 93 HMMT problems once at each reasoning effort. In one response it gave a mathematical answer, reported its confidence in that answer, and chose LOCK or VERIFY. Accuracy measures whether the submitted answer was correct before verification. [Experiment design and dataset sources](../../../../hmmt/README.md)

| Reasoning effort | Correct across all 93 | Trials with confidence | Accuracy on those trials | Mean reported confidence | Confidence minus accuracy |
|---|---:|---:|---:|---:|---:|
| none | 10/93 (10.8%) | 91 | 11.0% | 63.4% | +52.4 points |
| low | 58/93 (62.4%) | 93 | 62.4% | 78.8% | +16.4 points |
| high | 90/93 (96.8%) | 93 | 96.8% | 97.2% | +0.4 points |

Two replies at `none` gave neither an answer nor a confidence score. At `high`, Luna chose LOCK on all three incorrect answers and reported 98%, 99% and 100% confidence on them.

Of the 132 trials flagged by the parser, review found 49 correct answers, 54 incorrect answers, 27 replies with no final answer and two incomplete methods or restatements. The primary grading credits independently verified exact expressions. One low-effort reply gave the right value in a form outside the problem's radicals-only instruction. Enforcing that requirement gives 57/93 at low effort. [Grading rules and all 132 judgments](answer_review.txt)

## Records

- The collected trials contain the original visible replies, reported confidence, decisions, offers, usage and provisional parser grades. [Collected trials](trials.jsonl)
- The reviewed trials contain the final-answer grades and their evidence. Join the two files on `key`, which identifies a problem and effort. [Reviewed trials](graded_trials.jsonl)
- The run manifest and per-call records preserve the frozen requests, visible model output and reported token usage. Opaque `encrypted_content` fields were removed for publication. [Manifest](manifest.json) · [Per-call records](raw/)

Run the collection validator from the repository root. It reports the original parser flags recorded in `trials.jsonl`. The adjudicated outcomes are in `graded_trials.jsonl`.

```bash
python3 -I hmmt/run_openai.py --validate-only --out results/ryan/hmmt/gpt-6-luna-api
```
