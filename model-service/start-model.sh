#!/bin/sh
set -eu

MODEL=/models/rin-qwen3.5-0.8b.gguf
if [ ! -s "$MODEL" ]; then
  echo "[RIN MODEL] GGUF file missing: $MODEL"
  exit 1
fi
if [ -z "${RIN_MODEL_API_KEY:-}" ] || [ "${#RIN_MODEL_API_KEY}" -lt 24 ]; then
  echo "[RIN MODEL] Set RIN_MODEL_API_KEY (at least 24 characters) in Render Environment."
  exit 1
fi

exec llama-server \
  -m "$MODEL" \
  --host 0.0.0.0 \
  --port "${PORT:-10000}" \
  --alias rin-model \
  --ctx-size "${RIN_CONTEXT_SIZE:-1024}" \
  --batch-size 64 \
  --ubatch-size 64 \
  --threads "${RIN_THREADS:-1}" \
  --threads-batch "${RIN_THREADS:-1}" \
  --parallel 1 \
  --cache-type-k q4_0 \
  --cache-type-v q4_0 \
  --api-key "$RIN_MODEL_API_KEY"
