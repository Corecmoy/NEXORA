#!/bin/sh
set -eu

MODEL=/models/rin-qwen3.5-0.8b.gguf
API_KEY="${RIN_MODEL_API_KEY:-${MODEL_API_KEY:-${LLAMA_API_KEY:-}}}"

if [ ! -s "$MODEL" ]; then
  echo "[RIN MODEL] GGUF file missing: $MODEL"
  exit 1
fi
if [ -z "$API_KEY" ]; then
  echo "[RIN MODEL] Set MODEL_API_KEY or RIN_MODEL_API_KEY in Render Environment."
  exit 1
fi

exec /app/llama-server \
  -m "$MODEL" \
  --host 0.0.0.0 \
  --port "${PORT:-10000}" \
  --alias rin-model \
  --ctx-size "${RIN_CONTEXT_SIZE:-1024}" \
  --batch-size 32 \
  --ubatch-size 32 \
  --threads "${RIN_THREADS:-1}" \
  --threads-batch "${RIN_THREADS:-1}" \
  --parallel 1 \
  --api-key "$API_KEY"
