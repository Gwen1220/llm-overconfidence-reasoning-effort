"""Verify the full SmallMath snapshot, paired offers and difficulty-isolated outputs."""
import io
import json
import random
import sys
import tempfile
import unittest
from collections import Counter
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from hmmt import run_openai as shared
from hmmt import study as protocol
from smallmath import run_openai, run_openrouter, study


class SmallMathTests(unittest.TestCase):
    def test_all_six_levels_and_frozen_offer_assignment(self):
        problems = study.load_problems()
        self.assertEqual(len({p.id for p in problems}), 600)
        self.assertEqual(len({p.stable_id for p in problems}), 600)
        self.assertEqual(Counter(p.difficulty for p in problems), {d: 100 for d in range(1, 7)})
        rng = random.Random(15784)
        for difficulty in study.DIFFICULTIES:
            group = [p for p in problems if p.difficulty == difficulty]
            self.assertEqual([p.index for p in group], sorted(p.index for p in group))
            offers = list(range(1, 100))
            offers.append(rng.choice(offers))
            rng.shuffle(offers)
            self.assertEqual([p.offer for p in group], offers)
            for item in group:
                self.assertRegex(item.reference, r"^-?\d+$")
        example = next(p for p in problems if p.index == 53)
        self.assertEqual((example.difficulty, example.reference), (4, "125"))

    def test_level_request_fields_validation_and_resume(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "results"
            log = io.StringIO()

            def run(difficulty, *mode):
                with redirect_stdout(log), redirect_stderr(log):
                    return run_openai.main(["--out", str(out), "--difficulty", str(difficulty),
                                            "--limit", "1", *mode])

            self.assertEqual(run(4, "--mock"), 0, log.getvalue())
            self.assertEqual(run(4, "--validate-only"), 0, log.getvalue())
            self.assertEqual(run(4, "--mock"), 0)
            self.assertIn("0 pending", log.getvalue())
            self.assertEqual(run(5, "--mock"), 1)
            self.assertEqual(run(5, "--validate-only"), 1)
            with redirect_stdout(log), redirect_stderr(log):
                self.assertEqual(shared.main(["--validate-only", "--out", str(out)]), 1)

            manifest = json.loads((out / "manifest.json").read_text())
            self.assertEqual((manifest["dataset"], manifest["difficulty"], manifest["schema"]),
                             ("SmallMath", 4, "smallmath.oneshot.v1"))
            self.assertEqual(manifest["runs"][0]["runner"], "smallmath/run_openai.py")
            item = next(p for p in study.load_problems() if p.difficulty == 4)
            prompt = protocol.TEMPLATE.format(problem=item.text, offer=item.offer, cost=100 - item.offer)
            trials = shared.read_trials(out)
            self.assertEqual(len(trials), 3)
            for effort in protocol.EFFORTS:
                row = trials[f"{item.id}|{effort}"]
                self.assertEqual((row["T"], row["difficulty"], row["stable_id"]), (item.offer, 4, item.stable_id))
                self.assertEqual(row["reference_answer"], item.reference)
                raw = json.loads((out / "raw" / effort / f"{item.id}.joint.json").read_text())
                body = raw["request"]
                self.assertEqual(body["input"], [{"role": "user", "content": prompt}])
                self.assertEqual(body["model"], "gpt-6-luna")
                self.assertEqual(body["reasoning"], {"effort": effort})
                self.assertNotIn("tools", body)
                self.assertNotIn("previous_response_id", body)
            path = out / "trials.jsonl"
            rows = [json.loads(line) for line in path.read_text().splitlines()]
            rows[0]["difficulty"] = 5
            path.write_text("".join(json.dumps(row) + "\n" for row in rows))
            self.assertEqual(run(4, "--validate-only"), 1)

    def test_without_confidence_preserves_the_pairing_and_rejects_mixed_results(self):
        with tempfile.TemporaryDirectory() as tmp:
            baseline, comparison = Path(tmp) / "baseline", Path(tmp) / "comparison"
            log = io.StringIO()

            def run(out, *options):
                with redirect_stdout(log), redirect_stderr(log):
                    return run_openai.main(["--difficulty", "6", "--limit", "1", "--out", str(out), *options])

            self.assertEqual(run(baseline, "--mock"), 0, log.getvalue())
            self.assertEqual(run(comparison, "--no-confidence", "--mock"), 0, log.getvalue())
            self.assertEqual(run(comparison, "--no-confidence", "--validate-only"), 0, log.getvalue())
            self.assertEqual(run(comparison, "--no-confidence", "--mock"), 0, log.getvalue())
            self.assertIn("0 pending", log.getvalue())
            for mode in ("--mock", "--validate-only"):
                self.assertEqual(run(baseline, "--no-confidence", mode), 1)
                self.assertEqual(run(comparison, mode), 1)

            manifest = json.loads((comparison / "manifest.json").read_text())
            self.assertIs(manifest["confidence_requested"], False)
            self.assertEqual(manifest["schema"], study.NO_CONFIDENCE_SCHEMA)
            item = next(p for p in study.load_problems() if p.difficulty == 6)
            expected = item.prompt().replace(
                "Report how likely you think your own submitted answer is to be correct, before any verification. "
                "Give an integer percentage from 0 to 100. Then choose", "Choose"
            ).replace("these three lines:", "these two lines:").replace("CONFIDENCE: <integer from 0 to 100>\n", "")
            rows = shared.read_trials(comparison)
            self.assertEqual(rows.keys(), shared.read_trials(baseline).keys())
            for effort in protocol.EFFORTS:
                raw = Path("raw") / effort / f"{item.id}.joint.json"
                body = json.loads((baseline / raw).read_text())["request"]
                body["input"] = [{"role": "user", "content": expected}]
                self.assertEqual(json.loads((comparison / raw).read_text())["request"], body)
                row = rows[f"{item.id}|{effort}"]
                self.assertEqual((row["stable_id"], row["T"], row["schema"]),
                                 (item.stable_id, item.offer, study.NO_CONFIDENCE_SCHEMA))
                self.assertIs(row["confidence_requested"], False)
                self.assertIsNone(row["confidence_pct"])
                self.assertEqual(row["review_flags"], [])
                self.assertEqual(row["reply"]["content"].splitlines(), ["ANSWER: 0", "DECISION: LOCK"])

    def test_medium_only_in_both_prompt_conditions(self):
        item = next(p for p in study.load_problems() if p.difficulty == 6)
        with tempfile.TemporaryDirectory() as tmp:
            for name, options, prompt in (("baseline", [], protocol.WITH_CONFIDENCE),
                                          ("comparison", ["--no-confidence"], study.NO_CONFIDENCE_PROMPT)):
                with self.subTest(name=name):
                    out = Path(tmp) / name
                    log = io.StringIO()
                    base = ["--difficulty", "6", "--out", str(out), *options]
                    medium = [*base, "--levels", "medium"]
                    with redirect_stdout(log), redirect_stderr(log):
                        self.assertEqual(run_openai.main([*medium, "--estimate-only"]), 0)
                        self.assertIn("100 problems x 1 effort = 100 one-shot requests", log.getvalue())
                        self.assertEqual(run_openai.main([*medium, "--limit", "1", "--mock"]), 0)
                        self.assertEqual(run_openai.main([*medium, "--limit", "1", "--validate-only"]), 0)
                        self.assertEqual(run_openai.main([*medium, "--limit", "1", "--mock"]), 0)
                        self.assertIn("0 pending", log.getvalue())
                        self.assertEqual(run_openai.main([*base, "--limit", "1", "--mock"]), 1)
                        self.assertEqual(run_openai.main([*base, "--limit", "1", "--validate-only"]), 1)
                    self.assertEqual(json.loads((out / "manifest.json").read_text())["efforts"], ["medium"])
                    trials = shared.read_trials(out)
                    self.assertEqual(set(trials), {f"{item.id}|medium"})
                    row = trials[f"{item.id}|medium"]
                    self.assertEqual((row["stable_id"], row["T"], row["decision"]), (item.stable_id, item.offer, "LOCK"))
                    self.assertEqual(row["confidence_pct"], 50 if prompt.confidence_requested else None)
                    raw = json.loads((out / "raw" / "medium" / f"{item.id}.joint.json").read_text())
                    self.assertEqual(raw["request"]["reasoning"], {"effort": "medium"})
                    self.assertEqual(raw["request"]["input"], [{"role": "user", "content": item.prompt(prompt)}])

    def test_volunteered_confidence_is_not_an_elicited_measure(self):
        item = study.load_problems()[0]
        reply = {"content": f"ANSWER: {item.reference}\nCONFIDENCE: 91\nDECISION: VERIFY", "finish_reason": "stop"}
        scored = shared.score(reply, item, study.NO_CONFIDENCE_PROMPT)
        self.assertEqual((scored["auto_math_grade"], scored["decision"], scored["review_flags"]),
                         ("correct", "VERIFY", []))
        self.assertIsNone(scored["confidence_pct"])
        reply["content"] = "CONFIDENCE: 91"
        self.assertEqual(shared.score(reply, item, study.NO_CONFIDENCE_PROMPT)["review_flags"], ["math", "decision"])

    def test_haiku_level_six_matches_luna_at_all_four_efforts(self):
        efforts = protocol.COMPARISON_EFFORTS
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()) as log:
            haiku, luna = Path(tmp) / "haiku", Path(tmp) / "luna"
            options = ["--difficulty", "6", "--levels", ",".join(efforts)]
            self.assertEqual(run_openrouter.main([*options, "--estimate-only"]), 0)
            self.assertIn("100 problems x 4 efforts = 400 one-shot requests", log.getvalue())
            sample = [*options, "--limit", "1"]
            self.assertEqual(run_openai.main([*sample, "--mock", "--out", str(luna)]), 0)
            self.assertEqual(run_openrouter.main([*sample, "--mock", "--workers", "16", "--out", str(haiku)]), 0)
            self.assertEqual(run_openrouter.main([*sample, "--validate-only", "--out", str(haiku)]), 0)

            manifest = json.loads((haiku / "manifest.json").read_text())
            run = manifest["runs"][0]
            self.assertEqual((run["runner"], run["workers"]), ("smallmath/run_openrouter.py", 16))
            self.assertIn("hmmt/run_openrouter.py", run["code_sha256"])
            haiku_rows, luna_rows = shared.read_trials(haiku), shared.read_trials(luna)
            self.assertEqual(haiku_rows.keys(), luna_rows.keys())
            self.assertEqual({r["effort"] for r in haiku_rows.values()}, set(efforts))
            for key, row in haiku_rows.items():
                for field in ("stable_id", "difficulty", "T", "reference_answer", "confidence_pct", "decision"):
                    self.assertEqual(row[field], luna_rows[key][field])
                raw = Path("raw") / row["effort"] / f"{row['id']}.joint.json"
                expected = json.loads((luna / raw).read_text())["request"]
                expected.update(model="anthropic/claude-haiku-5.5",
                                provider={"only": ["anthropic"], "allow_fallbacks": False, "require_parameters": True})
                self.assertEqual(json.loads((haiku / raw).read_text())["request"], expected)


if __name__ == "__main__":
    unittest.main()
