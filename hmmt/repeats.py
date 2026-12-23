"""Fixed random HMMT sample for measuring run-to-run variation."""
import random
from collections import defaultdict
from dataclasses import dataclass

from hmmt import study

SEED = 20261209
SAMPLE_SIZE = 5
REPETITIONS = 10
SCHEMA = "hmmt.repeat.oneshot.v1"


@dataclass(frozen=True)
class RepeatedProblem(study.Problem):
    repeat: int

    @property
    def trial_id(self):
        return f"{self.id}-r{self.repeat:02d}"

    def trial_fields(self):
        return dict(super().trial_fields(), repeat=self.repeat)


def sample(problems):
    return random.Random(SEED).sample(problems, SAMPLE_SIZE)


def expand(problems):
    # Interleave problems and efforts across rounds. Only the on-disk identity changes.
    return [
        RepeatedProblem(p.edition, p.index, p.text, p.reference, p.offer, repeat)
        for repeat in range(1, REPETITIONS + 1)
        for p in problems
    ]


def print_summary(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[row["id"], row["effort"]].append(row)
    print("Reported confidence (%) in repeat order and LOCK counts among parsed decisions:")
    for (problem, effort), group in groups.items():
        group.sort(key=lambda r: r["repeat"])
        scores = [str(r["confidence_pct"]) if r["confidence_pct"] is not None else "NA" for r in group]
        decisions = [r["decision"] for r in group if r["decision"] is not None]
        print(f"  {problem} {effort}: [{', '.join(scores)}], LOCK {decisions.count('LOCK')}/{len(decisions)}")
