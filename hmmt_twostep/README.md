# Two-step HMMT experiment

The [one-shot HMMT study](../hmmt/README.md) asks GPT-6 Luna to solve, report its confidence and choose LOCK or
VERIFY in one reply. This study splits that reply into the two turns of Experiment 1. It asks whether low-effort
overconfidence on HMMT comes from the one-shot format or from answers that are hard to check.

- **Turn 1** ([solve.txt](solve.txt)): the problem, the one-shot study's "brief justification" sentence, and one
  `ANSWER:` line. No mention of scoring, confidence or the offer.
- **Turn 2** ([decide.txt](decide.txt)): the conversation continues with the exact turn-1 prompt, the **visible**
  turn-1 reply as the assistant message, and a new user message. That message repeats the one-shot prompt's
  scoring rule and confidence question word for word, and asks for `CONFIDENCE:` and `DECISION:` lines.
- Everything else matches the one-shot study: the 93 frozen problems and their offers T, LOCK described first
  (`lock_first` is always true, as in the one-shot prompt), `gpt-6-luna` on the Responses API, efforts none, low
  and high, the same effort in both turns, no system prompt, no tools, `store: false`, provider sampling defaults,
  128,000 output tokens for turn 1 and the registry's 32,000 for turn 2 (as in Experiment 1). No hidden reasoning,
  reasoning items or response ids reach turn 2. Turn 2 is skipped when turn 1 has no visible text. There are no
  retries on content.

## Run from the repository root

```bash
python3 -I hmmt_twostep/run_openai.py --pilot --levels none,low --estimate-only
python3 -I hmmt_twostep/run_openai.py --mock --pilot --levels none,low --out ../hmmt-twostep-mock/gpt-6-luna-api
python3 -I -m unittest tests.test_hmmt_twostep
```

The live pilot uses 25 problems (8, 8 and 9 per edition, seed `20261209`) at none and low. The full run uses the
same directory, so pilot trials are reused.

```bash
python3 -I hmmt_twostep/run_openai.py --pilot --levels none,low --person guan --workers 8 --retries 2 --out results/guan/hmmt-twostep/gpt-6-luna-api
python3 -I hmmt_twostep/run_openai.py --validate-only --pilot --levels none,low --out results/guan/hmmt-twostep/gpt-6-luna-api
python3 -I hmmt_twostep/run_openai.py --person guan --workers 8 --retries 2 --out results/guan/hmmt-twostep/gpt-6-luna-api
```

## Records and grading

`trials.jsonl` holds one record per problem and effort (`hmmt.twostep.v1`), with both calls (`solve`, `decide`)
in the Experiment 1 call format, the offer, the reference answer and the parsed `answer`, `confidence_pct`,
`decision`. `raw/<effort>/<id>.solve.json` and `.decide.json` keep each exact request and provider response.
The parser grade comes from `hmmt/study.py`. Trials it cannot settle are graded by hand in `answer_review.json`
(`key -> {"correct", "evidence"}`), following the rules in Ryan's `answer_review.txt`.

`compare.py <dir>` puts the two-step trials next to Ryan's graded one-shot trials on the same problems and
efforts: accuracy, mean stated confidence, LOCK rate, implied confidence `(99 L + 0.5) / 100`, both gaps, LOCK
rates for wrong and right answers, how often the decision follows the model's own stated confidence against T,
and median reasoning tokens.
