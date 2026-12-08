#!/bin/sh
set -eu

DATA_DIR="${NEXORA_DATA_DIR:-/var/data}"
CHECKPOINT="${NEXORA_CHECKPOINT:-$DATA_DIR/nexora-core.pt}"
VISION_CHECKPOINT="${NEXORA_VISION_CHECKPOINT:-/opt/nexora/nexora-vision.pt}"
mkdir -p "$DATA_DIR"

if [ ! -s "$CHECKPOINT" ]; then
  cp /opt/nexora/bootstrap.pt "$CHECKPOINT"
  echo "[nexora] installed initial first-party checkpoint"
fi

# Weight training is intentionally disabled. Runtime improvements use retrieval:
# approved knowledge is injected into the prompt for each relevant user request.
exec python /opt/nexora/serve.py \
  --checkpoint "$CHECKPOINT" \
  --vision-checkpoint "$VISION_CHECKPOINT" \
  --host 0.0.0.0 \
  --port "${PORT:-8088}" \
  --device cpu \
  --knowledge-index /opt/nexora/public-data/knowledge_index.generated.jsonl
