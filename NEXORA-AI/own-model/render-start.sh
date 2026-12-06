#!/bin/sh
set -eu

DATA_DIR="${NEXORA_DATA_DIR:-/var/data}"
CHECKPOINT="${NEXORA_CHECKPOINT:-$DATA_DIR/nexora-core.pt}"
TRAIN_DIR="${NEXORA_TRAINING_DIR:-$DATA_DIR/training}"
mkdir -p "$DATA_DIR" "$TRAIN_DIR"

if [ ! -s "$CHECKPOINT" ]; then
  cp /opt/nexora/bootstrap.pt "$CHECKPOINT"
  echo "[nexora] installed bootstrap checkpoint; replace only through evaluated training"
fi

# The trainer is a separate low-priority process. It watches only the reviewed
# exported train/validation/test files and never ingests Telegram chat memory.
python /opt/nexora/online_train.py \
  --train "$TRAIN_DIR/train.jsonl" \
  --validation "$TRAIN_DIR/validation.jsonl" \
  --test "$TRAIN_DIR/test.jsonl" \
  --active "$CHECKPOINT" \
  --candidate "$DATA_DIR/nexora-core-candidate.pt" \
  --lock "$DATA_DIR/.online-trainer.lock" \
  --device cpu --threads 1 --interval "${NEXORA_TRAIN_INTERVAL:-900}" \
  --steps "${NEXORA_TRAIN_STEPS:-100}" \
  --batch-size 4 --context 128 --width 32 --layers 2 --heads 4 \
  >> "$DATA_DIR/trainer.log" 2>&1 &
TRAINER_PID=$!

cleanup() {
  kill "$TRAINER_PID" 2>/dev/null || true
  wait "$TRAINER_PID" 2>/dev/null || true
}
trap cleanup INT TERM EXIT

python /opt/nexora/serve.py \
  --checkpoint "$CHECKPOINT" \
  --host 0.0.0.0 \
  --port "${PORT:-8088}" \
  --device cpu
