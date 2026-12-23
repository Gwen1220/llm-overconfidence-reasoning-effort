#!/bin/bash
# Ablation (LOG Step 46): the two-turn decide step WITHOUT the confidence question (hmmt/prompt_offer_noconf.txt), on
# the stored solves of the 2 x 2. Only decide calls run: solves.jsonl is copied from two/<model>/ and reused.
#   OVERCONF_OUT=... VENV=<vLLM env> bash experiments/hmmt-open-2026-12-09/submit_noconf.sh [model filter, e.g. 'qwen3-8b|qwen3-32b']
# Results: $OVERCONF_OUT/hmmt-open-2026-12-09/two-noconf/<model>/twoturn.jsonl; grades are those of two/<model>/.
set -euo pipefail
O=${OVERCONF_OUT:?set OVERCONF_OUT}; V=${VENV:?set VENV}
B=$O/hmmt-open-2026-12-09; R=../hmmt/run_vllm.py; FILTER=${1:-.}
S="env $(env | grep -o -E '^(SLURM|SBATCH)[A-Z_]*' | sed 's/^/-u /' | tr '\n' ' ')"   # submitting from inside a dev job
PERSONAL=/data/user_data/$USER/hf_hub      # gpt-oss-20b and Qwen3-8B snapshots; the others are in the shared cache

sub() {  # model levels "serving env" "caps" "sbatch options"
  local model=$1 levels=$2 serve=$3 caps=$4 opts=$5
  echo "$model" | grep -qE "$FILTER" || return 0
  mkdir -p "$B/two-noconf/$model"
  [ -s "$B/two-noconf/$model/solves.jsonl" ] || cp "$B/two/$model/solves.jsonl" "$B/two-noconf/$model/solves.jsonl"
  $S MODEL=$model VENV=$V OVERCONF_OUT=$O OUT=$B/two-noconf RUNNER=$R $serve \
    RUNNER_ARGS="--design two --levels $levels $caps --offer-prompt prompt_offer_noconf.txt" \
    sbatch --job-name=hmmt-noconf-$model $opts ${SBATCH_EXTRA:-} jobs/exp1_vllm.sbatch
}

BIG="--max-tokens 120000 --ctx 131072"; SMALL="--max-tokens 40000 --ctx 40960"
G1="--gres=gpu:1 --mem=64G"; G4="--gres=gpu:4 --mem=128G --cpus-per-task=16"

sub qwen3-8b    off,on    "HF_HUB_CACHE=$PERSONAL"                     "$SMALL" "$G1 --time=${T_8B:-02:00:00}"
sub qwen3-32b   off,on    "FORCE_TP=4"                                 "$SMALL" "$G4 --time=${T_32B:-02:00:00}"
sub gpt-oss-20b low,high  "FORCE_MAXLEN=131072 HF_HUB_CACHE=$PERSONAL" "$BIG"   "$G1 --time=${T_OSS:-06:00:00}"
sub qwen3.8-27b low,xhigh "FORCE_TP=4 FORCE_MAXLEN=131072"             "$BIG --workers 24" "$G4 --time=${T_27B:-06:00:00}"
