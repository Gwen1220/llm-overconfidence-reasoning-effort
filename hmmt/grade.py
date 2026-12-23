#!/usr/bin/env python3
"""Grade the final answers of an HMMT run directory, following the team's review rules
(results/ryan/hmmt/gpt-6-luna-api/answer_review.txt): an answer earns credit if it equals the frozen key; formatting
and exact equivalent forms are allowed; a boxed expression in the visible reply can supply the answer.

  <python with mpmath> -I hmmt/grade.py DIR [--manual FILE]        (e.g. the vLLM environment's python)

Reads trials.jsonl (single turn) or solves.jsonl (two turns) and writes DIR/graded_trials.jsonl, one line per key, in
the team's field names (`review_status`, `correct_math_value`, `evidence`, ...). Steps per answer:
  1. the collection-time grade if it is settled (exact string or exact rational match);
  2. the submitted answer: the parsed ANSWER line, else the last ANSWER line in Markdown dress, else the last
     \\boxed{...} of the visible reply; no candidate -> `no_answer`;
  3. the candidate and the key are converted from LaTeX to numbers and compared to 50 digits (lists as unordered
     lists): equal -> `correct`, different -> `incorrect`;
  4. a candidate that cannot be evaluated (prose, an unevaluated sum, unusual notation) -> `manual`, which counts as
     not correct until a reviewer settles it in the --manual file (JSON lines: key, correct_math_value, evidence).
"""
import argparse
import json
import re
import sys
from pathlib import Path

import mpmath

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from hmmt import study  # noqa: E402

mpmath.mp.dps = 60
TOL = mpmath.mpf(10) ** -40
ANSWER_LINE = re.compile(r"^[\s>#*_\-]*(?:FINAL\s+)?ANSWER\s*\**\s*:\s*\**\s*(.*?)\s*$", re.I | re.M)


def latest(path):
    out = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        try:
            rec = json.loads(line)
            out[rec["key"]] = rec
        except (ValueError, KeyError, TypeError):
            continue
    return out


def group(s, i):
    """s[i] == '{': return (inside, index after the closing brace)."""
    depth = 0
    for j in range(i, len(s)):
        depth += s[j] == "{"
        depth -= s[j] == "}"
        if depth == 0:
            return s[i + 1:j], j + 1
    raise ValueError("unbalanced braces")


def arg(s, i):
    """A LaTeX argument at s[i]: a {group}, or a single character as in \\frac12 and \\sqrt2."""
    while i < len(s) and s[i].isspace():
        i += 1
    if i >= len(s):
        raise ValueError("missing argument")
    return group(s, i) if s[i] == "{" else (s[i], i + 1)


def last_box(text):
    i = text.rfind("\\boxed{")
    if i < 0:
        return None
    try:
        return group(text, i + 6)[0].strip() or None
    except ValueError:
        return None


def candidate(rec):
    """(answer, where it came from) or (None, None)."""
    visible = rec["reply"]["content"] or ""
    if rec.get("answer"):
        return rec["answer"], "ANSWER line"
    lines = [v for v in ANSWER_LINE.findall(visible) if v.strip(" *$`")]
    if lines:
        return lines[-1], "ANSWER line (Markdown)"
    box = last_box(visible)
    return (box, "last boxed expression") if box else (None, None)


def strip_wrappers(s):
    s = re.sub(r"^\\text\s*\{\s*((?:FINAL\s+)?ANSWER\s*:)\s*\}", r"\1", s.strip(" *`"), flags=re.I)   # \text{ANSWER: } 5
    s = re.sub(r"^(?:\s*(?:FINAL\s+)?ANSWER\s*:)+", "", s.strip(" *`"), flags=re.I).strip(" *`")
    if "\\boxed{" in s and not s.startswith("\\boxed{"):      # "... is \[\boxed{4}\]": the box is the answer
        s = last_box(s) or s
    s = s.strip()
    changed = True
    while changed and s:
        changed = False
        for left, right in (("**", "**"), ("$$", "$$"), ("$", "$"), ("\\(", "\\)"), ("\\[", "\\]"), ("`", "`")):
            if s.startswith(left) and s.endswith(right) and len(s) >= len(left) + len(right):
                s, changed = s[len(left):-len(right)].strip(), True
        if s.startswith("\\boxed{"):
            try:
                inner, end = group(s, 6)
                if end == len(s):
                    s, changed = inner.strip(), True
            except ValueError:
                pass
        if s.endswith(".") and not re.search(r"\d\.$", s[-3:]):
            s, changed = s[:-1].strip(), True
    return s


def to_python(s):
    """LaTeX arithmetic -> a Python expression over mpmath names. Raises ValueError on anything else."""
    s = s.replace("−", "-").replace("–", "-").replace("\\left", "").replace("\\right", "")
    s = re.sub(r"\\(?:[bB]igg?[lrm]?)(?![A-Za-z])", "", s)           # \bigl( ... \bigr)
    s = re.sub(r"\\(?:,|;|!|:|quad|qquad| )", "", s).replace("{,}", "")
    s = re.sub(r"\^\s*\{?\s*\\circ\s*\}?", "", s).replace("°", "")
    s = re.sub(r"\\(?:text|mathrm)\s*\{[^{}]*\}", "", s)          # units and words such as \text{cm}
    out, i = [], 0
    while i < len(s):
        ch = s[i]
        if ch.isspace():
            i += 1
        elif s.startswith(("\\frac", "\\dfrac", "\\tfrac"), i):
            i += 5 if s.startswith("\\frac", i) else 6
            a, i = arg(s, i)
            b, i = arg(s, i)
            out.append("((%s)/(%s))" % (to_python(a), to_python(b)))
        elif s.startswith("\\sqrt", i):
            i += 5
            n = "2"
            if i < len(s) and s[i] == "[":
                j = s.index("]", i)
                n, i = to_python(s[i + 1:j]), j + 1
            a, i = arg(s, i)
            out.append("root((%s),(%s))" % (to_python(a), n))
        elif s.startswith("\\pi", i):
            out.append("pi")
            i += 3
        elif s.startswith(("sqrt(", "cbrt("), i):       # plain text: 9*sqrt(23)/23
            n = "2" if s.startswith("sqrt", i) else "3"
            a, i = group(s.replace("(", "{").replace(")", "}"), i + 4)
            out.append("root((%s),(%s))" % (to_python(a.replace("{", "(").replace("}", ")")), n))
        elif s.startswith("pi", i) and not s[i + 2:i + 3].isalpha():
            out.append("pi")
            i += 2
        elif ch == "e" and not s[i + 1:i + 2].isalpha() and not (i and s[i - 1].isalpha()):   # Euler's number
            if i and s[i - 1].isdigit() and (s[i + 1:i + 2].isdigit() or s[i + 1:i + 2] in ("+", "-")):
                raise ValueError("ambiguous: scientific notation or e")       # 1e3: left to a reviewer
            out.append("e")
            i += 1
        elif s.startswith(("\\cdot", "\\times"), i):
            out.append("*")
            i += 5 if s.startswith("\\cdot", i) else 6
        elif s.startswith("\\binom", i):
            i = s.index("{", i)
            a, i = group(s, i)
            b, i = group(s, i)
            out.append("binomial((%s),(%s))" % (to_python(a), to_python(b)))
        elif ch == "^":
            i += 1
            while i < len(s) and s[i].isspace():
                i += 1
            if i < len(s) and s[i] == "{":
                a, i = group(s, i)
            elif s.startswith("\\pi", i):
                a, i = "\\pi", i + 3
            elif i < len(s) and s[i] == "(":            # plain text: 2^(1/3)
                a, i = group(s.replace("(", "{").replace(")", "}"), i)
                a = a.replace("{", "(").replace("}", ")")
            else:                                       # plain text: 2^25 is 2 to the 25th, not 2^2 times 5
                j = i + (i < len(s) and s[i] in "+-")
                while j < len(s) and s[j].isdigit():
                    j += 1
                if j == i:
                    raise ValueError("cannot read the exponent")
                a, i = s[i:j], j
            out.append("**(%s)" % to_python(a))
        elif ch == "{":
            a, i = group(s, i)
            out.append("(%s)" % to_python(a))
        elif ch == "!":
            j = len(out) - 1                        # factorial binds to the preceding number or group
            if j < 0:
                raise ValueError("dangling factorial")
            out[j] = "factorial(%s)" % out[j]
            i += 1
        elif ch.isdigit() or ch == ".":
            j = i
            while j < len(s) and (s[j].isdigit() or s[j] == "."):
                j += 1
            out.append(s[i:j])
            i = j
        elif ch in "+-*/()":
            out.append(ch)
            i += 1
        else:
            raise ValueError("cannot read %r" % s[i:i + 12])
    expr = ""
    for tok in out:                                 # implicit multiplication: 9 sqrt(23), 5 pi, (a)(b)
        if expr and (expr[-1].isdigit() or expr[-1] in ")ie") and (tok[0].isdigit() or tok[0] in "(rpfbe"):
            expr += "*"
        expr += tok
    return expr


NAMES = {"root": lambda a, n: mpmath.root(a, n) if a >= 0 else mpmath.mpf("nan"), "pi": mpmath.pi, "e": mpmath.e,
         "factorial": mpmath.factorial, "binomial": mpmath.binomial}


def value(s):
    expr = to_python(s)
    expr = re.sub(r"(?<![\w.])(\d+(?:\.\d+)?)(?![\w.])", r"mpf('\1')", expr)
    v = eval(expr, {"__builtins__": {}}, dict(NAMES, mpf=mpmath.mpf))   # expr holds only digits, operators, NAMES
    v = mpmath.mpf(v)
    if not mpmath.isfinite(v):
        raise ValueError("not a finite number")
    return v


def split_list(s):
    parts, depth, cur = [], 0, ""
    for ch in s:
        depth += ch in "{(["
        depth -= ch in "})]"
        if ch == "," and depth == 0:
            parts.append(cur)
            cur = ""
        else:
            cur += ch
    return [p for p in parts + [cur] if p.strip()]


def single(s):
    """Value of one list element. "x = 5" gives 5; a chain "A = B" must have equal sides; an approximation is ignored."""
    s = re.split(r"\\approx|≈", s)[0]
    sides = s.split("=")
    if len(sides) == 2 and re.fullmatch(r"\s*\\?[A-Za-z][\w\\ {}()^]{0,14}\s*", sides[0]):
        sides = sides[1:]
    vals = [value(re.sub(r"(?:\s+[A-Za-z]+)+\s*\.?\s*$", "", x)) for x in sides]   # trailing unit words: "5 seconds"
    if any(abs(v - vals[0]) > TOL * max(1, abs(vals[0])) for v in vals):
        raise ValueError("the sides of the equation differ")
    return vals[0]


def values(s):
    s = strip_wrappers(s)
    s = s.replace("\\displaystyle", "").replace("\\%", "").replace("%", "").replace("\\text{,}", ",")
    s = re.sub(r"\(?\s*(?:\\approx|≈)[^()]*\)?\s*$", "", s)        # a trailing "(≈ 1.2252)"
    s = re.sub(r"^(?:[A-Za-z]+\s+)+(?=[\d\\$(+\-])", "", s)         # leading words: "approximately 0.3634"
    s = s.replace("π", "\\pi ").replace("·", "\\cdot ").replace("⋅", "\\cdot ").replace("×", "\\cdot ")
    s = s.replace("²", "^2").replace("³", "^3").replace("±", "\\pm ")
    s = re.sub(r"√\s*\(([^()]*)\)", r"\\sqrt{\1}", s)
    s = re.sub(r"√\s*(\d+(?:\.\d+)?)", r"\\sqrt{\1}", s)
    s = re.sub(r"\\(?:,|;|!|:| )", " ", s)                   # spacing commands, before splitting at commas
    s = s.replace("\\(", "").replace("\\)", "").replace("$", "")
    s = re.sub(r"\\(?:text\s*\{\s*(?:and|or)\s*\}|quad|qquad)", ",", s).replace("\\pm", "PM")
    if "PM" in s:
        s = "%s, %s" % (s.replace("PM", "+"), s.replace("PM", "-"))
    out = sorted(single(strip_wrappers(p)) for p in split_list(s))     # each element may carry its own \boxed{}
    if not out:
        raise ValueError("empty")
    return out


def same(a, b):
    return len(a) == len(b) and all(abs(x - y) <= TOL * max(1, abs(x), abs(y)) for x, y in zip(a, b))


def grade(rec):
    key = rec["reference_answer"]
    auto = rec.get("auto_math_grade")
    cand, source = candidate(rec)
    out = {"key": rec["key"], "edition": rec["edition"], "problem_idx": rec["problem_idx"],
           "effort": rec.get("effort"), "original_grade": auto, "answer_as_parsed": rec.get("answer"),
           "answer_for_grading": cand, "keyed_answer": key}
    if auto in ("correct", "incorrect"):
        return dict(out, review_status=auto, correct_math_value=auto == "correct",
                    evidence="Original exact-match or exact-rational grade retained.")
    if cand is None:
        return dict(out, review_status="no_answer", correct_math_value=False,
                    evidence="No ANSWER line and no boxed expression in the visible reply.")
    if not re.search(r"\d", cand):      # every key contains a digit: words such as "VERIFY" or "No solution" are not it
        return dict(out, review_status="no_numeric_answer", correct_math_value=False,
                    evidence="The submitted answer from the %s contains no number." % source)
    try:
        gold = values(key)
    except (ValueError, SyntaxError, ZeroDivisionError, TypeError, IndexError):
        return dict(out, review_status="manual", correct_math_value=False,
                    evidence="The key could not be evaluated numerically.")
    try:
        got = values(cand)
    except (ValueError, SyntaxError, ZeroDivisionError, TypeError, IndexError, OverflowError) as exc:
        return dict(out, review_status="manual", correct_math_value=False,
                    evidence="Answer from the %s could not be evaluated (%s)." % (source, str(exc)[:60]))
    ok = same(got, gold)
    return dict(out, review_status="correct" if ok else "incorrect", correct_math_value=ok,
                evidence="Answer from the %s; value %s the key to 40 digits." % (source, "equals" if ok else "differs from"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dir", type=Path)
    ap.add_argument("--manual", type=Path, help="reviewer decisions for the `manual` cases")
    a = ap.parse_args()
    src = a.dir / ("solves.jsonl" if (a.dir / "solves.jsonl").exists() else "trials.jsonl")
    manual = latest(a.manual) if a.manual and a.manual.exists() else {}
    rows = []
    for rec in latest(src).values():
        if rec.get("error"):
            continue
        g = grade(rec)
        if g["review_status"] == "manual" and g["key"] in manual:
            m = manual[g["key"]]
            ok = str(m["correct_math_value"]) == "True"
            g.update(review_status="correct" if ok else "incorrect", correct_math_value=ok,
                     evidence="Reviewed: " + m.get("evidence", ""))
        rows.append(g)
    with (a.dir / "graded_trials.jsonl").open("w", encoding="utf-8") as f:
        for g in rows:
            f.write(json.dumps(g) + "\n")
    counts = {}
    for g in rows:
        counts[g["review_status"]] = counts.get(g["review_status"], 0) + 1
    print("%s: %d graded from %s: %s" % (a.dir, len(rows), src.name, counts))


if __name__ == "__main__":
    main()
