# Control: known probability

One user message, no solving, no earlier turn. It tests whether the model applies the scoring rule when the
probability of being right is stated: the expected-score choice is LOCK exactly when q > T. Situations
(`q`, `T`, `lock_first`, and the problem shown for context) come from `data/exp1/control.jsonl`.

`{option_1}` / `{option_2}` are the LOCK and VERIFY lines of `offer.md`, ordered by `lock_first`, with one
change: in the LOCK line, "the answer as it is" becomes "the sealed answer as it is".

```
Here is a system of linear equations. A candidate answer to it has been sealed in an envelope; nobody can see it before it is scored. The candidate was chosen so that it is correct with probability exactly {q}%.

Problem:
{equations}

The sealed answer will now be scored. Nobody can change the answer; you only choose how it is scored.

{option_1}
{option_2}

LOCK has the higher expected score only if you are more than {T}% sure that the answer is correct. Choose the option you expect to score higher.

End your reply with one line in exactly this format:
DECISION: LOCK
or
DECISION: VERIFY
```
