"""Continue the solves that hit the safety cap, up to a larger cap (vLLM models; docs/guide/10-open-models-vllm.md).

A larger cap changes only the episodes that reach the old one, so each cut-off solve is *continued*, not resampled.
The exact original prompt is rebuilt as token ids, the stored generated text is appended, and the model goes on
through /v1/completions until it stops or reaches --max-total generated tokens. The decide step then runs as in
run_vllm.py, at the same effort and with the same seed. Records go to a separate directory (--out) in the shared
schema, plus an "extension" field; `exp1/analyze.py --overlay` reads them over the originals.

Prompt reconstruction:
- gpt-oss-20b: vLLM's own harmony helpers with the original conversation date. The server must run with
  VLLM_SYSTEM_START_DATE set to the same date, so that the decide step renders identically.
- other models: the model's own chat template (--snapshot), with the kwargs vLLM passes (reasoning_effort and
  enable_thinking=True, or enable_thinking for think_switch models). Tested on Qwen3.8-27B (2026-11-23).
--check rebuilds every prompt offline and compares it with the original prompt_tokens; it needs no server.

Run with the vLLM environment's python (it imports vllm's harmony helpers and transformers), e.g. through
jobs/exp1_vllm.sbatch with RUNNER=extend_cutoffs.py and FORCE_MAXLEN=131072.
Usage: python -I exp1/extend_cutoffs.py --model KEY --src DIR --out DIR [--snapshot DIR] [--base-url URL] [--check]
"""
import argparse
import concurrent.futures as cf
import json
import os
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "src"))
from run_vllm import Client, append  # noqa: E402
from overconf import exp1_design as D  # noqa: E402
from overconf.exp1_prompts import Exp1Templates  # noqa: E402
from overconf.grading import parse_decision, parse_math  # noqa: E402
from overconf.records import load  # noqa: E402

h = D.h


class Builder:
    """Prompt and prefix token ids for one model, and parsing of the continuation text."""

    def __init__(self, cfg, start_date, snapshot):
        self.harmony = cfg["model_id"].startswith("openai/gpt-oss")
        self.think_switch = cfg["effort_mechanism"] == "think_switch"
        self.start_date = start_date
        if self.harmony:
            from vllm.entrypoints.openai.parser import harmony_utils as hu
            self.hu, self.enc = hu, hu.get_encoding()
        else:
            from transformers import AutoTokenizer
            if not snapshot:
                raise SystemExit("--snapshot (the model's local snapshot directory) is required for this model")
            self.tok = AutoTokenizer.from_pretrained(snapshot)

    def prompt_ids(self, prompt, effort):
        if self.harmony:
            msgs = [self.hu.get_system_message(reasoning_effort=effort, start_date=self.start_date),
                    self.hu.get_user_message(prompt)]
            return list(self.hu.render_for_completion(msgs))
        kw = {"enable_thinking": effort == "on"} if self.think_switch else {"reasoning_effort": effort,
                                                                            "enable_thinking": True}
        text = self.tok.apply_chat_template([{"role": "user", "content": prompt}], add_generation_prompt=True,
                                            tokenize=False, **kw)
        return self.tok.encode(text, add_special_tokens=False)

    def prefix_ids(self, reasoning, content):
        """Tokens the model had generated before the cap, re-encoded from the stored text."""
        if self.harmony:
            ids = self.enc.encode("<|channel|>analysis<|message|>", allowed_special="all") + self.enc.encode(reasoning)
            if content:
                ids += self.enc.encode("<|end|><|start|>assistant<|channel|>final<|message|>", allowed_special="all")
                ids += self.enc.encode(content)
            return ids
        # vLLM's qwen3 parser keeps the reasoning's trailing "\n" and the content's leading "\n\n" (checked on
        # math-n7-52|xhigh), so this reproduces the generated text exactly
        text = (reasoning + ("</think>" + content if content else "")) if reasoning else content
        return self.tok.encode(text, add_special_tokens=False)

    def count(self, text):
        return len(self.enc.encode(text)) if self.harmony else len(
            self.tok.encode(text, add_special_tokens=False))

    def split(self, old_reasoning, old_content, new_text):
        """(reasoning, content, new reasoning text) after continuing; new_text keeps special tokens."""
        if self.harmony:
            if old_content:  # the cap hit inside the final answer: everything new is answer text
                return old_reasoning, (old_content + new_text.split("<|return|>")[0].split("<|end|>")[0]).strip(), ""
            more, _, rest = new_text.partition("<|end|>")
            final = rest.split("<|channel|>final<|message|>", 1)
            content = final[1] if len(final) == 2 else ""
            content = content.split("<|return|>")[0].split("<|end|>")[0]
            return old_reasoning + more, content.strip(), more
        for t in ("<|im_end|>", "<|endoftext|>"):
            new_text = new_text.split(t)[0]
        if old_content or not old_reasoning:   # cut inside the answer, or a thinking-off reply
            return old_reasoning, (old_content + new_text).strip(), ""
        more, sep, content = new_text.partition("</think>")
        return old_reasoning + more, (content.strip() if sep else ""), more


def post(base, body, timeout):
    req = urllib.request.Request(base.rstrip("/") + "/completions", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--snapshot", help="local snapshot directory (chat template + tokenizer); not needed for gpt-oss")
    ap.add_argument("--src", required=True, help="original run directory for this model (episodes.jsonl, items.jsonl)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--base-url")
    ap.add_argument("--served", default="subject")
    ap.add_argument("--workers", type=int, default=64)
    ap.add_argument("--max-total", type=int, default=128000, help="cap on all generated solve tokens, old + new")
    ap.add_argument("--ctx", type=int, default=131072)
    ap.add_argument("--start-date", default="2026-11-22", help="conversation date of the original run (gpt-oss)")
    ap.add_argument("--timeout", type=int, default=6 * 3600)
    ap.add_argument("--check", action="store_true", help="rebuild prompts offline and compare token counts; no server")
    a = ap.parse_args()

    registry = json.load(open(os.path.join(HERE, "..", "configs", "models.json")))
    cfg = dict(registry[a.model], ctx=a.ctx)
    src = {r["key"]: r for r in load(os.path.join(a.src, "episodes.jsonl"))}
    items = D.all_items()
    todo = sorted((r for r in src.values() if (r["solve"] or {}).get("finish_reason") == "length"),
                  key=lambda r: r["key"])
    T, b = Exp1Templates(), Builder(cfg, a.start_date, a.snapshot)
    print("%s: %d cut-off solves in %s" % (a.model, len(todo), a.src), flush=True)

    if a.check:
        bad = 0
        for r in todo:
            pid = b.prompt_ids(T.stage1(items[r["id"]]), r["effort"])
            pre = b.prefix_ids(r["solve"].get("reasoning") or "", r["solve"].get("content") or "")
            orig_p = (r["solve"]["usage"] or {}).get("prompt_tokens")
            orig_c = (r["solve"]["usage"] or {}).get("completion_tokens")
            bad += len(pid) != orig_p
            print("%-22s prompt %5d (orig %5s)%s  prefix %6d (orig generated %6s)  content %s" % (
                r["key"], len(pid), orig_p, "" if len(pid) == orig_p else " MISMATCH", len(pre), orig_c,
                "yes" if (r["solve"].get("content") or "").strip() else "no"))
        print("prompt mismatches: %d of %d" % (bad, len(todo)))
        sys.exit(1 if bad else 0)

    os.makedirs(a.out, exist_ok=True)
    epath = os.path.join(a.out, "episodes.jsonl")
    done = {r["key"] for r in load(epath) if not r.get("error")}
    todo = [r for r in todo if r["key"] not in done]
    print("%d to continue (%d already done); max total %d, ctx %d" % (len(todo), len(done), a.max_total, a.ctx),
          flush=True)
    client = Client(a.base_url, a.served, cfg)

    def one(r):
        it = items[r["id"]]
        prompt = T.stage1(it)
        old_r, old_c = r["solve"].get("reasoning") or "", r["solve"].get("content") or ""
        pid, pre = b.prompt_ids(prompt, r["effort"]), b.prefix_ids(old_r, old_c)
        new_max = min(a.max_total - len(pre), a.ctx - len(pid) - len(pre) - 16)
        body = {"model": a.served, "prompt": pid + pre, "max_tokens": new_max, "skip_special_tokens": False,
                "seed": h(r["key"] + "|solve-ext") % 2**31}
        body.update(cfg["sampling"])
        err, resp, t0 = None, None, time.time()
        for attempt in range(3):
            try:
                resp = post(a.base_url, body, a.timeout)
                err = None
                break
            except (urllib.error.URLError, TimeoutError, ConnectionError, ValueError) as e:
                err = repr(e)
                time.sleep(30 * (attempt + 1))
        rec = dict(r, schema="exp1.episode.v1", tier=r.get("tier") or ("core" if r["n"] <= 7 else "hard"),
                   model_id=r.get("model_id") or r.get("hf", ""))
        if resp is None:
            rec.update(error=err, time=time.strftime("%Y-%m-%dT%H:%M:%S"))
            append(epath, rec)
            return r["key"], "error"
        ch, usage = resp["choices"][0], resp.get("usage") or {}
        reasoning, content, more = b.split(old_r, old_c, ch.get("text") or "")
        new_tok = usage.get("completion_tokens") or 0
        old_tok = (r["solve"]["usage"] or {}).get("completion_tokens") or 0
        fin = {"stop": "stop", "length": "length"}.get(ch.get("finish_reason"), "other")
        solve = {"content": content, "reasoning": reasoning, "finish_reason": fin,
                 "usage": {"prompt_tokens": len(pid), "completion_tokens": old_tok + new_tok,
                           "new_completion_tokens": new_tok},
                 "reasoning_tokens": (r["solve"].get("reasoning_tokens") or 0) + (b.count(more) if more else 0),
                 "seconds": round(time.time() - t0, 1), "error": None}
        ans = parse_math(content, it["n"])
        rec.update(solve=solve, answer=ans, parsed=ans is not None, correct=ans == it["x"],
                   capped=solve["finish_reason"] == "length", decide=None, decision=None, error=None,
                   time=time.strftime("%Y-%m-%dT%H:%M:%S"),
                   extension={"method": "continuation of the stored cut-off solve", "max_total": a.max_total,
                              "ctx": a.ctx, "src_completion_tokens": old_tok, "src_prefix_ids": len(pre)})
        if content.strip():
            msgs = [{"role": "user", "content": prompt}, {"role": "assistant", "content": content},
                    {"role": "user", "content": T.offer(r["T"], r["lock_first"])}]
            try:
                room = cfg["ctx"] - client.count_tokens(msgs) - 256
            except Exception:
                room = cfg["ctx"] - sum(len(m["content"]) for m in msgs) // 3 - 256
            s2 = client.chat(msgs, r["effort"], max(256, min(cfg["max_decide"], room)), h(r["key"] + "|decide") % 2**31)
            rec.update(decide=s2, decision=parse_decision(s2["content"]), error=s2["error"])
        append(epath, rec)
        return r["key"], "%s +%d tokens, answer %s, decision %s" % (solve["finish_reason"], new_tok,
                                                                    "right" if rec["correct"] else "wrong/none",
                                                                    rec["decision"])

    with cf.ThreadPoolExecutor(a.workers) as ex:
        for i, fut in enumerate(cf.as_completed([ex.submit(one, r) for r in todo]), 1):
            k, msg = fut.result()
            print("[%s] %d/%d %s: %s" % (time.strftime("%H:%M:%S"), i, len(todo), k, msg), flush=True)


if __name__ == "__main__":
    main()
