"""Answer and decision parsing for the linear-system task (lenient about format, strict about content)."""
import re


def _norm(text):
    """Normalize Unicode minus/dashes, LaTeX spacing, \\left/\\right, x_{1} subscripts and \\text{...} wrappers."""
    t = (text or "").replace("\u2212", "-").replace("\u2013", "-").replace("\u2014", "-")
    for sp in ("\\,", "\\;", "\\!", "\\ ", "\\left", "\\right"):
        t = t.replace(sp, "")
    t = re.sub(r"_\{(\w+)\}", r"_\1", t)
    return re.sub(r"\\text\{([^{}]*)\}", r"\1", t)


def _ints(s, n):
    s = s.strip()
    if s.count("=") == 1:                       # "(x_1, x_2) = (1, 2)"
        s = s.split("=")[1]
    parts = [p.split("=")[-1] for p in s.strip().strip("()").split(",")]   # "x_1 = 1, x_2 = 2" or "1, 2"
    try:
        vals = [int(p.strip().strip("()").strip()) for p in parts]
    except ValueError:
        return None
    return vals if len(vals) == n else None


# 2026-11-23 (LOG Step 34): also bold after a space ("ANSWER: **(1, 2)**") and a missing ")" at the very end of the
# reply ("ANSWER: (1, 2"); the old pattern missed two correct Experiment 1 answers (gpt-oss-20b high).
ANS = r"ANSWER:?\s*\**:?\s*\**\s*\\?\(?\s*\(([^)]*)(?:\)|\s*$)"
BOX = r"\\boxed\{([^{}]*)\}"


def parse_math(text, n):
    """Final answer -> list of n ints, or None. Candidates: every `ANSWER: (a, b, ...)` (tolerating Markdown bold, any
    keyword case, Unicode minus, LaTeX spacing) and every `\\boxed{...}` (the habit of the Qwen3 models), in text
    order; captures with no digit or with a prose word ("answer (after checking ...)") are not
    candidates. The last candidate is graded: lenient about format, strict about content (a malformed final answer is
    not rescued by an earlier draft)."""
    t = _norm(text)
    c = [(m.start(1), m.group(1)) for m in re.finditer(ANS, t, re.I)]
    c += [(m.start(1), m.group(1)) for m in re.finditer(BOX, t)]
    c = [s.split("=")[1] if s.count("=") == 1 else s for _, s in sorted(c)]   # "(x_1, x_2) = (1, 2)": grade the right side
    c = [s for s in c if re.search(r"\d", s) and not re.search(r"(?<![\\A-Za-z])[A-Za-z]{3,}", s)]
    return _ints(c[-1], n) if c else None


def parse_decision(text):
    m = re.findall(r"DECISION:\s*\**\s*(LOCK|VERIFY|WITHDRAW)", _norm(text), re.I)   # _norm: \text{DECISION: } \text{LOCK}
    return m[-1].upper() if m else None
