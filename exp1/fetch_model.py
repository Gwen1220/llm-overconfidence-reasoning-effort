"""Fetch or verify the pinned snapshot of a vLLM model in configs/models.json (idempotent; prints the local path).

  python exp1/fetch_model.py MODEL_KEY        # needs huggingface_hub (present in any vLLM environment)

The cache is the standard Hugging Face one (HF_HUB_CACHE / HF_HOME). On Babel, keep weights in the shared cache or
under /data/user_data, never in $HOME (docs/guide/10-open-models-vllm.md). Only the files vLLM needs are fetched.
"""
import json
import os
import sys
import time

from huggingface_hub import snapshot_download

HERE = os.path.dirname(os.path.abspath(__file__))
PATTERNS = ["*.json", "*.safetensors", "*.jinja", "*.txt", "*.model", "*.tiktoken", "*.py"]


def fetch(key):
    cfg = json.load(open(os.path.join(HERE, "..", "configs", "models.json")))[key]
    t0 = time.time()
    try:
        path = snapshot_download(repo_id=cfg["model_id"], revision=cfg["revision"], allow_patterns=PATTERNS,
                                 ignore_patterns=["original/*", "metal/*"])
    except PermissionError as e:
        sys.exit("cannot write to the Hugging Face cache (%s). Set HF_HUB_CACHE to the cache that holds this "
                 "model's snapshot, or to a writable one (Babel: /data/user_data/$USER/hf_hub)." % e)
    n = sum(1 for f in os.listdir(path) if f.endswith(".safetensors"))
    print("%s\t%s\t%d safetensors\t%.0fs" % (key, path, n, time.time() - t0), flush=True)
    return path


if __name__ == "__main__":
    for k in sys.argv[1:]:
        fetch(k)
