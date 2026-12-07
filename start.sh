#!/bin/sh
set -eu

MODEL_DIR="/app/NEXORA-AI/own-model"
CHECKPOINT_DIR="/app/checkpoints"

export PYTHONPATH="$MODEL_DIR"
export NEXORA_LOCAL_AI_URL="http://127.0.0.1:8088"
export NEXORA_LOCAL_AI_MODEL="nexora-core"
export NEXORA_LOCAL_VISION_URL="http://127.0.0.1:8088"
export NEXORA_LOCAL_VISION_MODEL="nexora-vision-lite"
export NEXORA_LOCAL_IMAGE_URL="http://127.0.0.1:8088"
export NEXORA_MODEL_API_KEY="${NEXORA_MODEL_API_KEY:-${NEXORA_LOCAL_AI_KEY:-}}"
export NEXORA_LOCAL_VISION_KEY="${NEXORA_LOCAL_VISION_KEY:-${NEXORA_LOCAL_AI_KEY:-}}"

MODEL_PID=""
NODE_PID=""

start_model() {
  python "$MODEL_DIR/serve.py" \
    --checkpoint "$CHECKPOINT_DIR/nexora-core.pt" \
    --vision-checkpoint "$CHECKPOINT_DIR/nexora-vision.pt" \
    --host 127.0.0.1 --port 8088 --device cpu \
    --sync-interval "${NEXORA_MODEL_SYNC_INTERVAL:-900}" &
  MODEL_PID=$!
}

wait_model_ready() {
  python - <<'PY'
import json
import time
import urllib.request

for attempt in range(60):
    try:
        with urllib.request.urlopen("http://127.0.0.1:8088/health", timeout=2) as response:
            payload = json.loads(response.read())
            if response.status == 200 and payload.get("status") == "ok":
                print("[NEXORA] First-party Core and Vision Lite are ready.", flush=True)
                raise SystemExit(0)
    except Exception:
        pass
    time.sleep(1)
raise SystemExit("NEXORA local inference server did not become healthy.")
PY
}

cleanup() {
  [ -z "$NODE_PID" ] || kill "$NODE_PID" 2>/dev/null || true
  [ -z "$MODEL_PID" ] || kill "$MODEL_PID" 2>/dev/null || true
  [ -z "$NODE_PID" ] || wait "$NODE_PID" 2>/dev/null || true
  [ -z "$MODEL_PID" ] || wait "$MODEL_PID" 2>/dev/null || true
}
trap cleanup INT TERM EXIT

start_model
if ! wait_model_ready; then
  echo "[NEXORA] Initial inference startup failed; refusing to start the bot without its configured model." >&2
  exit 1
fi

node /app/server.js &
NODE_PID=$!

# Keep the Telegram webhook/API alive if the local model worker exits.
# Restart inference with a delay instead of terminating the whole service.
while kill -0 "$NODE_PID" 2>/dev/null; do
  if ! kill -0 "$MODEL_PID" 2>/dev/null; then
    wait "$MODEL_PID" 2>/dev/null || true
    echo "[NEXORA] Local inference process stopped; restarting it while keeping the bot online." >&2
    sleep 5
    start_model
    if ! wait_model_ready; then
      echo "[NEXORA] Inference restart did not become healthy; retrying in 15 seconds." >&2
      kill "$MODEL_PID" 2>/dev/null || true
      wait "$MODEL_PID" 2>/dev/null || true
      sleep 15
    fi
  fi
  sleep 2
done

wait "$NODE_PID"
