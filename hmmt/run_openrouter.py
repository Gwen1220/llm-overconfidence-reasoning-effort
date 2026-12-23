#!/usr/bin/env python3
"""Run the frozen one-shot HMMT study with Claude Haiku via OpenRouter."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from exp1 import run_openai as api
from hmmt import run_openai as study_runner
from hmmt import study


class HaikuRun(study_runner.OneShotRun):
    model_key = "claude-haiku-5.5-openrouter"
    model_id = "anthropic/claude-haiku-5.5"
    backend = "openrouter"
    default_efforts = study.COMPARISON_EFFORTS
    previous_efforts = study.EFFORTS

    @staticmethod
    def request(cfg, effort, messages, cap):
        body = api.build_request(cfg["model_id"], effort, messages, cap)
        body["provider"] = cfg["provider_routing"]
        return body

    @staticmethod
    def send(body, api_key, timeout):
        return api.post(body, api_key, timeout, openrouter=True)

    @staticmethod
    def model_mismatch(cfg, payload):
        served = payload.get("model")
        if served or payload.get("output") or payload.get("status") == "completed":
            if served not in cfg["served_model_ids"]:
                return f"requested {cfg['model_id']}, OpenRouter returned {served or 'no model ID'}"
        metadata = payload.get("openrouter_metadata") or {}
        endpoints = (metadata.get("endpoints") or {}).get("available") or []
        providers = [e.get("provider") for e in endpoints if e.get("selected")]
        for provider in [payload.get("provider"), *providers]:
            if isinstance(provider, str) and provider.lower() not in cfg["provider_routing"]["only"]:
                return f"OpenRouter returned an unexpected provider: {provider}"
        return None


def main(argv=None):
    return study_runner.main(argv, runner=HaikuRun)


if __name__ == "__main__":
    sys.exit(main())
