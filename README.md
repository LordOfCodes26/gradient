# Environment Tournament Training (GRPO)

First-place **Gradient Environment Tournament** training stack: fine-tune LLMs with **GRPO** against interactive game environments (`EnvTask`).

## Supported environments

| `environment_name` | Notes |
|--------------------|--------|
| `goof_spiel` | Curriculum learning |
| `liars_dice` | Opponent modeling (default via variant override) |
| `leduc_poker` | Opponent modeling |
| `gin_rummy` | Opponent modeling |
| `alfworld` | Separate AgentGym server image |

## Quick start (GPU + Docker host)

### 1. Pre-flight (no GPU)

```bash
cd scripts
python smoke_test_env.py --environment liars_dice
```

### 2. Configure secrets

```bash
cp examples/run_enviroment.local.env.example examples/run_enviroment.local.env
# Edit MODEL, tokens, EXPECTED_REPO_NAME
```

### 3. Build images

```bash
chmod +x scripts/build_trainer_images.sh
./scripts/build_trainer_images.sh
```

### 4. Run training

```bash
chmod +x examples/run_enviroment.sh
./examples/run_enviroment.sh
```

Multi-model batch: copy `run_environment.local.env.example` → `run_environment.local.env`, then `./run_environment_task.sh`.

### 5. Experiment profiles (WandB)

```bash
chmod +x scripts/run_experiment.sh
./scripts/run_experiment.sh smoke liars_dice   # short run
./scripts/run_experiment.sh production gin_rummy
```

Defaults: [`configs/experiment_defaults.yaml`](configs/experiment_defaults.yaml).

## Trainer operator

```bash
cp .trainer.env.example .trainer.env
docker compose -f docker-compose.trainer.yml build
docker compose -f docker-compose.trainer.yml up -d trainer-api
```

Optional env server pool:

```bash
docker compose -f docker-compose.trainer.yml --profile env-servers up -d
```

Set `ORCHESTRATOR_IPS` in `.trainer.env` to validator IPs.

## Architecture

```
Orchestrator → Trainer API → clone miner repo → Docker training
                              ↓
                    ENVIRONMENT_SERVER_URLS (MCTS / AlfWorld)
                              ↓
                    train_grpo_env.py (TRL GRPO)
```

## Key paths

| Path | Purpose |
|------|---------|
| [`scripts/train_grpo_env.py`](scripts/train_grpo_env.py) | GRPO trainer |
| [`scripts/grpo_env_config.py`](scripts/grpo_env_config.py) | Model-size hyperparameters |
| [`scripts/envs/env_configs.py`](scripts/envs/env_configs.py) | Per-game registry |
| [`trainer/endpoints.py`](trainer/endpoints.py) | Trainer API |
| [`docs/SUBMISSION.md`](docs/SUBMISSION.md) | Miner submission contract |
| [`docs/RULES_ALIGNMENT.md`](docs/RULES_ALIGNMENT.md) | Checklist when rules publish |

## Requirements

- Linux host recommended
- NVIDIA GPU(s), Docker + NVIDIA Container Toolkit
- Python 3.10+ for smoke tests
- Training stack: see [`scripts/grpo_requirements.txt`](scripts/grpo_requirements.txt)

## Baseline tag

After a successful end-to-end run on your GPU host:

```bash
git tag -a tournament-v1-baseline -m "Validated EnvTask baseline"
```

Use that commit SHA as `training_commit_hash` for tournament registration.

## License

Apache 2.0 — see [LICENSE.md](LICENSE.md).
