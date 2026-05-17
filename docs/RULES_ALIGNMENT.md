# Rules alignment checklist

Run this when tournament rules are published. Update this file if official names differ.

## 1. Environment names

Payload `dataset_type.environment_name` must match registry keys in `scripts/envs/env_configs.py` **or** aliases in `scripts/envs/shared_env.py`.

| Tournament name (expected) | Registry key | Task ID range key | Env server image |
|----------------------------|--------------|-------------------|------------------|
| `goof_spiel` | `goof_spiel` | `goof_spiel` / `goofspiel` | `phoenixbeaudry/game:mcts-api` |
| `liars_dice` | `liars_dice` → opponent modeling variant | `liars_dice` | `phoenixbeaudry/game:mcts-api` |
| `leduc_poker` | `leduc_poker` → opponent modeling | `leduc_poker` | `phoenixbeaudry/game:mcts-api` |
| `gin_rummy` | `gin_rummy` → opponent modeling | `gin_rummy` | `phoenixbeaudry/game:mcts-api` |
| `alfworld` | `alfworld` | *(no range in shared_env — add if used)* | `affinefoundation/agentgym:alfworld` |

**Variant routing:** `_VARIANT_OVERRIDES` in `env_configs.py` maps base names to `*_opponent_modeling` implementations.

## 2. Smoke test matrix

```bash
cd scripts
for env in goof_spiel liars_dice leduc_poker gin_rummy; do
  python smoke_test_env.py --environment "$env" || exit 1
done
```

On a GPU host with Docker:

```bash
# From configs/experiment_defaults.yaml rules_matrix
for env in goof_spiel liars_dice leduc_poker gin_rummy alfworld; do
  ENV_NAME="$env" DATASET_TYPE="{\"environment_name\": \"$env\"}" \
    HOURS_TO_COMPLETE=1 MAX_STEPS=50 \
    ./examples/run_enviroment.sh
done
```

## 3. Model list

Confirm each announced base model has a bucket in `scripts/grpo_env_config.py` (`GRPO_CONFIG`). Add a bucket or map model name overrides in `get_training_json()` if needed.

## 4. Time budget

Map `hours_to_complete` to `--max-steps` in launch scripts. Default batch script uses `MAX_STEPS=900` for 3-hour runs.

## 5. Scoring

| If scoring uses… | Focus changes in… |
|------------------|-------------------|
| Win rate / game reward | `rollout_reward_func` in `scripts/envs/*` |
| Eval loss | Reasoning mode + eval callback in `train_grpo_env.py` |

## 6. New environment

1. Add `GAMES_TO_TASK_ID_RANGE` entry in `shared_env.py`
2. Implement `scripts/envs/<game>_env.py`
3. Register in `env_configs.py`
4. Deploy HTTP game server; document image in this table
5. Re-run smoke matrix
