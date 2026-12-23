# How published papers set and compare reasoning effort — literature check of 2026-11-22

A subagent ran about 37 web searches and page fetches. **[V]** means it read the arXiv abstract or HTML page.
**UNVERIFIED** means it did not. Verify against the source before citing (`CLAUDE.md` → Scientific hygiene).

## Papers

| Paper | Effort method | Models | Levels | Cross-model comparison | Manip. check | Finding relevant to us |
|---|---|---|---|---|---|---|
| Gema et al. 2025, *Inverse Scaling in Test-Time Compute*, 2507.14417 [V] | **Controlled:** the prompt states a budget plus a keyword ("think / think harder / ultrathink … YOU MUST USE ALL …"); o-series use native low/med/high; budget 0 = thinking off, or a prefilled empty `<think></think>`. **Natural:** no budget, 5 samples per item, ranked by length | Claude 3.7 Sonnet, Sonnet 4, Opus 4; o3-mini, o4-mini, o3; R1, Qwen3-32B, QwQ-32B | 0, 1024, 2048, 4096 (up to 16384) | same integer budget for all non-OpenAI models; o-series by level name | partial (length rises with budget, not linearly) | inverse scaling in both setups; natural overthinking often worse than controlled |
| Mei et al. 2025, 2506.18183 [V] | o3-mini native effort; Claude thinking budget set to estimated token equivalents of o3-mini's levels | o3-mini, Claude 3.7 Sonnet | low / med / high | token-matched (estimated) | no | more reasoning raised overconfidence on hard or saturated sets (o3-mini ECE about +7 points from low to high) |
| Lacombe et al. 2025, 2508.15050 [V] | Gemini `thinkingBudget` sweep | Gemini 2.5 Flash | 0–24,576 | one model | no | overconfidence +6% → +21.3% |
| Kirichenko et al. 2025, AbstentionBench, 2506.09038 [V] | budget forcing (s1); o1 effort | s1.1-32B, R1-Distill-Llama-70B, o1 | 512–4096; low/med/high | per model | – | more budget raises accuracy but not abstention |
| Yoon et al. 2025, 2505.14489 [V] | CoT truncated at 0–100%; "Wait" forcing | R1-Distill, QwQ, GLM-Z1, EXAONE-Deep, Qwen3 think vs no-think | fractions of the CoT | within family | – | calibration improves along the natural CoT; forced extension does not necessarily help |
| Ferrer et al. 2026, 2603.29559 [V] | gpt-oss native effort | gpt-oss-120b | low / med / high | – | no | ECE changes by at most 0.009 across levels (easy grading task) |
| Hu & Wang 2026, *Effort as Ceiling, Not Dial*, 2605.16938 [V] | gpt-oss native effort, T = 0 | gpt-oss-20b / 120b | low / med / high | – | yes | high/low token fold change ≈ 1.0 on arithmetic. **Not replicated in our pilot:** gpt-oss-20b medians 503 → 1,250 (n = 3) and 932 → 3,065 (n = 4) |
| Madur et al. 2026, 2605.04488 [V] | each provider's lightest thinking setting vs off | Sonnet 4.6, GPT-5.5, Gemini 3 Flash, DeepSeek-V3.1, Qwen3.5-397B | 1 level vs off | per provider; "not fully comparable across providers" | yes | thinking tokens range from 33 to 2,639 (~80×) at nominally similar settings |
| Ballon et al. 2025, 2502.15631 [V] | native effort | o1-mini, o3-mini (m) / (h) | 2 | realized tokens | yes | accuracy falls with chain length within a model, controlling for difficulty |
| Muennighoff et al. 2025, *s1*, 2501.19393 [V] | budget forcing vs prompting for a token count | s1-32B | – | – | yes | prompted counts give only about 40% control |
| Wu et al. 2025, 2507.14419 [V] | analysis of budget forcing | – | – | – | – | the scaling comes mostly from truncation; "Wait" makes the model oscillate |
| Ghosal et al. 2025, 2506.04210 [V] | "Wait" extension | – | – | – | – | accuracy non-monotonic in length; extra thinking raises variance |
| Ma et al. 2025, *NoThinking*, 2504.09858 [V] | prefilled end of thinking; `max_tokens` budget | R1-Distill-Qwen 7B / 14B / 32B | token-matched | token-matched | yes | thinking runs get truncated more often |
| Aggarwal & Welleck 2025, *L1*, 2503.04697 [V] | LCPO RL on "Think for N tokens." | DeepScaleR-1.5B → L1-Exact / Max | trained 100–4000; evaluated 512–3600 | – | yes | length error about 3% on math, 21–40% off-domain; s1 truncation "severely degrades" accuracy |
| *Broken Chains*, 2602.14444 [V] | truncated chains | DeepSeek-V3.2 | 50% budget | – | – | 53% with no reasoning vs 17% at a 50% budget: partial chains mislead |
| Verma 2026, 2611.10845 [V] | prompted token budget | Qwen3-8B, Qwen3-30B-A3B | 256 / 512 / 1024 | – | yes | requested 256 → 433 tokens, 1024 → 735; recommends hard caps and reporting the share capped |

## What the documentation says

- **gpt-oss card (2508.10925) [V]:** effort is set in the system prompt ("Reasoning: low"); average CoT length rises with level. AIME24 for 20b: 42.1 / 80.0 / 92.1 at low / medium / high.
- **Qwen3 report (2505.09388) [V]:** the thinking budget is **not trained**. It stops the thinking and inserts "Considering the limited time by the user, I have to give the solution based on the thinking directly now.</think>".
- **Qwen3.8-27B (HF card):** levels xhigh (default), medium, low; no per-level token data; sampling T = 1.0, top_p 0.95, top_k 20 at every level.
- **Seed-OSS-36B (HF card):** "extensively trained" on budgets in multiples of 512; recommended T = 1.1, top_p 0.95.
- **Claude effort docs:** "a behavioral signal, not a strict token budget"; levels are calibrated differently across versions.

## Synthesis

- **No paper establishes effort equivalence across model families.** Defensible claims are within-model; cross-model
  comparisons rest on the sign and shape of within-model effects, with realized tokens as a descriptor.
- **Truncation and forced extension behave differently from trained or natural effort** (Wu; Ghosal; L1; *Broken
  Chains*). No paper compares native effort with budget forcing at matched realized tokens; that gap is open.
- **Reporting is weak in the field.** Report per cell: median and IQR of thinking tokens, the share hitting the cap,
  and the share with empty thinking. Set caps above the 99th percentile. Fix sampling within a model.
- **Realized length is not a causal variable** (it marks difficulty and failing attempts). The manipulated level is.
- **"Off" modes are a different mode,** not the bottom of the dial; report them separately.
- **Prior calibration results conflict** (Mei, Lacombe, AbstentionBench vs Ferrer, Yoon), so a null result would not
  be surprising.
- Not verified: QuantSightBench (2604.15859), ConfidenceBench (2607.20526).
