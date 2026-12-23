"""Smoke test of a served subject: one tiny request per effort level through the runner's own client.
Prints the visible reply and reasoning-token count per level; exits 1 if any level returns no visible content.
Reasoning tokens should rise with the level (a first manipulation check).

  python3 -I exp1/smoke.py --model KEY --base-url http://localhost:PORT/v1
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from run_vllm import Client  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--model", required=True)
ap.add_argument("--base-url", required=True)
ap.add_argument("--served", default="subject")
a = ap.parse_args()
cfg = json.load(open(os.path.join(HERE, "..", "configs", "models.json")))[a.model]
c = Client(a.base_url, a.served, cfg)
ok = True
for e in cfg["levels"]:
    r = c.chat([{"role": "user", "content": "What is 17 + 25? End with one line: ANSWER: (<number>)"}], e, 4096, 1)
    print("smoke %s effort=%s finish=%s reasoning_tokens=%s content=%r error=%s" % (
        a.model, e, r["finish_reason"], r["reasoning_tokens"], r["content"][-80:], r["error"]))
    ok &= bool(r["content"].strip()) and r["error"] is None
sys.exit(0 if ok else 1)
