#!/bin/bash
# Full HMMT grid on the open models: 4 models x 2 designs = 8 jobs. Run from the repository root on Babel:
#   OVERCONF_OUT=/data/user_data/$USER/over_confidence VENV=<vllm env> bash experiments/hmmt-open-2026-12-09/submit_grid.sh [filter]
# An optional filter (grep pattern on "<design>-<model>", e.g. "one-" or "qwen3-8b") submits a subset.
# Single turn (one): every level of the model. Two turns (two): lowest and highest level, crossed (2 x 2).
# All 93 problems; finished keys are skipped, so a resubmitted job continues where the last one stopped.
# SBATCH_EXTRA adds sbatch options, e.g. SBATCH_EXTRA=--dependency=afterany:<jobid> to start after a job that writes to
# the same output folder (two jobs must never write to one folder at the same time).
set -euo pipefail
O=${OVERCONF_OUT:?set OVERCONF_OUT}; V=${VENV:?set VENV}
B=$O/hmmt-open-2026-12-09; R=../hmmt/run_vllm.py; FILTER=${1:-.}
S="env $(env | grep -o -E '^(SLURM|SBATCH)[A-Z_]*' | sed 's/^/-u /' | tr '\n' ' ')"   # submitting from inside a dev job
PERSONAL=/data/user_data/$USER/hf_hub      # gpt-oss-20b and Qwen3-8B snapshots; the others are in the shared cache

sub() {  # design model levels "serving env" "caps" "sbatch options"
  local design=$1 model=$2 levels=$3 serve=$4 caps=$5 opts=$6
  echo "$design-$model" | grep -qE "$FILTER" || return 0
  $S MODEL=$model VENV=$V OVERCONF_OUT=$O OUT=$B/$design RUNNER=$R $serve \
    RUNNER_ARGS="--design $design --levels $levels $caps" \
    sbatch --job-name=hmmt-$design-$model $opts ${SBATCH_EXTRA:-} jobs/exp1_vllm.sbatch
}

BIG="--max-tokens 120000 --ctx 131072"; SMALL="--max-tokens 40000 --ctx 40960"
G1="--gres=gpu:1 --mem=64G"; G4="--gres=gpu:4 --mem=128G --cpus-per-task=16"

sub one gpt-oss-20b low,medium,high "FORCE_MAXLEN=131072 HF_HUB_CACHE=$PERSONAL" "$BIG" "$G1 --time=${T_OSS_ONE:-04:00:00}"
sub two gpt-oss-20b low,high        "FORCE_MAXLEN=131072 HF_HUB_CACHE=$PERSONAL" "$BIG" "$G1 --time=${T_OSS_TWO:-06:00:00}"
sub one qwen3-8b    off,on          "HF_HUB_CACHE=$PERSONAL"                     "$SMALL" "$G1 --time=${T_8B_ONE:-04:00:00}"
sub two qwen3-8b    off,on          "HF_HUB_CACHE=$PERSONAL"                     "$SMALL" "$G1 --time=${T_8B_TWO:-06:00:00}"
sub one qwen3-32b   off,on          "FORCE_TP=4"                                 "$SMALL" "$G4 --time=${T_32B_ONE:-04:00:00}"
sub two qwen3-32b   off,on          "FORCE_TP=4"                                 "$SMALL" "$G4 --time=${T_32B_TWO:-06:00:00}"
sub one qwen3.8-27b low,medium,xhigh "FORCE_TP=4 FORCE_MAXLEN=131072"            "$BIG --workers 24" "$G4 --time=${T_27B_ONE:-08:00:00}"
sub two qwen3.8-27b low,xhigh       "FORCE_TP=4 FORCE_MAXLEN=131072"             "$BIG --workers 24" "$G4 --time=${T_27B_TWO:-10:00:00}"
