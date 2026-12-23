"""Offline regressions for the OpenAI Experiment 1 runner."""
import io
import json
import os
import sys
import tempfile
import unittest
import urllib.error
from collections import Counter
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "exp1"))
import run_openai


MODEL_KEY = "gpt-6-luna-api"
with (ROOT / "configs/models.json").open() as f:
    MODEL = json.load(f)[MODEL_KEY]
with (ROOT / "data/exp1/prompts_core.jsonl").open() as f:
    PROBLEM = json.loads(next(f))
with (ROOT / "data/exp1/prompts_control.jsonl").open() as f:
    CONTROL = json.loads(next(f))


def response(*output, status="completed", reason=None, usage=None):
    return {
        "id": "resp_test_id",
        "model": MODEL["model_id"],
        "status": status,
        "incomplete_details": {"reason": reason} if reason else None,
        "output": list(output),
        "usage": usage,
    }


def message(*parts):
    return {"type": "message", "role": "assistant", "content": list(parts)}


def output_text(text):
    return {"type": "output_text", "text": text}


def read_records(directory, name):
    return [json.loads(line) for line in (directory / name).read_text().splitlines()]


class OpenAIRunnerTests(unittest.TestCase):
    def run_one(self, directory, responder, retries=0, stdout=None, levels="low"):
        """Exercise the live request/record path with a fake HTTP peer."""
        requests = []

        def intercept(request, timeout):
            self.assertEqual(request.full_url, "https://api.openai.com/v1/responses")
            body = json.loads(request.data)
            requests.append(body)
            result = responder(body)
            if isinstance(result, int):
                details = io.BytesIO(b'{"error":{"message":"fixture error"}}')
                raise urllib.error.HTTPError(request.full_url, result, "fixture error", {}, details)
            return io.BytesIO(json.dumps(result).encode())

        args = [
            "--model", directory.name, "--tier", "core", "--only-pilot",
            "--limit", "1", "--workers", "1", "--retries", str(retries),
            "--person", "test", "--out", str(directory),
        ]
        if levels is not None:
            args.extend(["--levels", levels])
        with patch.dict(os.environ, {"OPENAI_API_KEY": "offline-placeholder"}), \
             patch("urllib.request.urlopen", side_effect=intercept), patch("time.sleep"), \
             patch("socket.socket.connect", side_effect=AssertionError("unexpected network connection")), \
             redirect_stdout(stdout or io.StringIO()), redirect_stderr(io.StringIO()):
            result = run_openai.main(args)
        return result, requests

    def test_defaults_send_the_study_effort_on_each_stage(self):
        studies = [(MODEL_KEY, "gpt-6-luna", ["none", "low", "high"]),
                   ("gpt-6.2-sol-api", "gpt-6.2-sol", ["low", "high"])]
        prompts = (PROBLEM["turn1"], PROBLEM["turn2"], CONTROL["text"])
        for key, model_id, efforts in studies:
            with self.subTest(model=key), tempfile.TemporaryDirectory() as root:
                directory = Path(root) / key
                status, calls = self.run_one(directory, run_openai.mock_response, levels=None)
                self.assertEqual(status, 0)
                self.assertEqual({body["model"] for body in calls}, {model_id})
                observed = Counter((body["reasoning"]["effort"], body["input"][-1]["content"]) for body in calls)
                self.assertEqual(observed, Counter((effort, prompt) for effort in efforts for prompt in prompts))
                manifest = json.loads((directory / "manifest.json").read_text())
                self.assertEqual(manifest["runs"][-1]["levels"], efforts)

    def test_luna_cost_counts_reads_writes_and_ordinary_input_once(self):
        def respond(body):
            prompt = body["input"][-1]["content"]
            if prompt == PROBLEM["turn1"]:
                # 1,000 ordinary input + 4,000 cached reads + 7,000 writes at two lifetimes.
                usage = {"input_tokens": 12000, "output_tokens": 1000, "input_tokens_details": {
                    "cached_tokens": 4000, "cache_write_tokens": 7000,
                    "cache_write_tokens_details": {"ttl_30m_tokens": 3000, "ttl_12h_tokens": 4000}}}
            else:
                # A decision with only a write total uses the request's default 30m rate.
                writes = 1000 if prompt == PROBLEM["turn2"] else 0
                usage = {"input_tokens": 1000, "output_tokens": 0,
                         "input_tokens_details": {"cached_tokens": 0, "cache_write_tokens": writes}}
            return response(message(output_text("fixture")), usage=usage)

        with tempfile.TemporaryDirectory() as root:
            summary = io.StringIO()
            status, _ = self.run_one(Path(root) / MODEL_KEY, respond, stdout=summary)
            self.assertEqual(status, 0)
            total = next(line for line in summary.getvalue().splitlines() if line.startswith("Directory usage"))
            self.assertIn("$0.002240", total)
            self.assertIn("1000 cache-write tokens with unknown lifetime", summary.getvalue())

    def test_sol_cost_labels_unpriced_cache_usage(self):
        def respond(body):
            raw = run_openai.mock_response(body)
            raw["usage"] = {"input_tokens": 1000, "output_tokens": 100, "input_tokens_details": {
                "cached_tokens": 300, "cache_write_tokens": 400,
                "cache_write_tokens_details": {"ttl_30m_tokens": 250, "ttl_12h_tokens": 150}}}
            return raw

        with tempfile.TemporaryDirectory() as root:
            summary = io.StringIO()
            status, _ = self.run_one(Path(root) / "gpt-6.2-sol-api", respond, stdout=summary)
            self.assertEqual(status, 0)
            total = next(line for line in summary.getvalue().splitlines() if line.startswith("Directory usage"))
            self.assertIn("$0.006675 USD subtotal", total)
            self.assertIn("900 cached_input tokens", total)
            self.assertIn("450 cache_write_12h tokens", total)

    def test_normalizes_refusal_cutoff_and_missing_usage(self):
        hidden = {"type": "reasoning", "summary": [{"type": "summary_text", "text": "hidden"}]}
        refusal = message({"type": "refusal", "refusal": "I cannot answer."})
        cases = [
            (response(hidden, status="incomplete", reason="max_output_tokens"), "length", ""),
            (response(refusal), "refusal", ""),
            (response(status="incomplete", reason="content_filter"), "refusal", ""),
            (response(message(output_text("a"), output_text(" b"))), "stop", "a b"),
        ]
        for raw, finish_reason, content in cases:
            with self.subTest(finish_reason=finish_reason, content=content):
                call = run_openai.parse_response(raw, 1.5)
                self.assertEqual(call["finish_reason"], finish_reason)
                self.assertEqual(call["content"], content)
                self.assertIsNone(call.get("reasoning"))
                self.assertIsNone(call["reasoning_tokens"])
                self.assertEqual(call["usage"], {})
        for count in (None, 0, 123):
            usage = {"output_tokens": 235, "output_tokens_details": {}, "total_tokens": 535}
            if count is not None:
                usage["output_tokens_details"]["reasoning_tokens"] = count
            call = run_openai.parse_response(response(usage=usage), 0.3)
            self.assertEqual(call["reasoning_tokens"], count)
            self.assertEqual(call["usage"], usage)

    def test_turn_two_replays_only_visible_text_even_after_a_cutoff(self):
        first_part, last_part = "  partial work\n", "unfinished  "
        hidden = {"type": "reasoning", "encrypted_content": "secret", "summary": [
            {"type": "summary_text", "text": "private summary"}]}

        def responder(body):
            if body["input"] == [{"role": "user", "content": PROBLEM["turn1"]}]:
                return response(hidden, message(output_text(first_part), output_text(last_part)),
                                status="incomplete", reason="max_output_tokens")
            return response(message(output_text("DECISION: VERIFY")))

        with tempfile.TemporaryDirectory() as root:
            directory = Path(root) / MODEL_KEY
            status, requests = self.run_one(directory, responder)
            self.assertEqual(status, 0)
            self.assertEqual(len(requests), 3)
            for req in requests:
                self.assertEqual(req["reasoning"], {"effort": "low"})
                self.assertIs(req["store"], False)
                self.assertEqual(req["model"], MODEL["model_id"])
                for field in ("previous_response_id", "conversation", "instructions", "tools",
                              "temperature", "top_p", "seed"):
                    self.assertNotIn(field, req)
            decision, = [r for r in requests if len(r["input"]) == 3]
            self.assertEqual(decision["input"], [
                {"role": "user", "content": PROBLEM["turn1"]},
                {"role": "assistant", "content": first_part + last_part},
                {"role": "user", "content": PROBLEM["turn2"]},
            ])
            control, = [r for r in requests if r["input"] == [{"role": "user", "content": CONTROL["text"]}]]
            solve, = [r for r in requests if r["input"] == [{"role": "user", "content": PROBLEM["turn1"]}]]
            self.assertEqual(solve["max_output_tokens"], MODEL["max_solve"])
            self.assertEqual(decision["max_output_tokens"], MODEL["max_decide"])
            self.assertEqual(control["max_output_tokens"], MODEL["max_decide"])
            episode, = read_records(directory, "episodes.jsonl")
            self.assertEqual(episode["solve"]["finish_reason"], "length")
            self.assertEqual(episode["decide"]["content"], "DECISION: VERIFY")
            self.assertEqual(episode["T"], PROBLEM["T"])
            control_record, = read_records(directory, "control.jsonl")
            self.assertEqual(control_record["q"], CONTROL["q"])

    def test_empty_cutoff_is_terminal_and_skips_decision(self):
        def responder(body):
            if body["input"][0]["content"] == PROBLEM["turn1"]:
                return response(status="incomplete", reason="max_output_tokens")
            return response(message(output_text("DECISION: LOCK")))

        with tempfile.TemporaryDirectory() as root:
            directory = Path(root) / MODEL_KEY
            status, requests = self.run_one(directory, responder, retries=2)
            self.assertEqual(status, 0)
            self.assertEqual(len(requests), 2)
            episode, = read_records(directory, "episodes.jsonl")
            self.assertEqual(episode["solve"]["finish_reason"], "length")
            self.assertIsNone(episode["decide"])
            status, requests = self.run_one(directory, responder)
            self.assertEqual((status, requests), (0, []))

    def test_retrying_a_decision_uses_the_saved_solve(self):
        def responder(body):
            if len(body["input"]) == 3:
                return 503
            return response(message(output_text("original answer")))

        with tempfile.TemporaryDirectory() as root:
            directory = Path(root) / MODEL_KEY
            _, requests = self.run_one(directory, responder, retries=1)
            attempts = [r for r in requests if len(r["input"]) == 3]
            self.assertEqual(len(attempts), 2)
            self.assertEqual(attempts[0], attempts[1])
            self.assertEqual(sum(r["input"] == [{"role": "user", "content": PROBLEM["turn1"]}]
                                 for r in requests), 1)
            failed, = read_records(directory, "episodes.jsonl")
            self.assertEqual(failed["decide"]["finish_reason"], "error")
            status, retry = self.run_one(directory, lambda body: response(message(output_text("DECISION: LOCK"))))
            self.assertEqual(status, 0)
            self.assertIn(attempts[0], retry)
            self.assertFalse(any(r["input"] == [{"role": "user", "content": PROBLEM["turn1"]}] for r in retry))
            repaired = read_records(directory, "episodes.jsonl")[-1]
            self.assertIsNone(repaired["error"])
            self.assertEqual(repaired["solve"], failed["solve"])
            self.assertEqual(repaired["decide"]["content"], "DECISION: LOCK")

    def test_invalid_credentials_stop_before_the_next_job(self):
        with tempfile.TemporaryDirectory() as root:
            status, requests = self.run_one(Path(root) / MODEL_KEY, lambda body: 401, retries=2)
            self.assertNotEqual(status, 0)
            self.assertEqual(len(requests), 1)

    def test_interruption_before_the_episode_record_reuses_its_solve(self):
        def interrupt_decision(body):
            if len(body["input"]) == 3:
                raise KeyboardInterrupt
            return response(message(output_text("saved before interruption")))

        with tempfile.TemporaryDirectory() as root:
            directory = Path(root) / MODEL_KEY
            with self.assertRaises(KeyboardInterrupt):
                self.run_one(directory, interrupt_decision)
            status, retry = self.run_one(directory, lambda body: response(message(output_text("DECISION: VERIFY"))))
            self.assertEqual(status, 0)
            self.assertEqual(len(retry), 2)
            decide, = [r for r in retry if len(r["input"]) == 3]
            self.assertEqual(decide["input"][1]["content"], "saved before interruption")
            self.assertFalse(any(r["input"] == [{"role": "user", "content": PROBLEM["turn1"]}] for r in retry))

    def test_failed_response_for_content_is_terminal(self):
        for code in ("content_policy_violation", "invalid_prompt"):
            with self.subTest(code=code), tempfile.TemporaryDirectory() as root:
                directory = Path(root) / MODEL_KEY

                def responder(body):
                    if body["input"] == [{"role": "user", "content": PROBLEM["turn1"]}]:
                        raw = response(status="failed")
                        raw["error"] = {"code": code, "message": "fixture failure"}
                        return raw
                    return response(message(output_text("DECISION: VERIFY")))

                _, requests = self.run_one(directory, responder, retries=2)
                self.assertEqual(len(requests), 2)
                self.assertTrue(all(len(req["input"]) == 1 for req in requests))
                _, retry = self.run_one(directory, responder)
                self.assertEqual(retry, [])
                episode, = read_records(directory, "episodes.jsonl")
                self.assertIsNone(episode["decide"])
                if code == "content_policy_violation":
                    self.assertEqual(episode["solve"]["finish_reason"], "refusal")

    def test_recovered_server_failure_preserves_both_attempts_usage(self):
        def reply(text, input_tokens, output_tokens, cached=0):
            raw = response(message(output_text(text)), usage={
                "input_tokens": input_tokens, "output_tokens": output_tokens,
                "input_tokens_details": {"cached_tokens": cached},
            })
            raw["id"] = f"resp_fixture_{input_tokens}"
            return raw

        def first_run(body):
            if body["input"][0]["content"] == PROBLEM["turn1"]:
                raw = response(status="failed", usage={"input_tokens": 19, "output_tokens": 31,
                                                       "input_tokens_details": {"cached_tokens": 7}})
                raw.update(id="resp_transient_fixture", error={"code": "server_error", "message": "fixture failure"})
                return raw
            return reply("DECISION: VERIFY", 3, 2)

        def second_run(body):
            if len(body["input"]) == 3:
                return reply("DECISION: LOCK", 7, 5)
            return reply("recovered answer", 11, 13, cached=2)

        with tempfile.TemporaryDirectory() as root:
            directory = Path(root) / MODEL_KEY
            status, _ = self.run_one(directory, first_run)
            self.assertNotEqual(status, 0)
            summary = io.StringIO()
            status, calls = self.run_one(directory, second_run, stdout=summary)
            self.assertEqual(status, 0)
            self.assertEqual(len(calls), 2)
            self.assertRegex(summary.getvalue(), r"40 input.*9 cached.*51 output")
            raw_files = (directory / "raw").rglob("*.json")
            self.assertTrue(any("resp_transient_fixture" in path.read_text() for path in raw_files))


if __name__ == "__main__":
    unittest.main()
