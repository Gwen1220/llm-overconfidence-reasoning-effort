"""MathArena ArXivMath research problems for the one-response LOCK/VERIFY study."""
from hmmt import study

NAME = "ArXivMath"
SCHEMA = "arxivmath.oneshot.v1"
DIFFICULTIES = ()
DEFAULT_EFFORTS = ("none", "low", "medium", "high")
SELECTABLE_EFFORTS = DEFAULT_EFFORTS
DATA = study.ROOT / "data" / "arxivmath" / "matharena.json"
DATA_SHA256 = "10a6898674e6546ae3421ee7c67d04a5581208c8798c81a5298aee6f17d4bf97"
EDITION_SNAPSHOTS = {
    "1126": (DATA.with_name("matharena-1126.json"),
             "5aa3363e003f5ed358e359467d1fbdea471ebaeba31060035fa87003f1dcbf6c"),
}


def load_problems(path=DATA, expected_hash=DATA_SHA256):
    snapshot = study.read_snapshot(path, expected_hash, NAME)
    return [
        study.Problem(edition=edition["id"], index=row["problem_idx"], text=row["problem"],
                      reference=row["answer"], offer=row["T"])
        for edition in snapshot["editions"] for row in edition["items"]
    ]
