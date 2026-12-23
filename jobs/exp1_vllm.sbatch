#!/bin/bash
# Experiment 1 on one open model served by vLLM: one Slurm job per model (docs/guide/10-open-models-vllm.md).
# Template for CMU Babel (partition, QoS and excluded nodes below); adapt the #SBATCH lines for another cluster.
#
# Submit from the repository root, with the model's GPUs on the command line (configs/models.json -> vllm.gpus):
#   S="env $(env | grep -o -E '^(SLURM|SBATCH)[A-Z_]*' | sed 's/^/-u /')"   # only needed inside another job
#   $S MODEL=qwen3-8b VENV=/path/to/vllm-env OVERCONF_OUT=/data/user_data/$USER/over_confidence \
#      sbatch --job-name=exp1-qwen3-8b --gres=gpu:1 --time=12:00:00 jobs/exp1_vllm.sbatch
# Options (environment): RUNNER_ARGS (e.g. "--tier hard", "--retry-errors", "--only-pilot"), FORCE_TP, FORCE_MAXLEN,
# RUNNER (default run_vllm.py; extend_cutoffs.py for cut-off continuation), OUT (default $OVERCONF_OUT/exp1).
#
# Start-up follows an earlier Babel project's runbook: wait for readiness, detect a stalled or dead server, retry once with
# NCCL_P2P_DISABLE flipped. Multi-GPU (TP > 1) jobs start with NCCL_P2P_DISABLE=1: on Babel's PCIe-only nodes some
# multi-card NCCL initialisations hang forever after "vLLM is using nccl==..." (four hangs on three nodes in an earlier
# project; seen again on 2026-11-23). The server runs in its own process group, so several jobs can share a node.
#SBATCH --partition=general
#SBATCH --qos=normal
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --requeue
#SBATCH --exclude=babel-w9-32,babel-n5-28,babel-u5-28,babel-x5-16,babel-q5-24,babel-o5-32
#SBATCH --output=/home/%u/logs/sbatch/%j-%x-%N.out
#SBATCH --error=/home/%u/logs/sbatch/%j-%x-%N.err
set -uo pipefail

: "${MODEL:?set MODEL to a key of configs/models.json}"
: "${VENV:?set VENV to a Python environment with vLLM}"
REPO=${REPO:-${SLURM_SUBMIT_DIR:-$PWD}}
OUT=${OUT:-${OVERCONF_OUT:?set OVERCONF_OUT or OUT}/exp1}/$MODEL
RUNNER=${RUNNER:-run_vllm.py}
source "$VENV/bin/activate"   # FlashInfer's JIT needs the environment's ninja on PATH
cd "$REPO"

# serving settings from the registry
eval "$(python3 -I - "$MODEL" <<'PY'
import json, shlex, sys
c = json.load(open("configs/models.json"))[sys.argv[1]]
v = c["vllm"]
print("TP=%d MAXLEN=%d PARSER=%s" % (v["tp"], v["max_model_len"], shlex.quote(v.get("reasoning_parser", ""))))
for k, val in v.get("env", {}).items():
    print("export %s=%s" % (k, shlex.quote(str(val))))
PY
)"
TP=${FORCE_TP:-$TP}
MAXLEN=${FORCE_MAXLEN:-$MAXLEN}
PARSER_FLAG=""; [ -n "$PARSER" ] && PARSER_FLAG="--reasoning-parser $PARSER"
PORT=$((20000 + SLURM_JOB_ID % 20000))
mkdir -p "$OUT"; L=$OUT/run.log
t() { echo "[$(date -u +%FT%TZ)] $*" | tee -a "$L"; }
t "job $SLURM_JOB_ID on $(hostname): model $MODEL tp=$TP maxlen=$MAXLEN port=$PORT runner=$RUNNER (restart ${SLURM_RESTART_COUNT:-0})"
nvidia-smi -L

# 1. verify the pinned snapshot (re-download if the cache was wiped), then serve from the local path offline
SNAP=$(python "$REPO/exp1/fetch_model.py" "$MODEL" 2>>"$L" | tail -1 | cut -f2)
[ -d "$SNAP" ] || { t "model snapshot missing after fetch"; exit 3; }
t "snapshot $SNAP"
export HF_HUB_OFFLINE=1 NCCL_DEBUG=${NCCL_DEBUG:-WARN}
if [ -z "${NCCL_P2P_DISABLE:-}" ]; then
  if [ "$TP" -gt 1 ]; then export NCCL_P2P_DISABLE=1; else export NCCL_P2P_DISABLE=0; fi
fi

READY_MIN=${READY_MIN:-60}; STALL_MIN=${STALL_MIN:-8}
start_vllm() {
  setsid vllm serve "$SNAP" --served-model-name subject --port "$PORT" --tensor-parallel-size "$TP" \
    --max-model-len "$MAXLEN" --gpu-memory-utilization 0.90 --max-num-seqs 64 $PARSER_FLAG > "$1" 2>&1 &
  VLLM_PID=$!
}
stop_vllm() { kill -- -"$VLLM_PID" 2>/dev/null; sleep 10; kill -9 -- -"$VLLM_PID" 2>/dev/null; }
wait_ready() {   # 0 ready, 1 died, 2 stalled, 3 timeout
  local i; for i in $(seq 1 $((READY_MIN * 6))); do
    curl -sf "http://localhost:$PORT/v1/models" > /dev/null && return 0
    kill -0 "$VLLM_PID" 2>/dev/null || return 1
    [ $(( $(date +%s) - $(stat -c %Y "$1") )) -gt $((STALL_MIN * 60)) ] && return 2
    sleep 10
  done; return 3
}
for attempt in 1 2; do
  VLOG=$OUT/vllm-$SLURM_JOB_ID-$attempt.log
  t "vLLM start, attempt $attempt, NCCL_P2P_DISABLE=$NCCL_P2P_DISABLE"
  start_vllm "$VLOG"; wait_ready "$VLOG"; RC=$?
  [ $RC -eq 0 ] && break
  case $RC in 1) t "vLLM died, see $VLOG";; 2) t "vLLM stalled ($STALL_MIN min without a log line), see $VLOG";; 3) t "vLLM not ready after $READY_MIN min";; esac
  stop_vllm
  [ $attempt -eq 2 ] && { t "vLLM failed twice on $(hostname), giving up (resubmit excluding this node)"; exit 4; }
  [ "$TP" -gt 1 ] && export NCCL_P2P_DISABLE=$((1 - NCCL_P2P_DISABLE))
done
t "vLLM ready"
trap 'stop_vllm' EXIT

# 2. smoke: one tiny request per effort level through the runner's client
python3 -I "$REPO/exp1/smoke.py" --model "$MODEL" --base-url "http://localhost:$PORT/v1" >> "$L" 2>&1 \
  && t "smoke ok" || { t "smoke failed, see $L"; exit 5; }

# 3. the grid (resumable; pilot slice and control first)
python3 -I "$REPO/exp1/$RUNNER" --model "$MODEL" --out "$OUT" --base-url "http://localhost:$PORT/v1" \
  --served subject --workers 64 ${RUNNER_ARGS:-} >> "$L" 2>&1 &
wait $!; RC=$?
t "runner exit $RC"
exit $RC
