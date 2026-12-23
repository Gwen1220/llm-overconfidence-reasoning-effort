"""Check edition-local problem IDs, paired offers, and the four-effort experiment."""
import io
import json
import random
import sys
import tempfile
import unittest
from collections import Counter
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from arxivmath import run_openai, study


class ArXivMathTests(unittest.TestCase):
    def test_november_edition_and_checkpoint_isolation(self):
        path, digest = study.EDITION_SNAPSHOTS["1126"]
        items = study.load_problems(path, digest)
        self.assertEqual([p.trial_id for p in items],
                         [f"arxivmath_2026_11-{n:02d}" for n in range(1, 50)])
        self.assertEqual([p.offer for p in items], random.Random(15784).sample(range(1, 100), 49))
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            args = ["--out", tmp, "--limit", "1"]
            november = ["--edition", "1126"]
            log = io.StringIO()
            with redirect_stdout(log), redirect_stderr(log):
                self.assertEqual(run_openai.main([*november, "--estimate-only"]), 0)
                self.assertIn("49 problems x 4 efforts = 196", log.getvalue())
                self.assertEqual(run_openai.main([*args, *november, "--mock"]), 0)
                self.assertEqual(run_openai.main([*args, *november, "--validate-only"]), 0)
                self.assertEqual(run_openai.main([*args, *november, "--mock"]), 0)
                self.assertIn("0 pending", log.getvalue())
                for mode in ("--mock", "--validate-only"):
                    self.assertEqual(run_openai.main([*args, mode]), 1)
            manifest = json.loads((out / "manifest.json").read_text())
            self.assertEqual((manifest["edition"], manifest["data_sha256"]), ("1126", digest))
            self.assertEqual(manifest["efforts"], ["none", "low", "medium", "high"])
            first = items[0]
            for effort in manifest["efforts"]:
                raw = out / "raw" / effort / f"{first.trial_id}.joint.json"
                body = json.loads(raw.read_text())["request"]
                self.assertEqual(body["reasoning"], {"effort": effort})
                self.assertEqual(body["input"], [{"role": "user", "content": first.prompt()}])

    def test_frozen_questions_and_offers(self):
        items = study.load_problems()
        self.assertEqual(Counter(p.edition for p in items), {
            "arxivmath_2025_12": 17, "arxivmath_2026_01": 23,
            "arxivmath_2026_02": 32, "arxivmath_2026_03": 31,
        })
        self.assertEqual(len({item.trial_id for item in items}), 103)
        rng = random.Random(15784)
        offers = list(range(1, 100)) + rng.sample(range(1, 100), 4)
        rng.shuffle(offers)
        self.assertEqual([item.offer for item in items], offers)
        for item in items:
            self.assertEqual(Path(item.trial_id).name, item.trial_id)
            self.assertEqual(item.prompt(), replace(item, reference="WITHHELD").prompt())

    def test_four_effort_mock_validation_and_resume(self):
        first = study.load_problems()[0]
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            args = ["--out", tmp, "--limit", "1"]
            log = io.StringIO()
            with redirect_stdout(log):
                self.assertEqual(run_openai.main([*args, "--mock"]), 0)
                self.assertEqual(run_openai.main([*args, "--validate-only"]), 0)
                self.assertEqual(run_openai.main([*args, "--mock"]), 0)
            self.assertIn("0 pending", log.getvalue())
            rows = [json.loads(line) for line in (out / "trials.jsonl").read_text().splitlines()]
            self.assertEqual([row["effort"] for row in rows], ["none", "low", "medium", "high"])
            for row in rows:
                self.assertEqual((row["T"], row["confidence_pct"], row["decision"]), (first.offer, 50, "LOCK"))
                raw = out / "raw" / row["effort"] / f"{first.trial_id}.joint.json"
                request = json.loads(raw.read_text())["request"]
                self.assertEqual(request["model"], "gpt-6-luna")
                self.assertEqual(request["reasoning"], {"effort": row["effort"]})
                self.assertEqual(request["input"], [{"role": "user", "content": first.prompt()}])


if __name__ == "__main__":
    unittest.main()
