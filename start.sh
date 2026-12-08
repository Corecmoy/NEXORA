#!/bin/sh
set -eu

# The launcher starts the bundled Qwen GGUF model locally, waits for inference
# readiness, then starts the Telegram/web process with remote providers disabled.
exec node /app/NEXORA-AI/model-server/launcher.js
