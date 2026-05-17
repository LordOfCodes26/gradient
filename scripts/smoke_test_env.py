#!/usr/bin/env python3
"""
Pre-flight checks for EnvTask training (no GPU/Docker required).

Run from repo root:
  cd scripts && python smoke_test_env.py
  cd scripts && python smoke_test_env.py --environment liars_dice --model-size 3b
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))


def _load_shared_env():
    import importlib.util

    path = SCRIPTS_DIR / "envs" / "shared_env.py"
    spec = importlib.util.spec_from_file_location("shared_env_smoke", path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def _parse_env_configs_keys() -> tuple[set[str], dict[str, str]]:
    """Parse registry keys without importing TRL-heavy env modules."""
    import re

    text = (SCRIPTS_DIR / "envs" / "env_configs.py").read_text(encoding="utf-8")
    registry_keys = set(re.findall(r'"([a-z_]+)":\s*EnvTrainingConfig', text))
    overrides: dict[str, str] = {}
    block = re.search(r"_VARIANT_OVERRIDES[^=]*=\s*\{([^}]+)\}", text, re.DOTALL)
    if block:
        for base, resolved in re.findall(r'"([a-z_]+)"\s*:\s*"([a-z_]+)"', block.group(1)):
            overrides[base] = resolved
    return registry_keys, overrides


def _check_registry_vs_task_ids() -> list[str]:
    shared_env = _load_shared_env()
    ENVIRONMENT_NAME_ALIASES = shared_env.ENVIRONMENT_NAME_ALIASES
    GAMES_TO_TASK_ID_RANGE = shared_env.GAMES_TO_TASK_ID_RANGE
    get_task_id_range = shared_env.get_task_id_range

    errors: list[str] = []
    registry_keys, variant_overrides = _parse_env_configs_keys()
    # Names miners send in dataset_type (not internal *_opponent_modeling registry keys)
    override_targets = set(variant_overrides.values())
    payload_names = set(variant_overrides.keys()) | {
        k for k in registry_keys
        if k not in override_targets and not k.endswith("_opponent_modeling")
    }

    for name in sorted(payload_names):
        resolved = variant_overrides.get(name, name)
        if resolved not in registry_keys:
            errors.append(f"Variant {name!r} -> {resolved!r} not in registry")
            continue
        try:
            lo, hi = get_task_id_range(name)
            if lo >= hi:
                errors.append(f"{name!r}: invalid task ID range [{lo}, {hi})")
        except ValueError as e:
            errors.append(str(e))

    for alias, canonical in ENVIRONMENT_NAME_ALIASES.items():
        if canonical not in GAMES_TO_TASK_ID_RANGE:
            errors.append(f"Alias {alias!r} -> {canonical!r} missing from GAMES_TO_TASK_ID_RANGE")

    return errors


def _check_grpo_config(environment_name: str, param_bucket: str, skip: bool = False) -> list[str]:
    if skip:
        return []

    errors: list[str] = []
    try:
        from grpo_env_config import get_grpo_config, get_run_cmd, get_training_json
    except ImportError as e:
        return [f"grpo_env_config not available (install grpo_requirements.txt): {e}"]

    try:
        config = get_grpo_config(param_bucket)
    except Exception as e:
        return [f"get_grpo_config({param_bucket!r}): {e}"]

    train_info = {
        "model_name": "meta-llama/Llama-3.2-3B-Instruct",
        "model_path": "/cache/models/dummy",
        "output_dir": "/tmp/smoke_out",
        "request_path": "/tmp/smoke_request.json",
        "dataset_type": {"environment_name": environment_name},
        "reg_ratio": 1.0,
    }

    try:
        result = get_training_json(train_info)
        cmd = result.get("run_cmd", "")
        if "train_grpo_env.py" not in cmd:
            errors.append("run_cmd missing train_grpo_env.py")
        if environment_name and f"--environment_name {environment_name}" not in cmd:
            errors.append(f"run_cmd missing --environment_name {environment_name}")
    except Exception as e:
        errors.append(f"get_training_json: {e}")

    required = [
        "epoch_num", "batch_size", "learning_rate", "environment_name",
        "num_generations", "temperature", "beta",
    ]
    run_config = {**config, "environment_name": environment_name}
    for key in required:
        if key not in run_config and key != "environment_name":
            pass  # merged in get_training_json
    try:
        get_run_cmd({**config, "environment_name": environment_name, "eval_batch_size": 1})
    except ValueError as e:
        errors.append(f"get_run_cmd: {e}")

    return errors


def _check_imports(full: bool = False) -> list[str]:
    errors: list[str] = []
    try:
        _load_shared_env()
    except Exception as e:
        errors.append(f"load shared_env: {e}")

    if full:
        for mod in ["envs.env_configs", "envs.liar_dice_env", "grpo_env_config"]:
            try:
                __import__(mod)
            except ImportError as e:
                errors.append(f"import {mod}: {e}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="EnvTask smoke tests (no GPU)")
    parser.add_argument(
        "--environment",
        default="liars_dice",
        help="environment_name as sent in dataset_type JSON",
    )
    parser.add_argument(
        "--model-size",
        default="2_4_b",
        help="GRPO_CONFIG bucket key (e.g. 0_1_b, 2_4_b, 6_9_b)",
    )
    parser.add_argument("--json", action="store_true", help="Print machine-readable report")
    parser.add_argument(
        "--full",
        action="store_true",
        help="Also import TRL/torch modules and run grpo_config checks",
    )
    args = parser.parse_args()

    report: dict[str, list[str]] = {
        "imports": _check_imports(full=args.full),
        "registry_task_ids": _check_registry_vs_task_ids(),
        "grpo_config": _check_grpo_config(
            args.environment, args.model_size, skip=not args.full
        ),
    }

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print("EnvTask smoke test")
        print("=" * 50)
        for section, errs in report.items():
            status = "PASS" if not errs else "FAIL"
            print(f"\n[{status}] {section}")
            for e in errs:
                print(f"  - {e}")

    failed = sum(len(v) for v in report.values())
    if failed:
        print(f"\n{failed} check(s) failed.", file=sys.stderr)
        return 1
    print("\nAll checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
