#!/bin/sh
set -eu

MODEL_DIR="/app/NEXORA-AI/own-model"
CHECKPOINT_DIR="/app/checkpoints"
MODEL_PID=""
NODE_PID=""

export PYTHONPATH="$MODEL_DIR"
export NEXORA_LOCAL_AI_URL="http://127.0.0.1:8088"
export NEXORA_LOCAL_AI_MODEL="nexora-core"
export NEXORA_LOCAL_VISION_URL="http://127.0.0.1:8088"
export NEXORA_LOCAL_VISION_MODEL="nexora-vision-lite"
export NEXORA_LOCAL_IMAGE_URL="http://127.0.0.1:8088"
export NEXORA_MODEL_API_KEY="${NEXORA_MODEL_API_KEY:-${NEXORA_LOCAL_AI_KEY:-}}"
export NEXORA_LOCAL_VISION_KEY="${NEXORA_LOCAL_VISION_KEY:-${NEXORA_LOCAL_AI_KEY:-}}"

start_model() {
  python "$MODEL_DIR/serve.py" \
    --checkpoint "$CHECKPOINT_DIR/nexora-core.pt" \
    --vision-checkpoint "$CHECKPOINT_DIR/nexora-vision.pt" \
    --host 127.0.0.1 --port 8088 --device cpu \
    --sync-interval "${NEXORA_MODEL_SYNC_INTERVAL:-300}" &
  MODEL_PID=$!
  echo "[NEXORA] Started local inference process (pid=$MODEL_PID)." >&2
}

model_ready() {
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
raise SystemExit(1)
PY
}

cleanup() {
  [ -z "$NODE_PID" ] || kill "$NODE_PID" 2>/dev/null || true
  [ -z "$MODEL_PID" ] || kill "$MODEL_PID" 2>/dev/null || true
  [ -z "$NODE_PID" ] || wait "$NODE_PID" 2>/dev/null || true
  [ -z "$MODEL_PID" ] || wait "$MODEL_PID" 2>/dev/null || true
}
trap cleanup INT TERM EXIT

# The web bot must remain online if the CPU inference worker crashes or is OOM-killed.
# Keep the webhook process alive and restart only the local model with bounded backoff.
start_model
if ! model_ready; then
  echo "[NEXORA] Local inference did not become healthy during startup; bot will stay online and retry." >&2
  kill "$MODEL_PID" 2>/dev/null || true
  wait "$MODEL_PID" 2>/dev/null || true
  MODEL_PID=""
fi

node /app/server.js &
NODE_PID=$!
RESTART_DELAY=3

while kill -0 "$NODE_PID" 2>/dev/null; do
  if [ -n "$MODEL_PID" ] && ! kill -0 "$MODEL_PID" 2>/dev/null; then
    wait "$MODEL_PID" 2>/dev/null || true
    echo "[NEXORA] Local inference process exited; keeping Telegram/web service online." >&2
    MODEL_PID=""
  fi

  if [ -z "$MODEL_PID" ]; then
    sleep "$RESTART_DELAY"
    start_model
    if model_ready; then
      RESTART_DELAY=3
    else
      echo "[NEXORA] Inference restart did not become healthy; retrying in ${RESTART_DELAY}s." >&2
      kill "$MODEL_PID" 2>/dev/null || true
      wait "$MODEL_PID" 2>/dev/null || true
      MODEL_PID=""
      if [ "$RESTART_DELAY" -lt 60 ]; then
        RESTART_DELAY=$((RESTART_DELAY * 2))
        [ "$RESTART_DELAY" -le 60 ] || RESTART_DELAY=60
      fi
    fi
  fi
  sleep 2
done

wait "$NODE_PID"
