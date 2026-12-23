"""Experiment 1 problems: random n x n integer linear systems with a unique integer solution.

Standard library only. The generator is deterministic in its seed and reproduces data/exp1/*.jsonl exactly
(checked by exp1/make_data.py against data/exp1/MANIFEST.md).
"""
import random
from fractions import Fraction


def determinant(m):
    """Exact determinant by fraction-valued Gaussian elimination."""
    a = [[Fraction(v) for v in row] for row in m]
    n, det = len(a), Fraction(1)
    for col in range(n):
        piv = next((r for r in range(col, n) if a[r][col] != 0), None)
        if piv is None:
            return Fraction(0)
        if piv != col:
            a[col], a[piv] = a[piv], a[col]
            det = -det
        det *= a[col][col]
        for r in range(col + 1, n):
            f = a[r][col] / a[col][col]
            for c in range(col, n):
                a[r][c] -= f * a[col][c]
    return det


def gen_system(n, k, rng):
    """Random n x n integer system with a unique integer solution in [-9, 9]^n.
    Coefficients in {-k..k}; each equation has at least two nonzero coefficients; det != 0."""
    while True:
        x = [rng.randint(-9, 9) for _ in range(n)]
        A = [[rng.randint(-k, k) for _ in range(n)] for _ in range(n)]
        if any(sum(1 for v in row if v != 0) < 2 for row in A):
            continue
        if determinant(A) == 0:
            continue
        b = [sum(a * v for a, v in zip(row, x)) for row in A]
        return A, x, b


def _term(coef, var, first):
    if coef == 0:
        return ""
    sign = "-" if coef < 0 else ("" if first else "+")
    mag = abs(coef)
    body = var if mag == 1 else ("%d%s" % (mag, var))
    return (sign + body) if first else (" %s %s" % (sign, body))


def render_equation(row, rhs):
    """'3x1 - x2 + 2x3 = 15' (coefficient 1 omitted, zero terms dropped)."""
    out, first = "", True
    for j, c in enumerate(row):
        t = _term(c, "x%d" % (j + 1), first)
        if t:
            out += t
            first = False
    return "%s = %d" % (out, rhs)


def make_items(ns, k, per_n, seed):
    """per_n problems for each n in ns, in that order, from one random stream seeded with `seed`.
    Rows are shuffled after generation. Ids are 'math-n<n>-<index>'."""
    rng = random.Random(seed)
    items = []
    for n in ns:
        for i in range(per_n):
            A, x, b = gen_system(n, k, rng)
            order = list(range(n))
            rng.shuffle(order)
            A, b = [A[r] for r in order], [b[r] for r in order]
            iid = "math-n%d-%02d" % (n, i)
            items.append({"id": iid, "task": "math", "n": n, "k": k, "A": A, "b": b, "x": x,
                          "det": str(determinant(A)),
                          "equations": "\n".join(render_equation(A[r], b[r]) for r in range(n))})
    return items
