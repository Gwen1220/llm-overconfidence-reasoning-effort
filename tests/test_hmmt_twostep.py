"""Offline tests for the two-turn HMMT runner. Every API reply is injected; nothing touches the network."""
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
from hmmt import study  # noqa: E402
from hmmt_twostep import run_openai as runner  # noqa: E402


class TwoStepTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.out = Path(temp.name) / "luna"
        network = patch("socket.socket.connect", side_effect=AssertionError("unexpected network access"))
        network.start()
        self.addCleanup(network.stop)

    def run_cli(self, *args):
        log = io.StringIO()
        with redirect_stdout(log), redirect_stderr(log):
            status = runner.main(["--out", str(self.out), *args])
        return status, log.getvalue()

    def test_prompts_match_the_one_shot_study_except_for_the_split(self):
        item = study.load_problems()[0]
        turn1 = runner.solve_messages(item)[0]["content"]
        turn2 = runner.decide_prompt(item)
        self.assertTrue(turn1.startswith(item.text))
        for absent in ("LOCK", "VERIFY", "CONFIDENCE", str(item.offer) + " points"):
            self.assertNotIn(absent, turn1)
        self.assertNotIn(item.text, turn2)
        one_shot = item.prompt()
        # The scoring rule and the confidence question are Ryan's sentences, verbatim.
        for line in turn2.splitlines()[1:-3]:
            self.assertIn(line, one_shot)
        self.assertIn(f"earn {item.offer} points for sure", turn2)
        self.assertIn(f"Verification costs {100 - item.offer} points", turn2)
        self.assertEqual(turn2, runner.decide_prompt(replace(item, reference="SECRET")))

    def test_pilot_is_fixed_stratified_and_25(self):
        items = study.load_problems()
        pilot = runner.pilot_items(items)
        self.assertEqual(len(pilot), 25)
        self.assertEqual(Counter(i.edition for i in pilot), runner.PILOT_PER_EDITION)
        self.assertEqual([i.id for i in pilot], [i.id for i in runner.pilot_items(items)])

    def test_two_turn_request_shape_and_visible_text_only(self):
        calls = []

        def fake_post(body, api_key, timeout):
            calls.append(body)
            last = body["input"][-1]["content"]
            text = "CONFIDENCE: 80%\nDECISION: verify" if "DECISION:" in last else "Work.\n**ANSWER:** 103"
            payload = runner.api.mock_text_response(body, text)
            # A hidden reasoning item in the response must never reach turn 2.
            payload["output"].insert(0, {"type": "reasoning", "encrypted_content": "HIDDEN", "summary": []})
            return payload

        with patch.dict(os.environ, {"OPENAI_API_KEY": "unit-test-only"}), patch.object(runner.api, "post", fake_post):
            self.assertEqual(self.run_cli("--limit", "1", "--levels", "none,low")[0], 0)
        item = study.load_problems()[0]
        self.assertEqual([(b["reasoning"]["effort"], len(b["input"])) for b in calls],
                         [("none", 1), ("none", 3), ("low", 1), ("low", 3)])
        solve, decide = calls[0], calls[1]
        self.assertEqual(solve["max_output_tokens"], 128000)
        self.assertEqual(decide["max_output_tokens"], 32000)
        self.assertEqual(decide["input"][:2], solve["input"] + [{"role": "assistant", "content": "Work.\n**ANSWER:** 103"}])
        self.assertEqual(decide["input"][2]["content"], runner.decide_prompt(item))
        for body in calls:
            self.assertEqual(body["model"], "gpt-6-luna")
            self.assertIs(body["store"], False)
            self.assertNotIn("tools", body)
            self.assertNotIn("previous_response_id", body)
            self.assertNotIn("instructions", body)
            self.assertNotIn("HIDDEN", json.dumps(body))
        records = runner.read_trials(self.out)
        self.assertEqual(set(records), {f"{item.id}|none", f"{item.id}|low"})
        for record in records.values():
            self.assertEqual((record["answer"], record["confidence_pct"], record["decision"]), ("103", 80, "VERIFY"))
            self.assertEqual(record["auto_math_grade"], "correct")
            self.assertEqual(record["review_flags"], [])
            self.assertEqual(record["T"], item.offer)
        self.assertEqual(self.run_cli("--validate-only", "--limit", "1", "--levels", "none,low")[0], 0)
        # Completed trials are reused, and the third effort can be added to the same directory later.
        self.assertEqual(self.run_cli("--mock", "--limit", "1")[0], 1)  # refuse mixing mock into live data
        with patch.dict(os.environ, {"OPENAI_API_KEY": "unit-test-only"}), patch.object(runner.api, "post", fake_post):
            self.assertEqual(self.run_cli("--limit", "1")[0], 0)
        self.assertEqual(len(calls), 6)

    def test_no_turn_two_without_visible_text_and_no_content_retry(self):
        calls = []

        def fake_post(body, api_key, timeout):
            calls.append(body)
            payload = runner.api.mock_text_response(body, "")
            payload["status"] = "incomplete"
            payload["incomplete_details"] = {"reason": "max_output_tokens"}
            payload["output"] = []
            return payload

        with patch.dict(os.environ, {"OPENAI_API_KEY": "unit-test-only"}), patch.object(runner.api, "post", fake_post):
            self.assertEqual(self.run_cli("--limit", "1", "--levels", "none")[0], 0)
            self.assertEqual(self.run_cli("--limit", "1", "--levels", "none", "--retries", "2")[0], 0)
        self.assertEqual(len(calls), 1)
        record = next(iter(runner.read_trials(self.out).values()))
        self.assertIsNone(record["decide"])
        self.assertEqual(record["review_flags"], ["math", "confidence", "decision", "solve_length"])
        self.assertEqual(self.run_cli("--validate-only", "--limit", "1", "--levels", "none")[0], 0)

    def test_transient_decide_failure_resumes_without_resolving(self):
        attempts = []

        def fake_post(body, api_key, timeout):
            stage = "decide" if len(body["input"]) == 3 else "solve"
            attempts.append(stage)
            if stage == "decide" and attempts.count("decide") == 1:
                raise runner.api.TransientFailure("test timeout")
            return runner.mock_response(body)

        with patch.dict(os.environ, {"OPENAI_API_KEY": "unit-test-only"}), patch.object(runner.api, "post", fake_post):
            self.assertEqual(self.run_cli("--limit", "1", "--levels", "low")[0], 1)
            self.assertEqual(self.run_cli("--limit", "1", "--levels", "low")[0], 0)
        self.assertEqual(attempts, ["solve", "decide", "decide"])
        self.assertEqual(self.run_cli("--validate-only", "--limit", "1", "--levels", "low")[0], 0)

    def test_validator_detects_tampering(self):
        self.assertEqual(self.run_cli("--mock", "--pilot", "--limit", "2", "--workers", "2")[0], 0)
        self.assertEqual(self.run_cli("--validate-only", "--pilot", "--limit", "2")[0], 0)
        path = next((self.out / "raw" / "high").glob("*.decide.json"))
        saved = runner.api.read_json(path)
        saved["request"]["input"][1]["content"] += " (edited)"
        runner.api.atomic_json(path, saved)
        code, log = self.run_cli("--validate-only", "--pilot", "--limit", "2")
        self.assertEqual(code, 1)
        self.assertIn("decide request differs", log)


if __name__ == "__main__":
    unittest.main()
