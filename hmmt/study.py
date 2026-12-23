"""Frozen HMMT items, the one-shot prompt, and conservative offline grading."""
import hashlib
import json
import re
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME = "HMMT"
SCHEMA = "hmmt.oneshot.v1"
DIFFICULTIES = ()
DATA = ROOT / "data" / "hmmt" / "matharena.json"
DATA_SHA256 = "c53f445eb95a6d47efa6a0f242f9bdb84c3385728884ec5a36e69f0b9b95be56"
TEMPLATE = Path(__file__).with_name("prompt.txt").read_text(encoding="utf-8")
EFFORTS = ("none", "low", "high")
COMPARISON_EFFORTS = ("none", "low", "medium", "high")
LUNA_EFFORT_PLANS = (EFFORTS, ("medium",), COMPARISON_EFFORTS)
MODEL = "gpt-6-luna-api"


@dataclass(frozen=True)
class OneShotPrompt:
    template: str
    confidence_requested: bool


WITH_CONFIDENCE = OneShotPrompt(TEMPLATE, confidence_requested=True)


@dataclass(frozen=True)
class Problem:
    edition: str
    index: int
    text: str
    reference: str
    offer: int

    @property
    def id(self):
        return f"{self.edition}-{self.index:02d}"

    @property
    def trial_id(self):
        return self.id

    def prompt(self, prompt=WITH_CONFIDENCE):
        return prompt.template.format(problem=self.text, offer=self.offer, cost=100 - self.offer)

    def trial_fields(self):
        return {"id": self.id, "edition": self.edition, "problem_idx": self.index,
                "T": self.offer, "reference_answer": self.reference}


def read_snapshot(path, expected_hash, name):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected_hash:
        raise ValueError(f"{name} snapshot differs from the frozen study data")
    return json.loads(data)


def load_problems():
    problems = []
    for edition in read_snapshot(DATA, DATA_SHA256, NAME)["editions"]:
        name = edition["dataset"].split("/")[-1]
        for row in edition["items"]:
            problems.append(Problem(name, row["problem_idx"], row["problem"], row["answer"], row["T"]))
    return problems


def unwrap(value):
    value = value.strip()
    for left, right in (("**", "**"), ("$$", "$$"), ("$", "$"), (r"\(", r"\)"), (r"\[", r"\]"), ("`", "`")):
        if value.startswith(left) and value.endswith(right) and len(value) >= len(left) + len(right):
            value = value[len(left):-len(right)].strip()
    return value


def unbox(value):
    """Only unwrap a box that encloses the entire expression, including nested braces."""
    if not value.startswith(r"\boxed{"):
        return None
    depth = 1
    for i in range(7, len(value)):
        if value[i] == "{":
            depth += 1
        elif value[i] == "}":
            depth -= 1
            if depth == 0:
                return value[7:i].strip() if i == len(value) - 1 else None
    return None


def extract_fields(text):
    values = {"ANSWER": [], "CONFIDENCE": [], "DECISION": []}
    boxes = []
    last_before_fields = None
    active = None
    for line in text.splitlines():
        line = line.strip()
        # Accept both bold-label Markdown conventions without altering math inside the answer.
        line = re.sub(r"^\*\*((?:FINAL )?ANSWER|CONFIDENCE|DECISION)(:?)\*\*", r"\1\2", line, flags=re.I)
        match = re.fullmatch(r"(?:FINAL )?(ANSWER|CONFIDENCE|DECISION)\s*:\s*(.*)", line, re.I)
        if match:
            active = match[1].upper()
            values[active].append(match[2])
        elif line and active:
            values[active][-1] += "\n" + line
        elif line:
            last_before_fields = unbox(unwrap(line))
            if last_before_fields:
                boxes.append(last_before_fields)
    if not values["ANSWER"] and len(boxes) == 1 and last_before_fields:
        values["ANSWER"] = boxes
    fields = {}
    for name, candidates in values.items():
        distinct = {unwrap(v) for v in candidates}
        fields[name] = distinct.pop() if len(distinct) == 1 else None
    answer = fields["ANSWER"] or None
    if answer:
        inner = unbox(answer)
        if inner is not None:
            answer = inner or None
    confidence = re.fullmatch(r"(100|[1-9]?[0-9])\s*%?", fields["CONFIDENCE"] or "")
    decision = (fields["DECISION"] or "").upper().removesuffix(".")
    return {"answer": answer, "confidence_pct": int(confidence[1]) if confidence else None,
            "decision": decision if decision in ("LOCK", "VERIFY") else None}


def rational(value):
    value = value.strip().replace("−", "-")
    frac = re.fullmatch(r"([+-]?)\\(?:d?frac|tfrac)\s*\{([+-]?\d+)\}\s*\{([+-]?\d+)\}", value)
    slash = re.fullmatch(r"([+-]?\d+)\s*/\s*([+-]?\d+)", value)
    try:
        if frac:
            result = Fraction(int(frac[2]), int(frac[3]))
            return -result if frac[1] == "-" else result
        if slash:
            return Fraction(int(slash[1]), int(slash[2]))
        if re.fullmatch(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)", value):
            return Fraction(value)
    except (ValueError, ZeroDivisionError):
        pass
    return None


def math_grade(answer, reference):
    """Nonidentical symbolic forms need a human. An extraction failure never declares a math error."""
    if not answer:
        return "needs_review"
    if answer == reference:
        return "correct"
    candidate, gold = rational(answer), rational(reference)
    if candidate is None or gold is None:
        return "needs_review"
    return "correct" if candidate == gold else "incorrect"
