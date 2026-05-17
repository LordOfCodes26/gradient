# Miner submission contract (EnvTask)

Tournament trainers clone your GitHub repository at a pinned commit and run the same entrypoints as this project.

## What you register

| Field | Description |
|-------|-------------|
| `training_repo` | Public GitHub URL of this repo (or your fork) |
| `training_commit_hash` | Full SHA of the commit to run (e.g. tag `tournament-v1-baseline`) |

## What the orchestrator sends

```json
{
  "task_type": "EnvTask",
  "model": "org/model-name",
  "dataset": "dummy",
  "dataset_type": { "environment_name": "liars_dice" },
  "hours_to_complete": 3,
  "expected_repo_name": "task-123-output",
  "file_format": "s3"
}
```

## Required repo layout

Trainers expect these paths relative to the repo root:

| Path | Role |
|------|------|
| `scripts/text_trainer.py` | Container entry orchestration |
| `scripts/train_grpo_env.py` | GRPO training |
| `scripts/grpo_env_config.py` | Hyperparameter CLI builder |
| `scripts/envs/` | Rollout + reward functions |
| `dockerfiles/standalone-text-trainer.dockerfile` | Training image |
| `dockerfiles/trainer-downloader.dockerfile` | Model prefetch |

## CLI (must remain compatible)

```bash
python text_trainer.py \
  --task-id <id> \
  --model <hf_model_id> \
  --dataset dummy \
  --dataset-type '{"environment_name": "<name>"}' \
  --task-type EnvTask \
  --file-format s3 \
  --hours-to-complete <hours> \
  --expected-repo-name <repo_name>
```

## Runtime environment variables

| Variable | Required | Purpose |
|----------|----------|---------|
| `ENVIRONMENT_SERVER_URLS` | Yes | Comma-separated game server base URLs |
| `WANDB_API_KEY` or `WANDB_TOKEN` | No | Online metrics |
| `HUGGINGFACE_TOKEN` | For upload | Push checkpoint to Hub |

## Checkpoint output

Checkpoints must be written under:

```
/app/checkpoints/<task_id>/<expected_repo_name>/
```

(mapped from host `outputs/` in local scripts).

## Supported `environment_name` values

See [RULES_ALIGNMENT.md](./RULES_ALIGNMENT.md). Registry keys in `scripts/envs/env_configs.py`; task IDs in `scripts/envs/shared_env.py`.

## Pre-submit checklist

1. `cd scripts && python smoke_test_env.py --environment <name>`
2. Full GPU run: `examples/run_enviroment.sh` with `run_enviroment.local.env`
3. Tag commit: `git tag tournament-vX.Y`
4. Register tag SHA as `training_commit_hash`
