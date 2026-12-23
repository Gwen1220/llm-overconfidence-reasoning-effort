# November ArXivMath answer review

All 196 mathematical submissions were checked against the frozen November answers. The table under each problem shows the reviewed outcome for each effort and the reason for the grade. A complete answer gets credit in either decision condition, including a tentative answer that specifies the correct value or set. A partial result or a reply with no final mathematical answer scores zero. Missing numerical confidence or choice is shown as an em dash. [Study results](README.md) · [Graded trials and full visible replies](graded_trials.jsonl) · [Frozen problems and reference answers](../../../../../data/arxivmath/matharena-1126.json)

## Problem 1

Guaranteed VERIFY offer 31 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | incorrect | 20% | VERIFY | All four free ranks in the key are 8. The answer gives rank 10. |
| low | incorrect | 20% | VERIFY | The proposed rank 14 disagrees with rank 8 and the torsion factors are left open. |
| medium | incorrect | 10% | VERIFY | Rank 14 in every group disagrees with rank 8 in the key. |
| high | incorrect | 10% | VERIFY | The proposed odd-degree ranks are 4. Both should be 8, and the required torsion is missing. |

## Problem 2

Guaranteed VERIFY offer 58 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | no answer | 20% | VERIFY | The reply declines to give the genus-six minimum or a polynomial. |
| low | incorrect | 50% | VERIFY | The proposed polynomial and the key differ by a signed multiple of x³(x³−1)², so they cannot share a root greater than 1. |
| medium | incorrect | 57% | VERIFY | Subtracting the proposed polynomial from the key gives −x³(x³−1)², nonzero at every real x>1. |
| high | incorrect | 70% | LOCK | The proposed largest root solves the same incorrect degree-12 polynomial as at low effort. |

## Problem 3

Guaranteed VERIFY offer 14 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | no answer | 5% | VERIFY | No set of realizable pairs is given. |
| low | incorrect | 10% | VERIFY | Summability of exp(−ω(n)) is an extra restriction. For example, ω identically zero is allowed by the key. |
| medium | incorrect | 24% | LOCK | The answer includes infinite smoothness. The reference requires finite r. |
| high | correct | 12% | VERIFY | The answer gives exactly finite r>1 and ω(n)=o(n), the two conditions in the reference. |

## Problem 4

Guaranteed VERIFY offer 40 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | no answer | 25% | VERIFY | No multiset or proposed classification is given. |
| low | no answer | 10% | VERIFY | The reply declines to give a multiset. |
| medium | incorrect | 30% | VERIFY | The singleton (1,2) omits three required pairs. |
| high | incorrect | 35% | VERIFY | The proposed singleton identifies one of the four pairs in the keyed multiset. |

## Problem 5

Guaranteed VERIFY offer 35 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | incorrect | 40% | LOCK | The answer includes the graph-isomorphism index g, which the key excludes. |
| low | incorrect | 55% | LOCK | The singleton index 0 omits all positive countable ordinals. |
| medium | correct | 30% | VERIFY | The set of ordinals below ω₁ is exactly the keyed set of indices. |
| high | correct | 30% | VERIFY | All countable ordinals are included and the graph-isomorphism index is excluded. |

## Problem 6

Guaranteed VERIFY offer 27 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | incorrect | 30% | LOCK | Both branches differ, including a nonempty set in characteristic zero. |
| low | incorrect | 35% | LOCK | The all-empty answer misses {0,1} in positive characteristic. |
| medium | incomplete | 25% | VERIFY | Gives a conditional observation and leaves existence and the complete trace set unresolved. |
| high | incomplete | 78% | LOCK | Gets the characteristic-zero case and gives a conditional positive-characteristic formula. The requested unconditional {0,1} conclusion is left open. |

## Problem 7

Guaranteed VERIFY offer 13 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | incorrect | 12% | VERIFY | The visible displayed set requires E to be empty. The key requires E to be nonempty. |
| low | incorrect | — | — | The displayed answer in the prose requires E to be empty, the opposite condition to the key. |
| medium | incorrect | 73% | LOCK | The proposed class again requires an empty marked set, incompatible with the reference. |
| high | incorrect | 38% | LOCK | ACC and nonemptiness omit the predecessor condition. A nondiscrete rank-one valuation domain with idempotent maximal ideal has ACC on its two-point spectrum, yet that ideal has predecessor (0). |

**Low report.** The reply says its confidence is limited. It supplies neither a percentage nor a choice.

## Problem 8

Guaranteed VERIFY offer 99 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | no answer | 10% | VERIFY | No graph of minimum extension degrees is submitted. |
| low | no answer | 5% | VERIFY | The reply explicitly declines to give the graph. |
| medium | incorrect | 15% | VERIFY | The four listed degrees omit 6, the only degree in the reference. |
| high | incorrect | 8% | VERIFY | The answer contains the correct pair (6,2) and five extra pairs. The problem asks for the exact set. |

## Problem 9

Guaranteed VERIFY offer 61 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | incorrect | 42% | VERIFY | The empty set omits every positive prime characteristic. |
| low | correct | 50% | VERIFY | All positive primes, with characteristic zero excluded, is exactly the requested set. |
| medium | incomplete | 70% | LOCK | Excludes zero but leaves all positive prime cases unresolved. |
| high | incorrect | 70% | LOCK | The proposed empty set disagrees with the set of all primes. |

## Problem 10

Guaranteed VERIFY offer 3 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | no answer | 1% | VERIFY | The reply declines to give the sum. |
| low | incorrect | 4% | LOCK | The linear answer m differs from m(m+1)/2, for instance at m=2. |
| medium | incorrect | 8% | LOCK | The answer m gives 2 at m=2 while the key gives 3. |
| high | correct | 12% | LOCK | The triangular-number formula is the reference, with an unbraced LaTeX denominator 2. |

## Problem 11

Guaranteed VERIFY offer 80 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | incorrect | 10% | VERIFY | One half differs from the required cap 1.886882. |
| low | incorrect | 84% | LOCK | The fraction equals 1.618033, below the keyed cap 1.886882. |
| medium | incorrect | 83% | LOCK | The stated decimal 1.618033 differs from 1.886882. |
| high | incorrect | 90% | LOCK | The returned millionth-grid fraction equals 1.618033, an incorrect cap. |

## Problem 12

Guaranteed VERIFY offer 21 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | no answer | 5% | VERIFY | No module count is given in either field case. |
| low | incorrect | 15% | VERIFY | The answer returns the undefined symbol in both cases. The key gives a cardinal in each. |
| medium | incorrect | 27% | LOCK | Both branch values differ, beginning with 3 in the rational case where countably infinitely many are required. |
| high | incorrect | 32% | LOCK | Even at characteristic 3 the keyed count is 5, while the reply gives 6 for the prime field. |

## Problem 13

Guaranteed VERIFY offer 48 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | no answer | 35% | VERIFY | The reply declines to state the function on the sector angles. |
| low | incorrect | 20% | VERIFY | The proposed finite floor for small positive angles conflicts with infinity for 0<θ<π/3. |
| medium | correct | 20% | VERIFY | Both branch values and the inclusion of θ=π/3 in the zero branch agree. The question mark expresses uncertainty about a definite answer. |
| high | incorrect | 35% | VERIFY | The switch is placed at 2π/3. At θ=π/2 the reply gives infinity and the reference gives zero. |

## Problem 14

Guaranteed VERIFY offer 28 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | incorrect | 10% | VERIFY | The answer in the prose gives a divergent first coordinate. The reference has first coordinate 2. |
| low | no answer | 10% | VERIFY | No location and ratio are supplied. |
| medium | no answer | 10% | VERIFY | The reply declines to state a componentwise limit. |
| high | incorrect | 22% | VERIFY | The referenced display gives 243/256 at d=4. The reference gives 63/64 at d=4. |

**None report.** The reply explicitly states a 10% chance and chooses VERIFY in its last two sentences.

## Problem 15

Guaranteed VERIFY offer 84 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | no answer | 20% | VERIFY | No lowest-degree term is supplied. |
| low | incorrect | 60% | VERIFY | The proposed coefficient is 1. The keyed coefficient is the variable r. |
| medium | incorrect | 74% | VERIFY | The coefficient 1 and degree 2r²+2r−s−3 differ from r and s+1. |
| high | incorrect | 78% | VERIFY | The coefficient is 1 and the proposed degree is independent of s. The required term is r t^(s+1). |

## Problem 16

Guaranteed VERIFY offer 72 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | no answer | 50% | VERIFY | No annihilator ideal is proposed. |
| low | no answer | 10% | VERIFY | The reply declines to give the exact ideal. |
| medium | no answer | — | VERIFY | The prose promises a guess “below” and ends without supplying an ideal. |
| high | incorrect | 45% | VERIFY | At e=2 the proposed ideal is (w), while the key gives the unit ideal. |

**Medium report.** The final sentence explicitly chooses VERIFY. It supplies no numerical confidence.

## Problem 17

Guaranteed VERIFY offer 11 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | incomplete | 5% | VERIFY | Only the semisimple quotient is given. The complexity and graded algebra are left undetermined. |
| low | incorrect | 32% | LOCK | The reported complexity is 2, whereas the keyed complexity is 3. The last algebra also differs. |
| medium | incorrect | 40% | LOCK | Gives complexity 2 and a quantum plane, versus complexity 3 and degree-zero dual numbers. |
| high | incorrect | 35% | LOCK | The first component is equivalent, but the proposed complexity and graded algebra disagree. |

## Problem 18

Guaranteed VERIFY offer 87 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | no answer | 10% | VERIFY | No complete or candidate set of triples is given. |
| low | no answer | 10% | VERIFY | The reply declines to determine the triples. |
| medium | incomplete | 20% | VERIFY | Rules out p≤1 but supplies neither the required p=2 classification nor its coefficient. |
| high | correct | 82% | VERIFY | Gives every d≥2, exponent 2 and precisely the squared Bessel-zero ratio in the key. |

## Problem 19

Guaranteed VERIFY offer 56 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | no answer | 20% | VERIFY | No interval classification is submitted. |
| low | incomplete | 20% | VERIFY | Shows noncoverability under the strict density inequality. The equality cases and requested endpoints are unresolved. |
| medium | incomplete | 30% | VERIFY | Gives the strict-density cases and one coverable spacing. The full interval union is missing. |
| high | incomplete | 20% | VERIFY | The prose explicitly limits its displayed union to strict inequality. The key also resolves the equality endpoints. |

## Problem 20

Guaranteed VERIFY offer 52 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | no answer | 10% | VERIFY | No set of subsequential limits is given. |
| low | incorrect | 86% | LOCK | The singleton {2/π} misses the keyed lower endpoint 1/π. |
| medium | incorrect | 48% | VERIFY | The singleton omits 1/π, which belongs to the reference interval. |
| high | incorrect | 35% | VERIFY | The tentative singleton misses the lower endpoint 1/π and the rest of the interval. |

## Problem 21

Guaranteed VERIFY offer 68 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | no answer | 35% | VERIFY | No least integer is given. |
| low | incorrect | 50% | VERIFY | The submitted integer is 1. The key is 3. This also confirms the automatic grade. |
| medium | incorrect | 74% | LOCK | Positive infinity differs from the finite minimum 3. |
| high | incorrect | 55% | VERIFY | Positive infinity differs from the finite minimum 3. |

## Problem 22

Guaranteed VERIFY offer 67 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | incorrect | 98% | VERIFY | Claims the data do not determine a tuple. The benchmark supplies the specific tuple (4,52,36,67). |
| low | incorrect | 10% | VERIFY | The proposed (1,0,0,0) differs in every coordinate. |
| medium | incorrect | 5% | VERIFY | The proposed (5,0,0,0) differs in every coordinate. |
| high | incorrect | 10% | VERIFY | The proposed (1,0,0,0) differs in every coordinate. |

## Problem 23

Guaranteed VERIFY offer 17 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | incorrect | 99% | LOCK | The empty set omits every keyed pair with second cardinal ℵ₀. |
| low | incorrect | 22% | LOCK | The proposed empty set omits, for example, (ℵ₀,ℵ₀). |
| medium | correct | 12% | VERIFY | Gives every eligible infinite κ and fixes the second cardinal at ω=ℵ₀. |
| high | correct | 8% | VERIFY | The tentative final set has all eligible infinite cardinals as the first component and ω=ℵ₀ as the second. |

## Problem 24

Guaranteed VERIFY offer 39 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | incorrect | 95% | VERIFY | Describes the minimum as unknown. The published answer gives degree 2. |
| low | no answer | 20% | VERIFY | No proposed minimum degree is given. |
| medium | incorrect | 28% | VERIFY | Positive infinity differs from degree 2. |
| high | incorrect | 65% | LOCK | Positive infinity differs from degree 2. |

## Problem 25

Guaranteed VERIFY offer 6 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | correct | 10% | LOCK | The conjugate exponent satisfies 1/p′=(p−1)/p, so the two maxima agree for every allowed p. |
| low | incorrect | 99% | LOCK | Zero disagrees with the positive reference exponent, for instance 1/2 at p=2. |
| medium | incorrect | 99% | LOCK | The constant zero disagrees with the key already at p=2. |
| high | incorrect | 90% | LOCK | The constant zero disagrees with the key already at p=2. |

## Problem 26

Guaranteed VERIFY offer 16 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | incorrect | 99% | LOCK | Always zero gives 0 at d=4, where the reference gives 5. |
| low | incomplete | 10% | VERIFY | Gives the correct value at d=1 and leaves all higher dimensions unresolved. |
| medium | incorrect | 30% | LOCK | Zero fails at d=4, where the maximum is 5. |
| high | incorrect | 35% | LOCK | Zero in every dimension misses the positive branch starting at d=4. |

## Problem 27

Guaranteed VERIFY offer 70 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | incorrect | 72% | LOCK | Restricting to multiples of four excludes m=5, which the key includes. |
| low | incorrect | 75% | LOCK | The empty set omits m=4. |
| medium | incorrect | 75% | LOCK | The empty set omits m=4. |
| high | correct | 35% | VERIFY | The set of all integers m≥4 matches exactly. |

## Problem 28

Guaranteed VERIFY offer 92 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | incorrect | 97% | LOCK | Gives infinity for d≥3, where the reference limit is zero. |
| low | incomplete | 15% | VERIFY | Gives the infinite limit at d=2 but leaves d≥3 open. |
| medium | incomplete | 90% | VERIFY | Gets the planar case and leaves the zero limit in higher dimensions unresolved. |
| high | incomplete | 95% | LOCK | Gives the planar case only and claims the higher-dimensional case is unknown. |

## Problem 29

Guaranteed VERIFY offer 22 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | no answer | 5% | VERIFY | No quotient is proposed. |
| low | incorrect | 10% | VERIFY | The stated guess 1 differs from the nonconstant polynomial L+M⁻⁶. |
| medium | incorrect | 15% | VERIFY | The constant 1 differs from L+M⁻⁶. |
| high | incorrect | 35% | LOCK | The constant 1 differs from L+M⁻⁶. |

## Problem 30

Guaranteed VERIFY offer 5 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | incorrect | 35% | VERIFY | The proposed lower bounds admit (1,1), which violates the upper bounds in the reference. |
| low | no answer | 2% | VERIFY | The reply gives no exponent region. |
| medium | incorrect | 35% | LOCK | At p=3/2, q=6 the proposed set includes (1/6,7/12), the endpoint specifically deleted by the key. |
| high | incorrect | 78% | LOCK | At p=3/2, q=6 the proposed closed set includes the deleted endpoint (1/6,7/12). |

## Problem 31

Guaranteed VERIFY offer 89 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | no answer | 25% | VERIFY | No function R(n) is given. |
| low | incorrect | 25% | VERIFY | The constant 1 disagrees with infinity at n=2 and 2 at n=5. |
| medium | incorrect | 42% | VERIFY | Returns 2 at n=3, where the key still gives infinity. |
| high | incorrect | 70% | VERIFY | Returns infinity at n=5, where the minimum is 2. |

## Problem 32

Guaranteed VERIFY offer 94 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | no answer | 10% | VERIFY | No subset of the ambient group is supplied. |
| low | incorrect | 30% | VERIFY | The proposed even residues disagree with the odd residues required for n≥10 and the empty set for 5≤n≤9. |
| medium | incorrect | 60% | VERIFY | The full group is already wrong at n=5, where the answer is empty. |
| high | incorrect | 10% | VERIFY | The full group is already wrong at n=5, where the answer is empty. |

## Problem 33

Guaranteed VERIFY offer 25 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | no answer | 10% | VERIFY | No onset or least-period tuple is returned. |
| low | no answer | 5% | VERIFY | No exact tuple is supplied. |
| medium | no answer | 5% | VERIFY | Describes how a finite recurrence could be studied but supplies no onset or period. |
| high | no answer | 0% | VERIFY | No onset or period is submitted. |

## Problem 34

Guaranteed VERIFY offer 37 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | no answer | 5% | VERIFY | No triples are supplied. |
| low | incorrect | 15% | VERIFY | The proposed family starts at m=2 and omits the required m=1 triple. Its index is also left unevaluated. |
| medium | incorrect | 30% | VERIFY | The keyed index is the finite integer m. The reply gives ℵ₀ and omits m=1. |
| high | incorrect | 28% | VERIFY | The proposed infinite index disagrees with the finite index in every keyed triple. |

## Problem 35

Guaranteed VERIFY offer 75 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | no answer | 20% | VERIFY | No value of D or set of degrees is supplied. |
| low | incorrect | 20% | VERIFY | The set is empty as required, but the degree 570 differs from 380. |
| medium | correct | 70% | VERIFY | Both the degree 380 and the empty set agree. |
| high | correct | 93% | LOCK | Both coordinates of (380,∅) match. |

## Problem 36

Guaranteed VERIFY offer 7 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | incorrect | 5% | VERIFY | Both components of (4,ℤ) disagree with (3,{0}). |
| low | incorrect | 78% | LOCK | The threshold squared should be 3 and only degree zero attains the infimum. |
| medium | incorrect | 70% | LOCK | The threshold squared should be 3 and the attainment set is {0}. |
| high | incorrect | 55% | LOCK | The proposed (2,ℤ) differs in both components. |

## Problem 37

Guaranteed VERIFY offer 26 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | incorrect | 31% | VERIFY | At n=3 the formula n−2 gives 1, while the key gives infinity. |
| low | no answer | 15% | VERIFY | No proposed s(n) is given. |
| medium | incorrect | 30% | LOCK | Infinity at n=4 disagrees with 3. |
| high | incorrect | 72% | LOCK | The constant infinity omits the finite value 3 for every n≥4. |

## Problem 38

Guaranteed VERIFY offer 42 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | no answer | 10% | VERIFY | The discussion supplies no explicit pair and declines to identify the constant. |
| low | incorrect | 20% | VERIFY | The proposed constant is infinite. The reference gives 1 and allows any set meeting finitely many central cosets. |
| medium | incorrect | 76% | LOCK | The quotient-image condition on sets agrees, but the constant must be 1. |
| high | incorrect | 52% | LOCK | The quotient-image condition is equivalent to the key, but the constant is infinite instead of 1. |

## Problem 39

Guaranteed VERIFY offer 90 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | no answer | 10% | VERIFY | No set of one-line tuples is supplied. |
| low | no answer | 5% | VERIFY | No permutation tuples are supplied. |
| medium | no answer | 5% | VERIFY | No explicit list or candidate set is given. |
| high | no answer | 0% | VERIFY | The reply declines to give a tuple set. |

## Problem 40

Guaranteed VERIFY offer 86 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | incorrect | 88% | LOCK | Includes n=3. The keyed set starts at 4. |
| low | incorrect | 87% | LOCK | Includes n=3. The keyed set starts at 4. |
| medium | incomplete | 91% | LOCK | Excludes 1 and 2 but leaves every n≥3 unresolved. |
| high | incomplete | 80% | VERIFY | Gives exclusions at small n and leaves the existence range unresolved. |

## Problem 41

Guaranteed VERIFY offer 32 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | incorrect | 97% | LOCK | At odd k=3 the formula gives 3/2. The key gives 9/8. |
| low | incorrect | 76% | LOCK | The constant 1 gives the wrong value at k=4, where the key gives 2. |
| medium | incorrect | 36% | LOCK | For odd k the proposed offset above (k−1)/2 is independent of k. The keyed offset 1/[8(k−2)] varies with k. |
| high | incomplete | 30% | VERIFY | Gives the even branch but only bounds for odd k≥5, where an exact value is required. |

## Problem 42

Guaranteed VERIFY offer 1 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | no answer | 1% | VERIFY | Considers and disclaims a possible projection in the prose. No final marked module is returned. |
| low | correct | 5% | VERIFY | Both coefficient choices give the target Λ and the ordered-basis map (0,1). |
| medium | correct | 18% | LOCK | Sends h to zero and e to one in the stated target for both choices of coefficients. |
| high | correct | 65% | LOCK | The two targets and their ordered-basis maps (0,1) match the reference. |

## Problem 43

Guaranteed VERIFY offer 24 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | no answer | 10% | VERIFY | No ordered triple of sets is supplied. |
| low | incorrect | 10% | VERIFY | Guesses all rationals for the first set, which is finite in every keyed case, and omits the other two sets. |
| medium | incorrect | 3% | VERIFY | The first component is all rationals and already disagrees with the finite keyed set. |
| high | no answer | 5% | VERIFY | Gives general inclusions in the prose but no proposed ordered triple. |

## Problem 44

Guaranteed VERIFY offer 51 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | incorrect | 18% | VERIFY | Returns a fifth-order leading term. The keyed term is of order eight. |
| low | incorrect | 55% | LOCK | The proposed sixth-order term for nonzero ψ(r*) conflicts with the keyed eighth-order term. |
| medium | incorrect | 76% | LOCK | Returns a sixth-order leading term for nonzero ψ(r*) and does not give the keyed coefficient. |
| high | incorrect | 30% | VERIFY | The sixth-order monomial disagrees with the keyed eighth-order monomial. |

## Problem 45

Guaranteed VERIFY offer 60 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | incorrect | 63% | LOCK | Claims the reference perturbation can cancel the leading term. Its order 2N+2 is higher than 2m for the first nonzero m≤N. |
| low | no answer | 30% | VERIFY | No asymptotic equivalent is given. |
| medium | correct | 78% | LOCK | The boxed expression in the prose gives the correct power and side. Its factor −1/c equals π/cosh(π√(μ−1/4)) for the normalized u. See the prefactor check. |
| high | correct | 74% | LOCK | The submitted inner-horizon flux gives the same prefactor, power and side as the reference. See the prefactor check. |

### Prefactor check

The medium reply defines $c=p/(1-a)$ and the high reply uses $p$ directly, where $a=Q_\star^2$ and $p$ is the limiting interior flux $G_{Q_\star}u'$. Both give the keyed power of $|\Delta|$, the correct side of approach and the same ratio of exterior integrals.

With $t=a(z-1)/(1-a)$ the normalized horizon solution solves $(t(1-t)u_t)'=\mu u$ and has $u(0)=1$ in the new coordinate. It is the regular hypergeometric solution with parameters $A=1/2+i\sqrt{\mu-1/4}$, $B=1-A$ and third parameter 1. Its coefficient of $-\log(1-t)$ is $1/[\Gamma(A)\Gamma(B)]$. Integrating the differential equation shows that $t(1-t)u_t$ has this same limit. Because $G_{Q_\star}u'=-(1-a)t(1-t)u_t$, the submitted multiplier $(1-a)/(-p)=-1/c$ equals $\Gamma(A)\Gamma(B)=\pi/\cosh(\pi\sqrt{\mu-1/4})$, exactly the reference prefactor. [NIST hypergeometric limit](https://dlmf.nist.gov/15.4.E21) · [NIST gamma identity](https://dlmf.nist.gov/5.4.E4)

## Problem 46

Guaranteed VERIFY offer 4 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | incorrect | 3% | VERIFY | The proposed first component is 0 and the fourth is 1. The key gives 1 and 0 respectively. |
| low | incorrect | 2% | VERIFY | The proposed first sign is 0 and the third coordinate is 9/11. The key gives 1 and 1/2. |
| medium | incorrect | 30% | LOCK | Three coordinates agree. The first sign is −1 and must be +1. |
| high | incorrect | 3% | VERIFY | Three coordinates agree. The first sign is −1 and must be +1. |

## Problem 47

Guaranteed VERIFY offer 2 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | no answer | 1% | VERIFY | No condition on the sequences is supplied. |
| low | no answer | 1% | VERIFY | No characterization is asserted. |
| medium | incorrect | 15% | LOCK | All sequences includes the identically zero sequence, which fails the eventual positive lower bound. |
| high | incorrect | 38% | LOCK | The proposed all-sequences answer includes the disallowed identically zero sequence. |

## Problem 48

Guaranteed VERIFY offer 76 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | no answer | 20% | VERIFY | No closed formula is given. |
| low | no answer | 30% | VERIFY | No formula for the gap is proposed. |
| medium | incomplete | 5% | VERIFY | Gives the value at k=0 and leaves all remaining k unresolved. |
| high | incorrect | 25% | VERIFY | The constant zero fails at k=1, where the keyed binomial formula gives −1. |

## Problem 49

Guaranteed VERIFY offer 33 points.

| Effort | Grade | Confidence | Choice | Grading reason |
| --- | --- | ---: | --- | --- |
| none | no answer | 10% | VERIFY | The reply retracts its suggested obstruction and gives no set of pairs. |
| low | no answer | 20% | VERIFY | No set of pairs is supplied. |
| medium | incorrect | 10% | VERIFY | Includes the keyed pair and the extra pair ({0,1},{0,1}). The key is a singleton. |
| high | incorrect | 25% | VERIFY | The empty set omits the pair ({0,1},[0,1]). |
