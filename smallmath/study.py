"""All six MathArena SmallMath levels, with fixed offers for the one-shot experiment."""
from dataclasses import dataclass
from pathlib import Path

from hmmt import study

NAME = "SmallMath"
SCHEMA = "smallmath.oneshot.v1"
NO_CONFIDENCE_SCHEMA = "smallmath.oneshot.noconf.v1"
NO_CONFIDENCE_PROMPT = study.OneShotPrompt(
    Path(__file__).with_name("prompt_noconf.txt").read_text(encoding="utf-8"), confidence_requested=False
)
DIFFICULTIES = (1, 2, 3, 4, 5, 6)
SELECTABLE_EFFORTS = ("none", "low", "medium", "high")
DATA = study.ROOT / "data" / "smallmath" / "matharena.json"
DATA_SHA256 = "9a61ed7306759ea6c97f2ac77f74700a7a2eef7fdca7eaa48a5be41a8a729b22"


@dataclass(frozen=True)
class Problem(study.Problem):
    difficulty: int
    stable_id: str

    def trial_fields(self):
        return dict(super().trial_fields(), difficulty=self.difficulty, stable_id=self.stable_id)


def load_problems():
    rows = study.read_snapshot(DATA, DATA_SHA256, NAME)["items"]
    return [
        Problem(edition=f"smallmath_level_{row['level']}", index=row["problem_idx"],
                text=row["problem"], reference=row["answer"], offer=row["T"],
                difficulty=row["level"], stable_id=row["stable_id"])
        for row in rows
    ]
