#!/bin/sh
set -eu

if [ -z "${NEXORA_EXTERNAL_MODEL_URL:-}" ]; then
  echo "[NEXORA] NEXORA_EXTERNAL_MODEL_URL is required for the split bot service." >&2
  exit 1
fi

echo "[NEXORA] Starting Telegram/web bot; inference is handled by the separate protected model service."
exec node /app/server.js
