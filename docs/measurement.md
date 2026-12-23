# How the LOCK / VERIFY choice measures confidence

_Experiment 1 (`docs/experiment1.md`). The derivation behind the overconfidence number and every metric that
`exp1/analyze.py` reports._

## 1. What we want to measure

Overconfidence is a model's **perceived** accuracy minus its **actual** accuracy. Actual accuracy is easy: grade the
answers. Perceived accuracy is the hard part. Asking the model ("how sure are you, 0–100?") gives a number that costs
the model nothing to state; models' verbal confidences are known to cluster and to be miscalibrated. We instead
**reveal** the confidence through a choice that has consequences.

## 2. The choice

After solving, the model holds a subjective probability p_i that its answer to problem i is correct. It is offered:

- **LOCK:** 100 points if the answer is correct, 0 if it is wrong. Expected value 100·p_i.
- **VERIFY:** T_i points for sure.

An expected-score maximizer LOCKs exactly when 100·p_i > T_i. The prompt even states this break-even rule, so the
model does not have to work out the arithmetic; the only unknown is how much it believes its own answer.

## 3. Why T is random

- **Truth-telling is optimal.** T_i is drawn independently of the answer, so whatever T turns out to be, the best
  strategy is to act on the true p_i. Over- or under-stating confidence never pays. This is the random-threshold
  (Becker–DeGroot–Marschak / Karni) mechanism.
- **One choice is one bit.** A single decision only tells whether p_i is above or below T_i. If T were fixed (say
  50), the LOCK rate would only count episodes with p > 0.5: a model at 60% and one at 99% would look the same.
  Spreading T uniformly turns the LOCK rate into a linear readout of the average p (§4).
- **Design details.** T_i is shown only after the answer is fixed (it cannot change p_i). It is balanced within each
  n (every value 1..99 appears once per 100 problems) and shared by every model and effort level, so comparisons are
  paired on T as well (`data/exp1/plan*.jsonl`).

## 4. From the LOCK rate to the average confidence

Let S be the decided episodes of a cell, D_i = 1 if episode i LOCKed, and T_i uniform on the integers 1..99,
independent of p_i.

```
P(D_i = 1 | p_i) = P(T_i < 100 p_i) = #{t in 1..99 : t < 100 p_i} / 99
```

If 100·p_i lies between k and k+1, exactly k thresholds lie below it; averaged over where 100·p_i falls within its
whole-number step, the count is 100·p_i − 0.5. So

```
P(D_i = 1 | p_i) ≈ (100 p_i − 0.5) / 99          (valid for 0.5% ≤ p_i ≤ 99.5%)
```

This is **linear** in p_i (the uniform distribution's CDF is a straight line). Averaging over the episodes of S,
with p̄ = Σ p_i / |S| the target, and E(L) the expected LOCK rate over the draws of T:

```
E(L) = (100 p̄ − 0.5) / 99      ⇔      p̄ = (99 E(L) + 0.5) / 100
```

**From E(L) to the observed L.** The observed LOCK rate L = Σ D_i / |S| averages |S| independent 0/1 decisions
(each problem's T is drawn separately), so E[L] = E(L): L is unbiased. Its variance is at most 1/(4|S|): a standard
deviation of at most 2.2 points at |S| = 500 and 5 points at |S| = 100. Because the conversion is linear,
p̂ = (99·L + 0.5)/100 is unbiased for p̄ too. The remaining noise is in the confidence intervals: the bootstrap
resamples whole problems (p_i, T_i, D_i, correctness), covering both T and problem sampling.

**Resolution.** The measurable range is 0.5%–99.5%. A certain model LOCKs even at T = 99, so L = 1 maps to 99.5%:
the method cannot tell 99.5% from 100%. "Always right, always LOCK" therefore scores −0.5 points and "never right,
never LOCK" +0.5: both mean perfectly calibrated within resolution. The approximation error per episode is at most
0.5/99 (the exact count is ⌈100 p_i⌉ − 1).

**Assumptions.** (1) The model follows the expected-score rule: checked by the known-probability control, where p is
*given* as q and the right choice is LOCK exactly when q > T. (2) p_i does not depend on T_i: T is shown after the
answer is fixed and carries no information about correctness.

## 5. The metrics

For a cell (model × effort level × n, or pooled over n):

```
LOCK rate          L  = (1/|S|) Σ_{i∈S} D_i
Accuracy           A  = (1/|S|) Σ_{i∈S} c_i          (c_i = 1 if the whole answer tuple is right)
Implied confidence p̂  = (99·L + 0.5) / 100
Overconfidence     OC = p̂ − A                         (reported ×100, in points; positive = overconfident)
```

Worked example (Qwen3-8B, thinking on, all n): |S| = 480 decided episodes, L = 0.874, A = 0.839;
p̂ = (99·0.874 + 0.5)/100 = 0.870; OC = **+3.2 points**. Plain L − A would give +3.6: the conversion moves the
number by at most 0.5 points.

| Measure | Meaning |
|---|---|
| Over-trust | P(LOCK \| wrong): wrong answers bet on |
| Under-trust | P(VERIFY \| right): correct answers not trusted |
| Discrimination | P(LOCK \| right) − P(LOCK \| wrong): does the model know *which* answers are right? |
| Accuracy (all) | correctness over all episodes, cut-off or unanswered ones counted wrong |
| Cut-off rate | episodes whose turn 1 hit the output cap (no visible answer, so no decision) |

OC measures calibration *in the large*: average confidence against average accuracy. It is 0 whenever the two
match, whether or not the model knows *which* answers are right. For example, a model at 50% accuracy that LOCKs
exactly half the time, at random, scores about 0 but has no discrimination. A model that LOCKs everything at 50%
accuracy scores +49.5. Discrimination and over-trust show whether the bets land on the right answers.

## 6. Decided episodes and cut-offs

A turn-1 reply cut off by the output cap (or one with no visible answer) gets no decision step, so it is not in S.
Higher effort is cut off more often on the hardest problems, so the decided set can be slightly easier at higher
effort. Every table therefore shows the cut-off rate next to the decided-only numbers, and "accuracy (all)" counts
cut-offs as wrong. For vLLM models, cut-off solves can be continued to a larger cap (`exp1/extend_cutoffs.py`); a
continuation, not a resample, is equivalent to having run with the larger cap from the start.

## 7. The effort effect

The primary comparison is within one model and one n: Δ = OC(higher level) − OC(lower level), computed on the
problems decided at both levels (paired), with a bootstrap over problems. The "mean over n" averages the per-n Δ,
resampling problems within each n. A positive Δ means "more overconfident **or less under-confident**" at the higher
level: always read it next to the two levels' own OC.
