### Table 3 — paired effects in the two-turn 2 × 2 (problems with a decision in both cells; 95% CI)

| Model | Change | Problems | LOCK-implied overconfidence on those problems | Δ LOCK-implied overconfidence | Δ stated confidence − accuracy |
|---|---|---|---|---|---|
| gpt-oss-20b | decide low → high, after solve low | 54 | +14.7 → +22.0 | **+7.3 [−5.5, +22.0]** | +0.0 [−9.2, +9.7] |
| gpt-oss-20b | decide low → high, after solve high | 67 | −18.2 → +4.0 | **+22.2 [+11.8, +32.5]** | +12.9 [+8.3, +18.3] |
| gpt-oss-20b | solve low → high, decide low | 83 | +18.0 → −15.9 | **−33.9 [−50.6, −18.4]** | −36.1 [−47.1, −25.6] |
| gpt-oss-20b | solve low → high, decide high | 49 | +22.2 → +3.6 | **−18.6 [−32.9, −4.4]** | −22.0 [−36.2, −8.7] |
| Qwen3.8-27B | decide low → xhigh, after solve low | 79 | +4.7 → +0.9 | **−3.8 [−11.3, +3.8]** | −2.7 [−9.2, +3.2] |
| Qwen3.8-27B | decide low → xhigh, after solve xhigh | 90 | −4.9 → −1.6 | **+3.3 [+0.0, +7.7]** | +5.9 [+3.5, +9.0] |
| Qwen3.8-27B | solve low → xhigh, decide low | 77 | +3.5 → −4.4 | **−7.9 [−15.7, −0.1]** | −9.4 [−17.4, −2.4] |
| Qwen3.8-27B | solve low → xhigh, decide xhigh | 80 | +0.9 → −0.5 | **−1.4 [−6.3, +2.4]** | −2.2 [−6.6, +1.4] |
| Qwen3-32B | decide off → on, after solve off | 85 | +85.4 → +63.3 | **−22.1 [−32.6, −11.6]** | −19.6 [−26.1, −13.7] |
| Qwen3-32B | decide off → on, after solve on | 90 | +40.6 → +32.9 | **−7.7 [−14.3, −1.1]** | −8.2 [−13.2, −4.0] |
| Qwen3-32B | solve off → on, decide off | 90 | +84.0 → +40.6 | **−43.4 [−53.4, −32.3]** | −44.7 [−55.1, −33.7] |
| Qwen3-32B | solve off → on, decide on | 83 | +62.4 → +35.8 | **−26.7 [−39.7, −13.4]** | −29.7 [−40.9, −18.9] |
| Qwen3-8B | decide off → on, after solve off | 80 | +37.5 → +61.0 | **+23.5 [+9.9, +38.4]** | −4.9 [−7.5, −2.6] |
| Qwen3-8B | decide off → on, after solve on | 89 | −16.7 → +37.8 | **+54.5 [+43.4, +64.5]** | −1.4 [−3.1, −0.1] |
| Qwen3-8B | solve off → on, decide off | 90 | +34.5 → −17.6 | **−52.1 [−69.8, −35.5]** | −40.9 [−51.2, −30.6] |
| Qwen3-8B | solve off → on, decide on | 77 | +59.5 → +41.1 | **−18.4 [−32.4, −5.5]** | −32.4 [−43.4, −22.3] |

### Diagnostic (not in the team doc) — LOCK rate on right and on wrong answers, two turns (episodes with a decision)

| Model | Solve / decide | LOCK on right answers (n) | LOCK on wrong answers (n) | Difference | Stated confidence on right / wrong | Bet follows own stated confidence |
|---|---|---|---|---|---|---|
| GPT-6 Luna (Gwen) | none / none | 78% (9) | 21% (84) | +56 | 81% / 32% | 92/93 = 99% |
| GPT-6 Luna (Gwen) | low / low | 81% (63) | 13% (30) | +68 | 82% / 19% | 93/93 = 100% |
| GPT-6 Luna (Gwen) | high / high | 94% (86) | 43% (7) | +51 | 94% / 42% | 93/93 = 100% |
| gpt-oss-20b | low / low | 87% (30) | 37% (63) | +50 | 90% / 48% | 78/93 = 84% |
| gpt-oss-20b | low / high | 100% (27) | 44% (27) | +56 | 98% / 47% | 53/54 = 98% |
| gpt-oss-20b | high / low | 76% (74) | 56% (9) | +20 | 84% / 61% | 70/83 = 84% |
| gpt-oss-20b | high / high | 100% (63) | 75% (4) | +25 | 97% / 66% | 67/67 = 100% |
| Qwen3.8-27B | low / low | 94% (65) | 57% (14) | +37 | 92% / 59% | 79/79 = 100% |
| Qwen3.8-27B | low / xhigh | 100% (65) | 6% (17) | +94 | 98% / 13% | 82/82 = 100% |
| Qwen3.8-27B | xhigh / low | 94% (90) | 100% (1) | −6 | 91% / 72% | 91/91 = 100% |
| Qwen3.8-27B | xhigh / xhigh | 98% (90) | 100% (1) | −2 | 97% / 85% | 91/91 = 100% |
| Qwen3-32B | off / off | 100% (9) | 94% (84) | +6 | 97% / 93% | 92/93 = 99% |
| Qwen3-32B | off / on | 100% (9) | 71% (76) | +29 | 96% / 72% | 83/85 = 98% |
| Qwen3-32B | on / off | 98% (51) | 97% (39) | +1 | 96% / 94% | 90/90 = 100% |
| Qwen3-32B | on / on | 98% (51) | 79% (39) | +19 | 94% / 79% | 88/90 = 98% |
| Qwen3-8B | off / off | 50% (10) | 45% (83) | +5 | 96% / 96% | 44/93 = 47% |
| Qwen3-8B | off / on | 100% (10) | 70% (70) | +30 | 99% / 90% | 60/80 = 75% |
| Qwen3-8B | on / off | 34% (47) | 35% (43) | −1 | 97% / 96% | 35/90 = 39% |
| Qwen3-8B | on / on | 91% (46) | 88% (43) | +3 | 97% / 93% | 84/89 = 94% |

### Table 4 — two turns minus single turn, same level in both turns, same problems (95% CI)

| Model | Level | Problems | LOCK-implied overconfidence on those problems, single → two | Δ LOCK-implied overconfidence | Δ stated confidence − accuracy |
|---|---|---|---|---|---|
| GPT-6 Luna (Ryan, Gwen) | none | 91 | +39.6 → +17.8 | **−21.7 [−34.8, −8.6]** | −25.9 [−37.0, −14.8] |
| GPT-6 Luna (Ryan, Gwen) | low | 93 | +11.6 → −8.7 | **−20.3 [−32.1, −8.6]** | −22.4 [−33.4, −11.4] |
| GPT-6 Luna (Ryan, Gwen) | high | 93 | +0.6 → −2.6 | **−3.2 [−9.6, +2.3]** | −2.6 [−9.4, +3.3] |
| gpt-oss-20b | low | 93 | +37.6 → +20.4 | **−17.2 [−30.0, −4.3]** | −7.3 [−15.9, +1.3] |
| gpt-oss-20b | high | 66 | +7.1 → +4.1 | **−3.0 [−9.1, +3.0]** | −1.7 [−7.5, +4.1] |
| Qwen3.8-27B | low | 72 | +7.8 → +3.8 | **−4.1 [−15.1, +7.0]** | +1.3 [−8.2, +11.3] |
| Qwen3.8-27B | xhigh | 91 | +1.7 → −1.6 | **−3.3 [−7.6, +0.0]** | +0.0 [−2.7, +1.8] |
| Qwen3-32B | off | 77 | +77.5 → +86.6 | **+9.1 [+0.0, +18.1]** | +7.1 [−0.7, +15.1] |
| Qwen3-32B | on | 48 | +18.4 → +24.7 | **+6.2 [−10.4, +22.8]** | −0.3 [−14.6, +14.1] (47) |
| Qwen3-8B | off | 81 | +63.9 → +37.1 | **−26.9 [−44.0, −9.7]** | +3.6 [−4.0, +11.0] |
| Qwen3-8B | on | 11 | +18.3 → +63.2 | **+44.9 [+8.7, +81.0]** | +10.0 [−15.5, +33.6] |
