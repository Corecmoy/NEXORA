"""Run NEXORA training for a user-selected wall-clock duration.

Text training is repeated in isolated, validation/reward-gated cycles.
Vision Lite is trained once per session (its current trainer starts from
scratch and has no optimizer-resume interface). Active checkpoints are only
replaced by the existing quality-gated trainers.
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

STOP = False


def request_stop(_signum, _frame):
    global STOP
    STOP = True


def parse_duration(value: str) -> int:
    raw = value.strip().lower()
    units = {"s": 1, "m": 60, "h": 3600}
    suffix = raw[-1:] if raw else ""
    if suffix in units:
        number = raw[:-1]
        try:
            seconds = int(float(number) * units[suffix])
        except ValueError as exc:
            raise argparse.ArgumentTypeError("Use duration like 90m, 2h, or 3600s") from exc
    else:
        try:
            seconds = int(float(raw))
        except ValueError as exc:
            raise argparse.ArgumentTypeError("Use duration like 90m, 2h, or 3600s") from exc
    if seconds < 60:
        raise argparse.ArgumentTypeError("Training duration must be at least 60 seconds")
    return seconds


def run_until_deadline(command: list[str], deadline: float, env: dict[str, str], label: str) -> bool:
    remaining = deadline - time.monotonic()
    if remaining <= 0 or STOP:
        return False
    print(f"[session] starting {label}; remaining={int(remaining)}s", flush=True)
    process = subprocess.Popen(command, env=env, start_new_session=True)
    try:
        code = process.wait(timeout=remaining)
    except subprocess.TimeoutExpired:
        print(f"[session] time limit reached during {label}; stopping child process", flush=True)
        try:
            os.killpg(process.pid, signal.SIGTERM)
            process.wait(timeout=10)
        except (ProcessLookupError, subprocess.TimeoutExpired):
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        return False
    print(f"[session] {label} finished with exit_code={code}", flush=True)
    return code == 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--duration", required=True, type=parse_duration,
                        help="Total session time, e.g. 90m, 2h, or 3600s")
    parser.add_argument("--cycle-interval", type=int, default=60,
                        help="Pause between text-training cycles in seconds")
    parser.add_argument("--steps-per-cycle", type=int, default=100)
    parser.add_argument("--train", default="NEXORA-AI/data/exported-training/train.jsonl")
    parser.add_argument("--validation", default="NEXORA-AI/data/exported-training/validation.jsonl")
    parser.add_argument("--test", default="NEXORA-AI/data/exported-training/test.jsonl")
    parser.add_argument("--active", default="checkpoints/nexora-core.pt")
    parser.add_argument("--candidate", default="checkpoints/nexora-core-candidate.pt")
    parser.add_argument("--vision-active", default="checkpoints/nexora-vision.pt")
    parser.add_argument("--skip-vision", action="store_true",
                        help="Skip Vision Lite; by default it is trained once per session")
    parser.add_argument("--vision-samples", type=int, default=12000)
    parser.add_argument("--vision-classifier-epochs", type=int, default=16)
    parser.add_argument("--vision-generator-epochs", type=int, default=8)
    parser.add_argument("--batch-size", type=int, default=4)
    parser.add_argument("--threads", type=int, default=1)
    parser.add_argument("--device", choices=("auto", "cpu", "cuda", "mps"), default="auto")
    parser.add_argument("--lock", default="checkpoints/.timed-training.lock")
    args = parser.parse_args()

    if args.cycle_interval < 0 or args.steps_per_cycle < 1 or args.threads < 1:
        parser.error("cycle interval must be non-negative; steps and threads must be positive")

    for path in (args.train, args.validation, args.test):
        if not Path(path).is_file() or Path(path).stat().st_size == 0:
            parser.error(f"Missing reviewed training split: {path}")

    try:
        import fcntl
    except ImportError:
        parser.error("This timed runner requires Linux (fcntl advisory locks)")

    lock_path = Path(args.lock)
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    with lock_path.open("w", encoding="utf-8") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print("[session] another timed-training session is already running", flush=True)
            return 2

        signal.signal(signal.SIGTERM, request_stop)
        signal.signal(signal.SIGINT, request_stop)
        deadline = time.monotonic() + args.duration
        started = time.monotonic()
        root = Path(__file__).resolve().parent
        env = {
            **os.environ,
            "OMP_NUM_THREADS": str(args.threads),
            "MKL_NUM_THREADS": str(args.threads),
            "OPENBLAS_NUM_THREADS": str(args.threads),
            "TOKENIZERS_PARALLELISM": "false",
        }
        try:
            os.nice(10)
        except (AttributeError, OSError):
            pass

        # Vision Lite currently has no resume-from-optimizer support, so avoid
        # repeatedly restarting it from random weights in every text cycle.
        if not args.skip_vision and time.monotonic() < deadline and not STOP:
            vision_script = root / "train_vision.py"
            vision_target = Path(args.vision_active)
            vision_target.parent.mkdir(parents=True, exist_ok=True)
            temporary = vision_target.with_suffix(vision_target.suffix + ".timed-candidate")
            vision_command = [
                sys.executable, str(vision_script),
                "--out", str(temporary),
                "--samples", str(args.vision_samples),
                "--classifier-epochs", str(args.vision_classifier_epochs),
                "--generator-epochs", str(args.vision_generator_epochs),
                "--batch-size", "64", "--threads", str(args.threads),
                "--device", "auto" if args.device == "mps" else args.device,
            ]
            if run_until_deadline(vision_command, deadline, env, "Vision Lite"):
                if temporary.is_file() and temporary.stat().st_size:
                    os.replace(temporary, vision_target)
                    print(f"[session] Vision Lite checkpoint atomically updated: {vision_target}", flush=True)
            else:
                temporary.unlink(missing_ok=True)

        cycle = 0
        successes = 0
        while not STOP and time.monotonic() < deadline:
            cycle += 1
            text_command = [
                sys.executable, str(root / "online_train.py"),
                "--train", args.train,
                "--validation", args.validation,
                "--test", args.test,
                "--active", args.active,
                "--candidate", args.candidate,
                "--steps", str(args.steps_per_cycle),
                "--batch-size", str(args.batch_size),
                "--threads", str(args.threads),
                "--device", args.device,
                "--once",
            ]
            if run_until_deadline(text_command, deadline, env, f"text cycle #{cycle}"):
                successes += 1
            if STOP or time.monotonic() >= deadline:
                break
            pause_until = min(deadline, time.monotonic() + args.cycle_interval)
            while not STOP and time.monotonic() < pause_until:
                time.sleep(min(1, max(0, pause_until - time.monotonic())))

        elapsed = int(time.monotonic() - started)
        print(
            f"[session] ended; elapsed={elapsed}s; text_cycles={cycle}; "
            f"successful_cycles={successes}; stop_requested={STOP}",
            flush=True,
        )
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
