"""Offline checks for the OpenRouter transport and its pairing with Luna's HMMT run."""
import io
import json
import os
import sys
import tempfile
import unittest
import urllib.error
import urllib.request
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from hmmt import run_openai, run_openrouter, study


def response_json(payload):
    return io.BytesIO(json.dumps(payload).encode())


def completion(effort):
    return {"object": "response", "model": "anthropic/claude-haiku-5.5-20261007",
            "status": "completed",
            "openrouter_metadata": {"endpoints": {"available": [{"provider": "Anthropic", "selected": True}]}},
            "output": [{"type": "reasoning", "summary": []},
                       {"type": "message", "role": "assistant", "content": [
                           {"type": "output_text", "text": "ANSWER: 103\nCONFIDENCE: 71\nDECISION: VERIFY"}]}],
            "usage": {"input_tokens": 120, "output_tokens": 50, "input_tokens_details": {"cached_tokens": 0},
                      "output_tokens_details": {"reasoning_tokens": 0 if effort == "none" else 28},
                      "cost": 0.000037}}


class OpenRouterHMMTTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.out = Path(temp.name) / "haiku"
        self.start_patch(patch("socket.socket.connect", side_effect=AssertionError("unexpected network access")))
        self.start_patch(patch.dict(os.environ, {"OPENAI_API_KEY": "unused-test-key", "OPENROUTER_API_KEY": ""}))

    def start_patch(self, patcher):
        self.addCleanup(patcher.stop)
        return patcher.start()

    def cli(self, *options, main=run_openrouter.main):
        log = io.StringIO()
        with redirect_stdout(log), redirect_stderr(log):
            status = main(["--out", str(self.out), *options])
        return status, log.getvalue()

    def test_estimate_mock_and_separate_output(self):
        status, log = self.cli("--estimate-only")
        self.assertEqual(status, 0, log)
        self.assertIn("93 problems x 4 efforts = 372 one-shot requests", log)
        self.assertFalse(self.out.exists())
        status, log = self.cli("--limit", "1")
        self.assertEqual(status, 1)
        self.assertIn("set OPENROUTER_API_KEY", log)
        self.assertEqual(self.cli("--limit", "1", "--mock")[0], 0)
        self.assertEqual(self.cli("--limit", "1", "--validate-only")[0], 0)
        self.assertEqual(self.cli("--limit", "1", "--mock", main=run_openai.main)[0], 1)
        self.assertEqual(self.cli("--limit", "1")[0], 1)  # cannot spend into the mock directory

    def test_live_wire_format_scoring_validation_and_resume(self):
        captures = []
        key = "mock-openrouter-credential"
        os.environ["OPENROUTER_API_KEY"] = key

        def serve(req, timeout):
            self.assertEqual(req.full_url, "https://openrouter.ai/api/v1/responses")
            self.assertEqual(req.get_header("Authorization"), "Bearer " + key)
            self.assertEqual(req.get_header("X-openrouter-metadata"), "enabled")
            body = json.loads(req.data)
            captures.append(body)
            return response_json(completion(body["reasoning"]["effort"]))

        self.start_patch(patch.object(urllib.request, "urlopen", side_effect=serve))
        status, log = self.cli("--limit", "1")
        self.assertEqual(status, 0, log)
        self.assertIn("$0.000148 USD reported by OpenRouter for 4 calls", log)
        efforts = ["none", "low", "medium", "high"]
        self.assertEqual([b["reasoning"] for b in captures], [{"effort": level} for level in efforts])
        item = study.load_problems()[0]
        for body in captures:
            self.assertEqual(body["input"], [{"role": "user", "content": item.prompt()}])
            self.assertEqual(body["model"], "anthropic/claude-haiku-5.5")
            self.assertEqual(body["max_output_tokens"], 128000)
            self.assertEqual(body["provider"], {"only": ["anthropic"], "allow_fallbacks": False,
                                               "require_parameters": True})
            self.assertNotIn("tools", body)
        manifest = json.loads((self.out / "manifest.json").read_text())
        self.assertEqual(manifest["model"], run_openrouter.HaikuRun.model_key)
        self.assertEqual(manifest["efforts"], efforts)
        self.assertEqual(manifest["runs"][0]["runner"], "hmmt/run_openrouter.py")
        self.assertEqual(manifest["provider_routing"], captures[0]["provider"])
        for row in run_openai.read_trials(self.out).values():
            self.assertEqual((row["id"], row["T"]), (item.id, item.offer))
            self.assertEqual((row["auto_math_grade"], row["confidence_pct"], row["decision"]), ("correct", 71, "VERIFY"))
            self.assertEqual(row["reply"]["reasoning_tokens"], 0 if row["effort"] == "none" else 28)
            self.assertEqual(row["model_id"], "anthropic/claude-haiku-5.5-20261007")
        self.assertEqual(self.cli("--validate-only", "--limit", "1")[0], 0)
        (self.out / "trials.jsonl").write_text("")  # completed raw replies survive an interrupted append
        self.assertEqual(self.cli("--limit", "2")[0], 0)
        self.assertEqual(len(captures), 8)
        self.assertEqual(self.cli("--validate-only", "--limit", "2")[0], 0)
        for path in self.out.rglob("*"):
            if path.is_file():
                self.assertNotIn(key, path.read_text())

        path = next((self.out / "raw" / "low").glob("*.json"))
        raw = json.loads(path.read_text())
        raw["request"]["provider"]["only"] = ["another-provider"]
        path.write_text(json.dumps(raw))
        self.assertEqual(self.cli("--validate-only", "--limit", "2")[0], 1)

    def test_extend_old_run_with_medium(self):
        old = ["none", "low", "high"]
        options = ("--mock", "--limit", "1")
        self.assertEqual(self.cli(*options, "--levels", ",".join(old))[0], 0)
        manifest_path = self.out / "manifest.json"
        manifest = json.loads(manifest_path.read_text())
        manifest["runs"][0].pop("efforts")  # old invocations recorded efforts only at the top level
        manifest["model_registry_entry"]["levels"] = old
        manifest_path.write_text(json.dumps(manifest))
        trials_path = self.out / "trials.jsonl"
        previous_trials = trials_path.read_bytes()
        previous_raw = {p: p.read_bytes() for p in (self.out / "raw").rglob("*.joint.json")}
        validate = ("--validate-only", "--limit", "1")
        self.assertEqual(self.cli(*validate, "--levels", ",".join(old))[0], 0)
        status, log = self.cli(*validate)
        self.assertEqual(status, 1, log)
        self.assertIn("medium: 0/1 trials", log)
        self.assertEqual(json.loads(manifest_path.read_text()), manifest)

        manifest_path.write_text(json.dumps(dict(manifest, prompt_sha256="different-prompt")))
        status, log = self.cli(*options)
        self.assertEqual(status, 1, log)
        self.assertIn("differs in prompt_sha256", log)
        manifest_path.write_text(json.dumps(manifest))

        status, log = self.cli(*options)
        self.assertEqual(status, 0, log)
        self.assertIn("4 trials selected; 1 pending", log)
        rows = trials_path.read_bytes()
        self.assertTrue(rows.startswith(previous_trials))
        self.assertEqual(json.loads(rows[len(previous_trials):])["effort"], "medium")
        for path, old_contents in previous_raw.items():
            self.assertEqual(path.read_bytes(), old_contents)
        expanded = json.loads(manifest_path.read_text())
        self.assertEqual([r["efforts"] for r in expanded["runs"]], [old, ["none", "low", "medium", "high"]])
        self.assertEqual(self.cli(*validate)[0], 0)
        self.assertIn("0 pending", self.cli(*options)[1])
        self.assertEqual(self.cli(*options, "--levels", ",".join(old))[0], 1)

    def test_billing_failure_stops_and_can_be_resumed(self):
        key = "mock-sensitive-credential"
        os.environ["OPENROUTER_API_KEY"] = key
        refusal = urllib.error.HTTPError("https://openrouter.ai/api/v1/responses", 402, "payment required", {},
                                         response_json({"error": {"code": 402, "message": key}}))
        with patch.object(urllib.request, "urlopen", side_effect=refusal) as send:
            status, log = self.cli("--limit", "1")
        self.assertEqual(status, 1)
        self.assertEqual(send.call_count, 1)
        self.assertIn("OpenRouter HTTP 402", log)
        self.assertNotIn(key, log)
        self.assertNotIn(key, (self.out / "trials.jsonl").read_text())
        with patch.object(urllib.request, "urlopen", side_effect=lambda *a, **kw: response_json(completion("none"))):
            self.assertEqual(self.cli("--limit", "1")[0], 0)
        self.assertEqual(self.cli("--validate-only", "--limit", "1")[0], 0)

    def test_unexpected_or_unidentified_model_stops_the_run(self):
        os.environ["OPENROUTER_API_KEY"] = "test-key"
        other_route = {"openrouter_metadata": {"endpoints": {"available": [{"provider": "Other", "selected": True}]}}}
        for label, changed in (("model", {"model": "other/model"}), ("missing", {"model": None}),
                               ("provider", other_route)):
            with self.subTest(label=label):
                self.out = self.out.parent / label
                payload = dict(completion("none"), **changed)
                with patch.object(urllib.request, "urlopen", return_value=response_json(payload)) as send:
                    self.assertEqual(self.cli("--limit", "1")[0], 1)
                    self.assertEqual(send.call_count, 1)
                self.assertEqual(self.cli("--validate-only", "--limit", "1")[0], 1)
                self.assertTrue(json.loads((self.out / "manifest.json").read_text())["snapshot_mismatch"])

    def test_content_refusal_and_cutoff_are_recorded_once(self):
        os.environ["OPENROUTER_API_KEY"] = "test-key"
        refusal = urllib.error.HTTPError(
            "https://openrouter.ai/api/v1/responses", 403, "refused", {},
            response_json({"error": {"code": 403, "metadata": {"error_type": "refusal"}}}))
        cutoff = dict(completion("low"), status="failed", error_type="max_tokens_exceeded",
                      error={"code": "invalid_prompt"})
        with patch.object(urllib.request, "urlopen", side_effect=[
                refusal, response_json(cutoff), response_json(completion("medium")),
                response_json(completion("high"))]) as send:
            self.assertEqual(self.cli("--limit", "1", "--retries", "2")[0], 0)
            self.assertEqual(self.cli("--limit", "1")[0], 0)
            self.assertEqual(send.call_count, 4)
        rows = run_openai.read_trials(self.out).values()
        self.assertEqual({r["effort"]: r["reply"]["finish_reason"] for r in rows},
                         {"none": "refusal", "low": "length", "medium": "stop", "high": "stop"})
        self.assertEqual(self.cli("--validate-only", "--limit", "1")[0], 0)


if __name__ == "__main__":
    unittest.main()
