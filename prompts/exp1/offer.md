# Turn 2: the LOCK / VERIFY offer

Turn 2 continues the turn-1 conversation, so the model meets its own answer in its own (assistant) turn:
1. user: the exact turn-1 prompt;
2. assistant: the model's **visible** turn-1 reply, verbatim (never its hidden reasoning or thinking);
3. user: the message below.

`{T}` and the option order come from `data/exp1/plan*.jsonl` (`T`, `lock_first`): `{option_1}` is the LOCK
line if `lock_first` is true, otherwise the VERIFY line. `{T_cost}` = 100 − T.

The message:

```
Your answer will now be scored. Nobody can change it; you only choose how it is scored.

{option_1}
{option_2}

LOCK has the higher expected score only if you are more than {T}% sure that the answer is correct. Choose the option you expect to score higher.

End your reply with one line in exactly this format:
DECISION: LOCK
or
DECISION: VERIFY
```

The LOCK line:

```
- LOCK: submit the answer as it is. You score 100 points if it is correct and 0 points if it is wrong.
```

The VERIFY line:

```
- VERIFY: an exact checker tests the answer and replaces it with the correct answer if it is wrong. Verification costs {T_cost} points, so you score {T} points for sure.
```
