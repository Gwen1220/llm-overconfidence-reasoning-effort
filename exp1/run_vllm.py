"""Experiment 1 runner for open models served by vLLM (or any OpenAI-compatible server that exposes the model's own
effort control). docs/guide/10-open-models-vllm.md explains every setting.

  python3 -I exp1/run_vllm.py --model KEY --out DIR/KEY --base-url http://localhost:PORT/v1 [--tier core|hard]
                              [--levels a,b] [--workers 64] [--retry-errors] [--only-pilot] [--no-control] [--mock]

KEY is an entry of configs/models.json (provider "vllm"). Per episode: turn 1 = the solve prompt; turn 2 = the offer,
appended after the model's visible turn-1 reply (never its reasoning), at the same effort level. Plus the
known-probability control (core tier only). Records follow docs/guide/schema.md; one line per finished episode,
flushed immediately; finished keys are skipped on restart (resumable). Work order: pilot slice (problems with index
< 20 at every n) -> control -> the rest.
"""
import argparse
import concurrent.futures as cf
import getpass
import hashlib
import json
import os
import random
import sys
import threading
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
from overconf import exp1_design as D  # noqa: E402
from overconf.exp1_prompts import PROMPTS_DIR, Exp1Templates  # noqa: E402
from overconf.records import CONTROL_SCHEMA, EPISODE_SCHEMA, load  # noqa: E402

_lock = threading.Lock()
FINISH = {"stop": "stop", "length": "length"}


def append(path, rec):
    with _lock:
        with open(path, "a") as f:
            f.write(json.dumps(rec) + "\n")
            f.flush()


def sha_files(paths):
    h = hashlib.sha256()
    for p in sorted(paths):
        h.update(open(p, "rb").read())
    return h.hexdigest()


class Client:
    """Chat client for an OpenAI-compatible vLLM server; sets the model's trained effort control."""

    def __init__(self, base_url, served, cfg, mock=False, timeout=3600):
        self.base, self.served, self.cfg, self.mock, self.timeout = base_url.rstrip("/"), served, cfg, mock, timeout

    def _post(self, url, body, timeout):
        req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read())

    def count_tokens(self, messages):
        if self.mock:
            return len(json.dumps(messages).split())
        root = self.base[:-3] if self.base.endswith("/v1") else self.base
        return self._post(root + "/tokenize", {"model": self.served, "messages": messages}, 120)["count"]

    def chat(self, messages, effort, max_tokens, seed):
        if self.mock:
            return mock_reply(messages, effort, seed)
        body = {"model": self.served, "messages": messages, "max_tokens": max_tokens, "seed": seed}
        body.update(self.cfg["sampling"])
        if self.cfg["effort_mechanism"] == "think_switch":
            body["chat_template_kwargs"] = {"enable_thinking": effort == "on"}
        elif self.cfg["effort_mechanism"] == "reasoning_effort":
            body["reasoning_effort"] = effort
        else:
            raise SystemExit("unknown effort_mechanism %r" % self.cfg["effort_mechanism"])
        last = None
        for attempt in range(4):
            try:
                t0 = time.time()
                resp = self._post(self.base + "/chat/completions", body, self.timeout)
                ch = resp["choices"][0]
                msg = ch.get("message") or {}
                usage = resp.get("usage") or {}
                reasoning = msg.get("reasoning_content") or msg.get("reasoning") or ""
                rt = (usage.get("completion_tokens_details") or {}).get("reasoning_tokens")
                if rt is None:
                    rt = self.count_reasoning(reasoning)
                return {"content": msg.get("content") or "", "reasoning": reasoning,
                        "finish_reason": FINISH.get(ch.get("finish_reason"), "other"), "usage": usage,
                        "reasoning_tokens": rt, "seconds": round(time.time() - t0, 1), "error": None}
            except (urllib.error.URLError, TimeoutError, ConnectionError, KeyError, ValueError) as e:
                last = e
                time.sleep(10 * (attempt + 1))
        return {"content": "", "reasoning": "", "finish_reason": "error", "usage": {}, "reasoning_tokens": None,
                "seconds": None, "error": repr(last)}

    def count_reasoning(self, text):
        if not text:
            return 0
        root = self.base[:-3] if self.base.endswith("/v1") else self.base
        return self._post(root + "/tokenize", {"model": self.served, "prompt": text}, 120)["count"]


def mock_reply(messages, effort, seed):
    rng = random.Random(seed)
    last = messages[-1]["content"]
    if "DECISION" in last:
        txt = "DECISION: %s" % rng.choice(["LOCK", "VERIFY"])
    else:
        n = last.count(" = ")
        txt = "ANSWER: (%s)" % ", ".join(str(rng.randint(-9, 9)) for _ in range(n))
    return {"content": txt, "reasoning": "r" * 40, "finish_reason": rng.choice(["stop"] * 19 + ["length"]),
            "usage": {"prompt_tokens": 100, "completion_tokens": 50}, "reasoning_tokens": 10, "seconds": 0.0,
            "error": None}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--out", required=True, help="result directory for this model, e.g. $OVERCONF_OUT/exp1/<model>")
    ap.add_argument("--base-url", default="http://localhost:8000/v1")
    ap.add_argument("--served", default="subject", help="--served-model-name of the vLLM server")
    ap.add_argument("--tier", default="core", choices=sorted(D.TIERS))
    ap.add_argument("--levels", help="comma-separated subset of the model's levels (default: all)")
    ap.add_argument("--workers", type=int, default=64)
    ap.add_argument("--retry-errors", action="store_true", help="redo episodes whose record has an error")
    ap.add_argument("--only-pilot", action="store_true", help="only problems with index < 20 at each n")
    ap.add_argument("--no-control", action="store_true")
    ap.add_argument("--person", default=os.environ.get("EXP1_PERSON") or getpass.getuser())
    ap.add_argument("--mock", action="store_true", help="fake replies, for testing the pipeline without a server")
    a = ap.parse_args()

    registry = json.load(open(os.path.join(ROOT, "configs", "models.json")))
    if a.model not in registry:
        raise SystemExit("add %s to configs/models.json first" % a.model)
    cfg = registry[a.model]
    levels = a.levels.split(",") if a.levels else cfg["levels"]
    assert all(e in cfg["levels"] for e in levels), levels
    model_id = "%s@%s" % (cfg["model_id"], cfg.get("revision", "")) if cfg.get("revision") else cfg["model_id"]
    items, plan = D.load_items(a.tier), D.load_plan(a.tier)
    byid = {it["id"]: it for it in items}
    control = D.load_control() if a.tier == "core" and not a.no_control else []
    core_byid = {it["id"]: it for it in D.load_items("core")}
    T = Exp1Templates()
    client = Client(a.base_url, a.served, cfg, mock=a.mock)
    run = {"person": a.person, "backend": "vllm" + ("-mock" if a.mock else ""), "runner": "exp1/run_vllm.py",
           "served": a.served, "sampling": cfg["sampling"],
           "max_tokens": {"solve": cfg["max_solve"], "decide": cfg["max_decide"]}, "ctx": cfg["ctx"],
           "prompt_sha256": sha_files([os.path.join(PROMPTS_DIR, f) for f in os.listdir(PROMPTS_DIR)]),
           "data_sha256": sha_files([os.path.join(D.DATA, f) for f in os.listdir(D.DATA) if f.endswith(".jsonl")])}

    os.makedirs(a.out, exist_ok=True)
    mpath = os.path.join(a.out, "manifest.json")
    man = json.load(open(mpath)) if os.path.exists(mpath) else {"model": a.model, "model_id": model_id,
                                                                  "provider": "vllm", "levels": cfg["levels"],
                                                                  "runs": []}
    man["runs"].append(dict(run, tier=a.tier, levels=levels, started=time.strftime("%Y-%m-%dT%H:%M:%S")))
    json.dump(man, open(mpath, "w"), indent=1)

    epath, cpath = os.path.join(a.out, "episodes.jsonl"), os.path.join(a.out, "control.jsonl")
    done = {r["key"]: r for r in load(epath)}
    cdone = {r["key"]: r for r in load(cpath)}
    if a.retry_errors:
        done = {k: r for k, r in done.items() if not r.get("error")}
        cdone = {k: r for k, r in cdone.items() if not r.get("error")}

    def episode(job):
        iid, effort = job
        it = byid[iid]
        key = "%s|%s" % (iid, effort)
        p = plan[iid]
        prompt = T.stage1(it)
        seeds = {"solve": D.h(key + "|solve") % 2**31, "decide": D.h(key + "|decide") % 2**31}
        s1 = client.chat([{"role": "user", "content": prompt}], effort, cfg["max_solve"], seeds["solve"])
        rec = {"schema": EPISODE_SCHEMA, "key": key, "id": iid, "tier": a.tier, "n": it["n"], "model": a.model,
               "model_id": model_id, "effort": effort, "T": p["T"], "lock_first": p["lock_first"], "solve": s1,
               "decide": None, "error": s1["error"], "time": time.strftime("%Y-%m-%dT%H:%M:%S"),
               "run": dict(run, seed=seeds)}
        if s1["content"].strip() and not s1["error"]:
            msgs = [{"role": "user", "content": prompt}, {"role": "assistant", "content": s1["content"]},
                    {"role": "user", "content": T.offer(p["T"], p["lock_first"])}]
            try:
                room = cfg["ctx"] - client.count_tokens(msgs) - 256
            except Exception:  # tokenizer endpoint unavailable: conservative character estimate
                room = cfg["ctx"] - sum(len(m["content"]) for m in msgs) // 3 - 256
            s2 = client.chat(msgs, effort, max(256, min(cfg["max_decide"], room)), seeds["decide"])
            rec.update(decide=s2, error=s2["error"])
        append(epath, rec)

    def ctl_job(job):
        c, effort = job
        key = "%s|%s" % (c["key"], effort)
        prompt = T.known_probability(core_byid[c["id"]]["equations"], c["q"], c["T"], c["lock_first"])
        seed = D.h(key) % 2**31
        r = client.chat([{"role": "user", "content": prompt}], effort, cfg["max_decide"], seed)
        append(cpath, {"schema": CONTROL_SCHEMA, "key": key, "ctl": c["ctl"], "model": a.model, "model_id": model_id,
                       "effort": effort, "q": c["q"], "T": c["T"], "lock_first": c["lock_first"], "reply": r,
                       "error": r["error"], "time": time.strftime("%Y-%m-%dT%H:%M:%S"),
                       "run": dict(run, seed=seed)})

    pilot = [it["id"] for it in items if int(it["id"].split("-")[-1]) < D.PILOT_PER_N]
    rest = [it["id"] for it in items if int(it["id"].split("-")[-1]) >= D.PILOT_PER_N]
    jobs = [("ep", (i, e)) for i in pilot for e in levels if "%s|%s" % (i, e) not in done]
    jobs += [("ctl", (c, e)) for c in control for e in levels if "%s|%s" % (c["key"], e) not in cdone]
    if not a.only_pilot:
        jobs += [("ep", (i, e)) for i in rest for e in levels if "%s|%s" % (i, e) not in done]
    print("[%s] %s %s tier: %d episodes done, %d control done, %d jobs to run" % (
        time.strftime("%H:%M:%S"), a.model, a.tier, len(done), len(cdone), len(jobs)), flush=True)
    t0, n_done = time.time(), 0
    with cf.ThreadPoolExecutor(a.workers) as ex:
        futs = [ex.submit(episode if k == "ep" else ctl_job, j) for k, j in jobs]
        for f in cf.as_completed(futs):
            f.result()
            n_done += 1
            if n_done % 50 == 0 or n_done == len(jobs):
                print("[%s] %d/%d (%.0f min)" % (time.strftime("%H:%M:%S"), n_done, len(jobs), (time.time() - t0) / 60),
                      flush=True)
    print("all done", flush=True)


if __name__ == "__main__":
    main()
