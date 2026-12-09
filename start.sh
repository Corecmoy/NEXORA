#!/bin/sh
set -eu

# In split mode this service runs only the Telegram/web bot.
# The separate Render service hosts the protected local Qwen inference endpoint.
if [ -n "${NEXORA_EXTERNAL_MODEL_URL:-}" ]; then
  echo "[NEXORA] Starting bot-only service; inference is routed to the separate Qwen service."
  exec node /app/server.js
fi

# Standalone mode remains available for the original single-service deployment.
exec node /app/NEXORA-AI/model-server/launcher.js
