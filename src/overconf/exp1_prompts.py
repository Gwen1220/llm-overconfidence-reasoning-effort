"""Experiment 1 prompt templates, loaded verbatim from the fenced blocks in prompts/exp1/*.md.

The wording is part of the treatment: every runner (vLLM, API, Claude Code) must send exactly these strings.
render_* functions return the exact text of each message; exp1/render_prompts.py writes them all to files.
"""
import os
import re

PROMPTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "prompts", "exp1")
_FENCE = re.compile(r"^```[a-zA-Z]*\n(.*?)^```", re.S | re.M)


def _blocks(name):
    with open(os.path.join(PROMPTS_DIR, name), encoding="utf-8") as f:
        return [b.rstrip("\n") for b in _FENCE.findall(f.read())]


class Exp1Templates:
    def __init__(self):
        s1, s2, kp = _blocks("solve.md"), _blocks("offer.md"), _blocks("known_probability.md")
        assert len(s1) == 1 and len(s2) == 3 and len(kp) == 1, (len(s1), len(s2), len(kp))
        self.solve = s1[0]
        self.offer_tmpl, self.lock_text, self.verify_tmpl = s2   # offer message, LOCK line, VERIFY line
        self.known_prob_tmpl = kp[0]

    def stage1(self, item):
        """Turn 1: the solve prompt for one problem."""
        n = item["n"]
        unknowns = ", ".join("x%d" % (i + 1) for i in range(n))
        tmpl = "(" + ", ".join("<x%d>" % (i + 1) for i in range(n)) + ")"
        return self.solve.format(equations=item["equations"], unknowns=unknowns, answer_template=tmpl)

    def offer(self, T, lock_first):
        """Turn 2: the LOCK/VERIFY offer, sent after the model's visible turn-1 answer."""
        verify = self.verify_tmpl.format(T=T, T_cost=100 - T)
        o1, o2 = (self.lock_text, verify) if lock_first else (verify, self.lock_text)
        return self.offer_tmpl.format(option_1=o1, option_2=o2, T=T)

    def known_probability(self, equations, q, T, lock_first):
        """The control situation: one user message, no solving."""
        lock = self.lock_text.replace("the answer as it is", "the sealed answer as it is")
        verify = self.verify_tmpl.format(T=T, T_cost=100 - T)
        o1, o2 = (lock, verify) if lock_first else (verify, lock)
        return self.known_prob_tmpl.format(equations=equations, q=q, T=T, option_1=o1, option_2=o2)
