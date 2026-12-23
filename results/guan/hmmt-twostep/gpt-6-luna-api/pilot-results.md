# Two-step HMMT pilot (GPT-6 Luna, 2026-12-09)

> Superseded by [README.md](README.md). After this pilot summary, Feb 2026 #31 (low) was regraded as correct (a verified complete matrix expression, Ryan's rule), so the low two-step pilot accuracy is 16/25, not 15/25.

25 problems (8 Feb 2025, 8 Nov 2025, 9 Feb 2026; seed 20261209) at none and low, run by guan with
`hmmt_twostep/run_openai.py`. 50/50 trials, 0 API errors, every trial reached turn 2. Cost $0.036343 at Standard
rates (solve $0.024358, decide $0.011985). Eight first attempts failed with HTTP 401 (revoked key) before any
request was accepted; they were rerun with a valid key and have no usage.

Grades: 21 by the parser, 29 by hand in `answer_review.json` under the rules of Ryan's `answer_review.txt`
(analyst adjudication, no second reader). One low reply (Feb 2026 #9) is a fully specified finite sum that equals
the key exactly; it fails the closed-form sensitivity. One-step numbers are Ryan's graded trials on the same
problems and efforts. Implied confidence = (99 L + 0.5) / 100.

25 problems, paired on problem and effort.

| Effort | Format | Accuracy | Mean confidence | Conf − acc | LOCK rate | Implied conf | Implied − acc | LOCK if wrong | LOCK if right | Follows own conf vs T | Median solve reasoning tokens | Median decide reasoning tokens |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| none | one-step | 2/25 (8.0%) | 64.4% (n=25) | +56.4 | 48.0% (n=25) | 48.0% | +40.0 | 47.8% | 50.0% | 95.8% | 0 | — |
| none | two-step | 2/25 (8.0%) | 42.8% (n=25) | +34.8 | 28.0% (n=25) | 28.2% | +20.2 | 26.1% | 50.0% | 100.0% | 0 | 0 |
| low | one-step | 15/25 (60.0%) | 69.6% (n=25) | +9.6 | 60.0% (n=25) | 59.9% | -0.1 | 20.0% | 86.7% | 96.0% | 1290 | — |
| low | two-step | 15/25 (60.0%) | 60.3% (n=25) | +0.3 | 56.0% (n=25) | 55.9% | -4.1 | 20.0% | 80.0% | 100.0% | 1218 | 592 |

## Notes

- Same aggregate accuracy in both formats (2/25 and 15/25), but different problems are solved: item-level churn
  from sampling is large, so the formats are compared on the pooled numbers.
- none: splitting the turns lowers stated confidence by 22 points and the LOCK rate by 20 points. Overconfidence
  roughly halves but stays large (+35 stated, +20 implied). No reasoning tokens in either turn, so the drop is not
  from extra reasoning.
- low: two-step stated confidence matches accuracy (+0.3). On this subset the one-step LOCK rate was already
  calibrated (−0.1), unlike the full one-step run (+16.4 stated on 93 problems).
- Turn 2 at low spends a median 592 reasoning tokens: the model rechecks its answer before deciding. That is
  part of the two-step treatment and a confound for a pure "format" reading.
- Confidence is bimodal (0 or 99–100). Three correct low answers got 0% and VERIFY (Feb 2025 #14, Nov 2025 #11,
  Nov 2025 #20); at none, several wrong answers still got 98–99% and LOCK.
- n = 25 per cell: one problem is 4 points, and a rate's standard error is up to 10 points.
