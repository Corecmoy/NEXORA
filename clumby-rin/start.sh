#!/usr/bin/env bash
set -euo pipefail
: "${BOT_TOKEN:?Set BOT_TOKEN in host environment}"
: "${OWNER_TELEGRAM_ID:?Set OWNER_TELEGRAM_ID to your Telegram numeric ID}"
MODEL="${LLAMA_MODEL_PATH:-./models/MNN-Pocket-0.3B-RU-Chat-Q4_K_M.gguf}"
BIN="${LLAMA_SERVER_BIN:-llama-server}"
if [ ! -s "$MODEL" ]; then
  echo "Model missing: $MODEL"
  echo "Run: bash download-model.sh"
  exit 2
fi
command -v "$BIN" >/dev/null 2>&1 || {
  echo "llama-server binary not found. Install llama.cpp server for this host architecture; see INSTALL_LLAMA_RU.md."
  exit 3
}
"$BIN" -m "$MODEL" \
  --host "${LLAMA_HOST:-127.0.0.1}" \
  --port "${LLAMA_PORT:-8080}" \
  --ctx-size "${LLAMA_CONTEXT:-256}" \
  --threads "${LLAMA_THREADS:-1}" \
  --batch-size 16 --ubatch-size 16 --parallel 1 --jinja \
  > llama-server.log 2>&1 &
MODEL_PID=$!
cleanup() { kill "$MODEL_PID" 2>/dev/null || true; }
trap cleanup EXIT INT TERM
sleep 3
node index.js
