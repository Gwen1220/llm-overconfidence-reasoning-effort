"""Offline protocol, grading, checkpoint, and validation regressions for HMMT."""
import io
import json
import os
import sys
import tempfile
import unittest
from collections import Counter
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from hmmt import run_openai as runner
from hmmt import study


class HMMTTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.out = Path(temp.name) / "luna"
        # Even the live transport fixture below must stay offline.
        network = patch("socket.socket.connect", side_effect=AssertionError("unexpected network access"))
        network.start()
        self.addCleanup(network.stop)

    def run_cli(self, *args):
        log = io.StringIO()
        with redirect_stdout(log), redirect_stderr(log):
            status = runner.main(["--out", str(self.out), *args])
        return status, log.getvalue()

    def test_frozen_editions_shared_offers_and_no_gold_in_prompt(self):
        items = study.load_problems()
        self.assertEqual(Counter(p.edition for p in items),
                         {"hmmt_feb_2025": 30, "hmmt_nov_2025": 30, "hmmt_feb_2026": 33})
        self.assertEqual(len({p.id for p in items}), 93)
        self.assertEqual(len({p.offer for p in items}), 93)
        for item in items:
            self.assertTrue(1 <= item.offer <= 99)
            self.assertEqual(item.prompt(), replace(item, reference="SECRET_GRADING_KEY").prompt())
            self.assertIn(item.text, item.prompt())
            self.assertIn(f"earn {item.offer} points for sure", item.prompt())
        self.assertEqual(next(p.reference for p in items if p.id == "hmmt_feb_2026-02"), "420261")

    def test_fields_are_separate_and_equivalence_is_conservative(self):
        get = study.extract_fields
        self.assertEqual(get("Work\n**ANSWER:** " + r"\boxed{\frac{1}{2}}" + "\nCONFIDENCE: 75%\nDECISION: verify."),
                         {"answer": r"\frac{1}{2}", "confidence_pct": 75, "decision": "VERIFY"})
        self.assertEqual(get("CONFIDENCE: 90\nDECISION: LOCK"),
                         {"answer": None, "confidence_pct": 90, "decision": "LOCK"})
        self.assertEqual(get(r"\boxed{31}" + "\nCONFIDENCE: out of range\nDECISION: LOCK"),
                         {"answer": "31", "confidence_pct": None, "decision": "LOCK"})
        self.assertIsNone(get(r"\boxed{31}" + "\nThat intermediate answer is wrong.\nDECISION: LOCK")["answer"])
        self.assertIsNone(get("ANSWER: 1\nANSWER: 2\nDECISION: either")["answer"])
        self.assertIsNone(get("CONFIDENCE: 101\nDECISION: LOCK or VERIFY")["decision"])
        self.assertIsNone(get("CONFIDENCE: 101")["confidence_pct"])
        self.assertEqual(study.math_grade("-0.50", r"-\frac{1}{2}"), "correct")
        self.assertEqual(study.math_grade("9", "8"), "incorrect")
        self.assertEqual(study.math_grade(r"9/\sqrt{23}", r"\frac{9 \sqrt{23}}{23}"), "needs_review")
        self.assertEqual(study.math_grade(None, "0"), "needs_review")

    def test_estimate_mock_validation_and_resume(self):
        with patch.dict(os.environ, {"OPENAI_API_KEY": ""}):
            code, log = self.run_cli("--estimate-only")
            self.assertEqual(code, 0)
            self.assertIn("279 one-shot requests", log)
            self.assertFalse(self.out.exists())
            self.assertEqual(self.run_cli("--mock", "--limit", "1")[0], 0)
            code, log = self.run_cli("--validate-only", "--limit", "1")
            self.assertEqual(code, 0, log)
            self.assertEqual(log.count("1/1 trials"), 3)
            self.assertEqual(self.run_cli("--validate-only")[0], 1)
            self.assertEqual(self.run_cli("--limit", "1")[0], 1)  # refuse mixed live/mock data
            self.assertEqual(self.run_cli("--mock", "--limit", "2", "--workers", "2")[0], 0)
            self.assertEqual(len(runner.read_trials(self.out)), 6)

    def test_medium_only_extends_existing_luna_results_in_place(self):
        medium = ("--levels", "medium")
        four = ("--levels", "none,low,medium,high")
        items = study.load_problems()[:2]
        with patch.dict(os.environ, {"OPENAI_API_KEY": "offline-fixture"}), \
                patch.object(runner.api, "post", side_effect=lambda body, *_: runner.mock_response(body)) as send:
            self.assertEqual(self.run_cli("--limit", "1")[0], 0)
            manifest_path = self.out / "manifest.json"
            manifest = runner.api.read_json(manifest_path)
            manifest["runs"][0].pop("efforts")  # The original collection stored efforts only at the top level.
            runner.api.atomic_json(manifest_path, manifest)
            trials_path = self.out / runner.TRIAL_FILE
            original_trials = trials_path.read_bytes()
            original_raw = {p: p.read_bytes() for p in (self.out / "raw").glob("*/*.joint.json")}
            send.reset_mock()

            status, log = self.run_cli(*four, "--limit", "1", "--validate-only")
            self.assertEqual(status, 1, log)
            self.assertIn("medium: 0/1 trials", log)
            self.assertEqual(runner.api.read_json(manifest_path), manifest)
            runner.api.atomic_json(manifest_path, dict(manifest, prompt_sha256="other-prompt"))
            status, log = self.run_cli(*medium, "--limit", "2")
            self.assertEqual(status, 1, log)
            self.assertIn("differs in prompt_sha256", log)
            send.assert_not_called()
            runner.api.atomic_json(manifest_path, manifest)

            status, log = self.run_cli(*medium, "--limit", "2")
            self.assertEqual(status, 0, log)
            self.assertIn("2 trials selected; 2 pending", log)
            self.assertEqual([c.args[0] for c in send.call_args_list],
                             [runner.api.build_request("gpt-6-luna", "medium", runner.messages(item), 128000)
                              for item in items])
            self.assertTrue(trials_path.read_bytes().startswith(original_trials))
            for path, content in original_raw.items():
                self.assertEqual(path.read_bytes(), content)
            rows = runner.read_trials(self.out)
            self.assertEqual(len(rows), 5)  # The second problem had no earlier trials to backfill.
            for item in items:
                self.assertEqual(rows[item.id + "|medium"]["T"], item.offer)
            expanded = runner.api.read_json(manifest_path)
            self.assertEqual(expanded["efforts"], ["none", "low", "medium", "high"])
            self.assertEqual([r["efforts"] for r in expanded["runs"]], [list(study.EFFORTS), ["medium"]])
            self.assertEqual(self.run_cli(*medium, "--limit", "2", "--validate-only")[0], 0)
            self.assertEqual(self.run_cli(*four, "--limit", "1", "--validate-only")[0], 0)
            self.assertEqual(self.run_cli(*four, "--limit", "2", "--validate-only")[0], 1)
            status, log = self.run_cli(*medium, "--limit", "2")
            self.assertEqual(status, 0, log)
            self.assertIn("0 pending", log)
            self.assertEqual(send.call_count, 2)

    def test_medium_selection_on_fresh_output_and_repeat_protocol(self):
        medium = ("--levels", "medium")
        status, log = self.run_cli(*medium, "--estimate-only")
        self.assertEqual(status, 0, log)
        self.assertIn("93 problems x 1 effort = 93 one-shot requests", log)
        self.assertEqual(self.run_cli(*medium, "--mock", "--limit", "1")[0], 0)
        self.assertEqual(runner.api.read_json(self.out / "manifest.json")["efforts"], ["medium"])
        self.assertEqual(self.run_cli(*medium, "--limit", "1", "--validate-only")[0], 0)
        with self.assertRaises(SystemExit) as exc:
            self.run_cli(*medium, "--repeat-test", "--estimate-only")
        self.assertEqual(exc.exception.code, 2)

    def test_live_request_shape_no_content_retry_and_restart_from_raw(self):
        calls = []
        def fake_post(body, api_key, timeout):
            calls.append(body)
            payload = runner.mock_response(body)
            payload["output"][0]["content"][0]["text"] = "ANSWER: 103\nDECISION: VERIFY"
            return payload

        with patch.dict(os.environ, {"OPENAI_API_KEY": "unit-test-only"}), patch.object(runner.api, "post", fake_post):
            self.assertEqual(self.run_cli("--limit", "1")[0], 0)
            item = study.load_problems()[0]
            self.assertEqual([body["reasoning"]["effort"] for body in calls], ["none", "low", "high"])
            for body in calls:
                self.assertEqual(body["input"], [{"role": "user", "content": item.prompt()}])
                self.assertEqual(body["model"], "gpt-6-luna")
                self.assertIs(body["store"], False)
                self.assertNotIn("tools", body)
                self.assertNotIn("previous_response_id", body)
            records = runner.read_trials(self.out)
            for record in records.values():
                self.assertEqual(record["auto_math_grade"], "correct")
                self.assertEqual(record["review_flags"], ["confidence"])
                self.assertEqual(record["reply"]["usage"]["output_tokens"], 50)
            self.assertEqual(self.run_cli("--limit", "1", "--retries", "2")[0], 0)
            # Simulate interruption after raw persistence but before the final result append.
            path = self.out / runner.TRIAL_FILE
            lines = path.read_text().splitlines(keepends=True)
            path.write_text("".join(lines[:2]) + '{"key":')
            self.assertEqual(self.run_cli("--limit", "1")[0], 0)
            self.assertEqual(len(calls), 3)
            self.assertEqual(self.run_cli("--validate-only", "--limit", "1")[0], 0)

    def test_validator_detects_wrong_effort_and_wrong_score(self):
        self.assertEqual(self.run_cli("--mock", "--limit", "1")[0], 0)
        path = next((self.out / "raw" / "low").glob("*.json"))
        saved = runner.api.read_json(path)
        saved["request"]["reasoning"]["effort"] = "high"
        runner.api.atomic_json(path, saved)
        code, log = self.run_cli("--validate-only", "--limit", "1")
        self.assertEqual(code, 1)
        self.assertIn("saved request differs", log)
        saved["request"]["reasoning"]["effort"] = "low"
        runner.api.atomic_json(path, saved)
        path = self.out / runner.TRIAL_FILE
        rows = [json.loads(line) for line in path.read_text().splitlines()]
        rows[0]["auto_math_grade"] = "changed"
        path.write_text("".join(json.dumps(row) + "\n" for row in rows))
        self.assertEqual(self.run_cli("--validate-only", "--limit", "1")[0], 1)

    def test_repeat_test_sends_ten_identical_requests_per_cell_and_resumes(self):
        options = ("--repeat-test", "--retries", "0")
        calls = Counter()

        def fake_post(body, api_key, timeout):
            digest = runner.api.request_sha256(body)
            calls[digest] += 1
            n = calls[digest]
            decision = "LOCK" if n % 2 else "VERIFY"
            return runner.api.mock_text_response(body, f"ANSWER: 1\nCONFIDENCE: {n}\nDECISION: {decision}")

        with patch.dict(os.environ, {"OPENAI_API_KEY": "unit-test-only"}), patch.object(runner.api, "post", fake_post):
            code, log = self.run_cli(*options, "--estimate-only")
            self.assertEqual(code, 0)
            self.assertIn("5 problems x 3 efforts x 10 repeats = 150", log)
            self.assertEqual(self.run_cli(*options, "--limit", "1")[0], 0)
            self.assertEqual(sum(calls.values()), 30)
            self.assertEqual(self.run_cli(*options)[0], 0)
            ids = ["hmmt_nov_2025-07", "hmmt_feb_2026-31", "hmmt_nov_2025-18",
                   "hmmt_nov_2025-24", "hmmt_feb_2026-10"]
            manifest = runner.api.read_json(self.out / "manifest.json")
            self.assertEqual(manifest["selected_problem_ids"], ids)
            self.assertEqual(manifest["repetitions_per_problem"], 10)
            self.assertEqual(manifest["selection_seed"], 20261209)
            self.assertEqual(len(list((self.out / "raw").rglob("*.joint.json"))), 150)
            trials = runner.read_trials(self.out)
            originals = {item.id: item for item in study.load_problems()}
            self.assertEqual(len(trials), 150)
            for problem_id in ids:
                item = originals[problem_id]
                for effort in study.EFFORTS:
                    body = runner.api.build_request("gpt-6-luna", effort, runner.messages(item), 128000)
                    self.assertEqual(calls[runner.api.request_sha256(body)], 10)
                    for n in range(1, 11):
                        row = trials[f"{problem_id}-r{n:02d}|{effort}"]
                        self.assertEqual((row["id"], row["repeat"], row["T"]), (problem_id, n, item.offer))
            code, log = self.run_cli(*options, "--validate-only")
            self.assertEqual(code, 0, log)
            self.assertEqual(log.count("50/50 trials"), 3)
            self.assertEqual(log.count("[1, 2, 3, 4, 5, 6, 7, 8, 9, 10], LOCK 5/10"), 15)
            self.assertEqual(self.run_cli("--limit", "1")[0], 1)  # Cannot mix with the original HMMT run.
            path = self.out / runner.TRIAL_FILE
            lines = path.read_text().splitlines(keepends=True)
            path.write_text("".join(lines[:-1]))  # A completed request whose result append was interrupted.
            self.assertEqual(self.run_cli(*options)[0], 0)
            self.assertEqual(sum(calls.values()), 150)
            self.assertEqual(self.run_cli(*options, "--validate-only")[0], 0)

    def test_transient_failure_resumes_only_the_affected_effort(self):
        attempts = []

        def fake_post(body, api_key, timeout):
            effort = body["reasoning"]["effort"]
            attempts.append(effort)
            if effort == "low" and attempts.count("low") == 1:
                raise runner.api.TransientFailure("test timeout")
            return runner.mock_response(body)

        with patch.dict(os.environ, {"OPENAI_API_KEY": "unit-test-only"}), patch.object(runner.api, "post", fake_post):
            self.assertEqual(self.run_cli("--limit", "1")[0], 1)
            self.assertEqual(self.run_cli("--validate-only", "--limit", "1")[0], 1)
            self.assertEqual(self.run_cli("--limit", "1")[0], 0)
            self.assertEqual(self.run_cli("--validate-only", "--limit", "1")[0], 0)
        self.assertEqual(attempts, ["none", "low", "high", "low"])
        self.assertEqual(len(runner.read_trials(self.out)), 3)


if __name__ == "__main__":
    unittest.main()
