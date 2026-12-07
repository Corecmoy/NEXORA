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

python "$MODEL_DIR/serve.py" \
  --checkpoint "$CHECKPOINT_DIR/nexora-core.pt" \
  --vision-checkpoint "$CHECKPOINT_DIR/nexora-vision.pt" \
  --host 127.0.0.1 --port 8088 --device cpu \
  --sync-interval "${NEXORA_MODEL_SYNC_INTERVAL:-300}" &
MODEL_PID=$!
NODE_PID=""

cleanup() {
  [ -z "$NODE_PID" ] || kill "$NODE_PID" 2>/dev/null || true
  kill "$MODEL_PID" 2>/dev/null || true
  [ -z "$NODE_PID" ] || wait "$NODE_PID" 2>/dev/null || true
  wait "$MODEL_PID" 2>/dev/null || true
}
trap cleanup INT TERM EXIT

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
                break
    except Exception:
        time.sleep(1)
else:
    raise SystemExit("NEXORA local inference server did not become healthy.")
PY

node /app/server.js &
NODE_PID=$!
while kill -0 "$MODEL_PID" 2>/dev/null && kill -0 "$NODE_PID" 2>/dev/null; do
  sleep 2
done
if ! kill -0 "$MODEL_PID" 2>/dev/null; then
  echo "[NEXORA] Local inference process stopped; terminating web service." >&2
  kill "$NODE_PID" 2>/dev/null || true
  wait "$NODE_PID" 2>/dev/null || true
  exit 1
fi
wait "$NODE_PID"
