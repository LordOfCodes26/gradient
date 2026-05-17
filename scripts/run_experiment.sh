#!/bin/bash
# Run a named experiment profile from configs/experiment_defaults.yaml
# Requires: yq (https://github.com/mikefarah/yq), Docker, NVIDIA GPU
set -euo pipefail

PROFILE="${1:-smoke}"
ENV_NAME="${2:-}"

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CONFIG="$REPO_ROOT/configs/experiment_defaults.yaml"

if ! command -v yq >/dev/null 2>&1; then
  echo "yq is required. Install: https://github.com/mikefarah/yq" >&2
  exit 1
fi

HOURS=$(yq -r ".${PROFILE}.hours_to_complete // 1" "$CONFIG")
MAX_STEPS=$(yq -r ".${PROFILE}.max_steps // 50" "$CONFIG")
WANDB_PROJECT=$(yq -r ".wandb.project" "$CONFIG")

if [ -z "$ENV_NAME" ]; then
  ENV_NAME=$(yq -r ".${PROFILE}.environments[0]" "$CONFIG")
fi

export HOURS_TO_COMPLETE="$HOURS"
export MAX_STEPS="$MAX_STEPS"
export WANDB_PROJECT="$WANDB_PROJECT"
export DATASET_TYPE="{\"environment_name\": \"${ENV_NAME}\"}"

echo "Profile=$PROFILE environment=$ENV_NAME hours=$HOURS max_steps=$MAX_STEPS wandb=$WANDB_PROJECT"
exec "$REPO_ROOT/examples/run_enviroment.sh"
