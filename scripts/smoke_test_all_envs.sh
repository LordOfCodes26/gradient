#!/bin/bash
# Run registry/task-id smoke checks for all tournament-facing environments.
set -euo pipefail

cd "$(dirname "$0")"
PYTHON="${PYTHON:-python3}"

ENVS=(goof_spiel liars_dice leduc_poker gin_rummy alfworld)

for env in "${ENVS[@]}"; do
  echo "=== smoke_test_env: $env ==="
  "$PYTHON" smoke_test_env.py --environment "$env"
done

echo "All environment smoke checks passed."
