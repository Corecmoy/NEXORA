"""Low-priority, opt-in background trainer for reviewed NEXORA examples.

It never reads Telegram memory or raw chat logs. It trains a candidate in a
separate process, gates promotion on validation loss, records held-out test
metrics for audit, and atomically promotes only a candidate that improves validation.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

try:
    import fcntl
except ImportError:  # pragma: no cover - this worker is intended for Linux hosts
    fcntl = None

STOP = False


def stop(_signum, _frame):
    global STOP
    STOP = True


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def read_metrics(path: Path) -> float:
    report = json.loads(path.read_text(encoding="utf-8"))
    value = report.get("metrics", {}).get("loss")
    if not isinstance(value, (int, float)):
        raise ValueError("Evaluation report has no numeric metrics.loss")
    return float(value)


def run_reward(args, checkpoint: Path, report_path: Path) -> dict:
    reward_script = Path(__file__).resolve().parent / "reward.py"
    subprocess.run([
        sys.executable, str(reward_script),
        "--checkpoint", str(checkpoint),
        "--out", str(report_path),
        "--device", "cpu",
    ], check=True, env={
        **os.environ,
        "OMP_NUM_THREADS": str(args.threads),
        "MKL_NUM_THREADS": str(args.threads),
        "OPENBLAS_NUM_THREADS": str(args.threads),
    })
    report = json.loads(report_path.read_text(encoding="utf-8"))
    if not isinstance(report.get("points"), int) or not isinstance(report.get("possible_points"), int):
        raise ValueError("Reward report is missing integer points")
    return report


def reward_gate(candidate_reward: dict, baseline_reward: dict | None, minimum_points: int) -> str | None:
    candidate_points = int(candidate_reward.get("points", -1))
    # Report regression against the active checkpoint first when both gates fail.
    if baseline_reward is not None and candidate_points < int(baseline_reward.get("points", -1)):
        return f"reward {candidate_points} is below active checkpoint reward {baseline_reward.get('points')}"
    if candidate_points < minimum_points:
        return f"reward {candidate_points} is below required floor {minimum_points}"
    return None


def run_cycle(args, last_digest: str | None) -> str | None:
    train_path, validation_path, test_path = map(Path, (args.train, args.validation, args.test))
    for item in (train_path, validation_path, test_path):
        if not item.is_file() or item.stat().st_size == 0:
            print(f"[trainer] waiting: missing/empty reviewed split: {item}", flush=True)
            return last_digest

    current_digest = digest(train_path) + digest(validation_path) + digest(test_path)
    if last_digest == current_digest:
        print("[trainer] reviewed corpus is unchanged; skipping this cycle", flush=True)
        return last_digest
    root = Path(__file__).resolve().parent
    trainer = root / "train.py"
    evaluator = root / "evaluate.py"
    candidate = Path(args.candidate)
    candidate.parent.mkdir(parents=True, exist_ok=True)
    validation_report = candidate.with_suffix(".validation.json")
    baseline_validation_report = candidate.with_suffix(".baseline-validation.json")

    active = Path(args.active)
    active_tokenizer_type = None
    active_signature = None
    if active.is_file():
        try:
            import torch
            active_payload = torch.load(active, map_location="cpu", weights_only=True)
            active_tokenizer = active_payload.get("tokenizer", {})
            active_config = active_payload.get("model_config", {})
            active_tokenizer_type = active_tokenizer.get("type")
            active_signature = (
                active_tokenizer_type,
                int(active_config.get("vocab_size", -1)),
                int(active_config.get("context_length", -1)),
                int(active_config.get("width", -1)),
                int(active_config.get("layers", -1)),
                int(active_config.get("heads", -1)),
            )
        except Exception as exc:
            raise ValueError(f"Cannot inspect active checkpoint architecture: {exc}") from exc

    command = [
        sys.executable, str(trainer),
        "--data", str(train_path),
        "--validation-data", str(validation_path),
        "--out", str(candidate),
        "--steps", str(args.steps),
        "--batch-size", str(args.batch_size),
        "--context", str(args.context),
        "--tokenizer-vocab-size", str(args.tokenizer_vocab_size),
        "--width", str(args.width),
        "--layers", str(args.layers),
        "--heads", str(args.heads),
        "--lr", str(getattr(args, "lr", 1e-4)),
        "--eval-every", str(max(1, args.steps // 4)),
        "--eval-batches", str(getattr(args, "eval_batches", 16)),
        "--device", args.device,
        "--seed", str(int(time.time()) % 2147483647),
    ]
    # Resume only when the tokenizer vocabulary and every architecture dimension match.
    requested_signature = (
        "nexora-bpe-v1", args.tokenizer_vocab_size, args.context,
        args.width, args.layers, args.heads,
    )
    if active.is_file() and active_signature == requested_signature:
        command += ["--resume", args.active]
    print("[trainer] starting isolated candidate training", flush=True)
    subprocess.run(command, check=True, env={
        **os.environ,
        "OMP_NUM_THREADS": str(args.threads),
        "MKL_NUM_THREADS": str(args.threads),
        "OPENBLAS_NUM_THREADS": str(args.threads),
        "TOKENIZERS_PARALLELISM": "false",
    })

    common = [
        sys.executable, str(evaluator), "--max-windows", str(args.max_windows),
        "--device", args.device,
        "--prompt", "Привет! Как дела?",
        "--prompt", "Объясни простыми словами, что такое нейронная сеть.",
        "--prompt", "Как начать изучать Python?",
        "--prompt", "Сколько будет 17 умножить на 23?",
        "--prompt", "Что ты умеешь и чего пока не умеешь?",
    ]
    validation_command = common + ["--data", str(validation_path)]
    subprocess.run(validation_command + ["--checkpoint", str(candidate), "--out", str(validation_report)], check=True)
    candidate_loss = read_metrics(validation_report)

    # Reward is a second, behavioral gate alongside validation loss.
    # It never trains on the model's own generated text; it only scores fixed tests.
    candidate_reward_path = candidate.with_suffix(".reward.json")
    candidate_reward = run_reward(args, candidate, candidate_reward_path)
    baseline_reward = None
    if active.is_file():
        baseline_reward_path = candidate.with_suffix(".baseline-reward.json")
        baseline_reward = run_reward(args, active, baseline_reward_path)
    rejection = reward_gate(candidate_reward, baseline_reward, int(getattr(args, "min_reward_points", 0)))
    if rejection:
        print(f"[trainer] rejected candidate: {rejection}; active model unchanged", flush=True)
        candidate.unlink(missing_ok=True)
        return current_digest

    candidate_payload = __import__("torch").load(candidate, map_location="cpu", weights_only=True)
    candidate_tokenizer = candidate_payload.get("tokenizer", {})
    candidate_config = candidate_payload.get("model_config", {})
    candidate_signature = (
        candidate_tokenizer.get("type"),
        int(candidate_config.get("vocab_size", -1)),
        int(candidate_config.get("context_length", -1)),
        int(candidate_config.get("width", -1)),
        int(candidate_config.get("layers", -1)),
        int(candidate_config.get("heads", -1)),
    )
    if active.is_file() and active_signature == candidate_signature:
        subprocess.run(validation_command + ["--checkpoint", args.active, "--out", str(baseline_validation_report)], check=True)
        baseline_loss = read_metrics(baseline_validation_report)
        if candidate_loss > baseline_loss + args.max_loss_regression:
            print(f"[trainer] rejected candidate: validation loss {candidate_loss:.4f} > baseline {baseline_loss:.4f}", flush=True)
            candidate.unlink(missing_ok=True)
            return current_digest
    elif active.is_file():
        if not args.allow_initial and candidate_loss > args.max_initial_test_loss:
            print(
                f"[trainer] rejected architecture/tokenizer migration: validation loss {candidate_loss:.4f} "
                f"exceeds migration ceiling {args.max_initial_test_loss:.4f}; active model unchanged",
                flush=True,
            )
            candidate.unlink(missing_ok=True)
            return current_digest
        print(f"[trainer] architecture/tokenizer migration {active_signature} -> {candidate_signature}; losses are not directly comparable", flush=True)
    elif not args.allow_initial and candidate_loss > args.max_initial_test_loss:
        print(
            f"[trainer] refusing initial checkpoint: validation loss {candidate_loss:.4f} "
            f"exceeds validation safety ceiling {args.max_initial_test_loss:.4f}",
            flush=True,
        )
        candidate.unlink(missing_ok=True)
        return current_digest
    test_report = candidate.with_suffix(".test-evaluation.json")
    test_command = common + ["--data", str(test_path), "--checkpoint", str(candidate), "--out", str(test_report)]
    subprocess.run(test_command, check=True)
    test_loss = read_metrics(test_report)

    # Persist a transparent progress ledger. A badge is earned only from the fixed,
    # reproducible benchmark; weak topics become the next curriculum priorities.
    progress_path = active.parent / "learning-progress.json"
    previous_progress = {}
    if progress_path.is_file():
        try:
            previous_progress = json.loads(progress_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            previous_progress = {}
    earned = int(candidate_reward["points"])
    total_earned = int(previous_progress.get("total_points", 0)) + earned
    badges = list(previous_progress.get("badges", []))
    if candidate_reward["passed"] == len(candidate_reward["tasks"]) and "Первый безошибочный тест" not in badges:
        badges.append("Первый безошибочный тест")
    if earned > int((baseline_reward or {}).get("points", 0)) and "Прогресс в обучении" not in badges:
        badges.append("Прогресс в обучении")
    progress = {
        "format": "nexora-learning-progress-v1",
        "total_points": total_earned,
        "last_reward_points": earned,
        "last_possible_points": int(candidate_reward["possible_points"]),
        "last_score_percent": candidate_reward["score_percent"],
        "badges": badges,
        "priority_lessons": candidate_reward["priority_lessons"],
        "last_checkpoint_sha256": candidate_reward["checkpoint_sha256"],
        "note": "Rewards measure benchmark performance; they are not emotions or consciousness.",
    }
    progress_path.write_text(json.dumps(progress, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    candidate_payload = __import__("torch").load(candidate, map_location="cpu", weights_only=True)
    training_meta = candidate_payload.setdefault("training", {})
    training_meta["learning_reward_points"] = earned
    training_meta["learning_reward_possible"] = int(candidate_reward["possible_points"])
    training_meta["learning_reward_score_percent"] = candidate_reward["score_percent"]
    training_meta["learning_priority_lessons"] = candidate_reward["priority_lessons"]
    __import__("torch").save(candidate_payload, candidate)
    # Re-run both reports after metadata is embedded so their hashes refer to
    # the exact checkpoint that will be promoted.
    subprocess.run(test_command, check=True)
    test_loss = read_metrics(test_report)
    candidate_reward = run_reward(args, candidate, candidate_reward_path)
    progress["last_checkpoint_sha256"] = candidate_reward["checkpoint_sha256"]
    progress["last_score_percent"] = candidate_reward["score_percent"]
    progress_path.write_text(json.dumps(progress, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    active.parent.mkdir(parents=True, exist_ok=True)
    temporary = active.with_suffix(active.suffix + ".next")
    os.replace(candidate, temporary)
    os.replace(temporary, active)
    test_report.replace(active.with_suffix(".test-evaluation.json"))
    print(
        f"[trainer] promoted checkpoint atomically; validation_loss={candidate_loss:.4f}; "
        f"held_out_test_loss={test_loss:.4f}; reward={earned}/{candidate_reward['possible_points']}; "
        f"badges={badges}; next_lessons={len(candidate_reward['priority_lessons'])}",
        flush=True,
    )
    return current_digest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--train", default="NEXORA-AI/data/exported-training/train.jsonl")
    parser.add_argument("--validation", default="NEXORA-AI/data/exported-training/validation.jsonl")
    parser.add_argument("--test", default="NEXORA-AI/data/exported-training/test.jsonl")
    parser.add_argument("--active", default="checkpoints/nexora-core.pt")
    parser.add_argument("--candidate", default="checkpoints/nexora-core-candidate.pt")
    parser.add_argument("--interval", type=int, default=900)
    parser.add_argument("--steps", type=int, default=100)
    parser.add_argument("--batch-size", type=int, default=4)
    parser.add_argument("--context", type=int, default=256)
    parser.add_argument("--tokenizer-vocab-size", type=int, default=2048)
    parser.add_argument("--width", type=int, default=128)
    parser.add_argument("--layers", type=int, default=4)
    parser.add_argument("--heads", type=int, default=4)
    parser.add_argument("--lr", type=float, default=1e-4)
    parser.add_argument("--eval-batches", type=int, default=16)
    parser.add_argument("--threads", type=int, default=1)
    parser.add_argument("--max-windows", type=int, default=200)
    parser.add_argument("--max-loss-regression", type=float, default=0.0)
    parser.add_argument("--min-reward-points", type=int, default=25,
                        help="Do not promote a candidate below this deterministic bilingual quality floor")
    parser.add_argument("--max-initial-test-loss", type=float, default=3.5,
                        help="Initial checkpoint is promoted automatically only below this validation-loss ceiling")
    parser.add_argument("--device", choices=["auto", "cpu", "cuda", "mps"], default="auto")
    parser.add_argument("--once", action="store_true")
    parser.add_argument("--allow-initial", action="store_true",
                        help="Explicitly allow the first checkpoint when no baseline exists")
    parser.add_argument("--lock", default="checkpoints/.online-trainer.lock")
    args = parser.parse_args()
    if args.interval < 30 or args.steps < 1 or args.threads < 1:
        parser.error("interval must be >=30; steps and threads must be positive")
    if fcntl is None:
        parser.error("This worker requires Linux fcntl advisory locks")
    Path(args.lock).parent.mkdir(parents=True, exist_ok=True)
    lock_file = open(args.lock, "w", encoding="utf-8")
    try:
        fcntl.flock(lock_file, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print("[trainer] another trainer instance is already running; exiting")
        return

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    try:
        os.nice(10)
    except (AttributeError, OSError):
        print("[trainer] could not lower process priority; keep this worker on a resource-limited host", flush=True)
    last_digest = None
    while not STOP:
        try:
            last_digest = run_cycle(args, last_digest)
        except subprocess.CalledProcessError as exc:
            print(f"[trainer] cycle failed with exit code {exc.returncode}; active model unchanged", flush=True)
        except Exception as exc:
            print(f"[trainer] cycle error: {type(exc).__name__}: {exc}; active model unchanged", flush=True)
        if args.once:
            break
        for _ in range(args.interval):
            if STOP:
                break
            time.sleep(1)


if __name__ == "__main__":
    main()
