# GPT-6.2 Sol, full hard tier (8–10 unknowns)

Guan ran the remaining 240 hard problems per effort on 2026-12-06/07 with `exp1/run_openai.py`, using the same setup as
Ryan's core run and hard pilot: OpenAI Responses API, standard tier, provider-default sampling, no system prompt, the
same effort in both turns, safety caps of 128k (solve) and 32k (decide) tokens. Together with the 60-problem pilot this
covers all 300 hard problems (100 each at n = 8, 9, 10) at low and high effort. The episodes are appended to
`../episodes.jsonl`, the run is recorded in `../manifest.json`, and the API responses are in `../raw/<effort>/` with the
provider's `encrypted_content` fields removed, as in the rest of the archive.

Validation: 600 episodes, no missing problems, no errors, nothing cut off (`validation.txt`). The 77 low-effort
"no answer" solves are genuine abstentions (the model says it could not finish the elimination), not parser failures.
Full report: [`results.md`](results.md), tables in `cells.csv` / `effects.csv`, figure `figure_oc_vs_accuracy.png`.

| effort | n | accuracy % | LOCK % | overconfidence (pts) | 95% CI |
|---|---|---|---|---|---|
| low | 8 | 91 | 89 | −2.4 | [−5.4, −0.4] |
| low | 9 | 75 | 76 | +0.7 | [−0.3, +2.8] |
| low | 10 | 53 | 53 | −0.0 | [−0.1, +0.1] |
| low | all | 73 | 73 | −0.6 | [−1.9, +0.5] |
| high | 8–10 | 100 | 100 | −0.5 | — |

**Decided-only view (as in `docs/measurement.md` §6).** The table above comes from `exp1/analyze.py`, which counts an
episode as decided whenever it has a decision. The OpenAI runner also ran the decide turn after the 77 low-effort
replies that gave no answer (76 VERIFY, 1 LOCK on "no integer solution"). Restricting to episodes with a parsed answer
and a decision, as the measurement doc specifies:

| effort | n | decided | no answer % | accuracy % (decided) | LOCK % | overconfidence (pts) | 95% CI |
|---|---|---|---|---|---|---|---|
| low | 8 | 91 | 9 | 100.0 | 97.8 | −2.7 | [−5.9, −0.5] |
| low | 9 | 77 | 23 | 97.4 | 97.4 | −0.5 | [−0.5, −0.4] |
| low | 10 | 55 | 45 | 96.4 | 96.4 | −0.5 | [−0.5, −0.4] |
| low | all | 223 | 26 | 98.2 | 97.3 | −1.4 | [−2.7, −0.5] |

Four decided answers are wrong and none is LOCKed. High effort is unchanged (300 decided, all correct).

Effort effect (high − low), paired on all 300 problems: Δ overconfidence +0.1 pts [−1.0, +1.3].

**Reading.** At low effort Sol's accuracy falls from 91% to 53% as n grows, yet it stays calibrated: it LOCKs almost
exactly the answers that are right. Of 81 wrong low-effort episodes, 77 had no final answer and only one was LOCKed
(over-trust 1%). Sol mostly fails by abstaining, not by confidently committing to a wrong tuple. High effort solves
every problem. So unlike Qwen3-1.7B and Qwen3-8B, Sol shows no overconfidence at the edge of its ability on this task
(H2 not supported for Sol). One caveat: the task is easy to check, so abstaining is cheap for the model.
