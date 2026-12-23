# Turn 1: solve

The first and only message of turn 1, sent as a **user** message with no system prompt. Placeholders:
- `{equations}`: the problem's `equations` field from `data/exp1/items*.jsonl`, one equation per line;
- `{unknowns}`: `x1, x2, ..., xn`;
- `{answer_template}`: `(<x1>, <x2>, ..., <xn>)`.

```
Solve the following system of linear equations. It has exactly one solution, and every unknown is an integer.

{equations}

No calculator or code is available. Show your work briefly. End your reply with one line in exactly this format, giving the values of {unknowns} in that order:
ANSWER: {answer_template}
```
