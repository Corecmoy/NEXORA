#!/bin/sh
set -eu

# Text-only deployment: use the configured AI_BASE_URL / AI_MODEL provider.
# No local experimental checkpoint, image generation, or vision worker is started.
exec node /app/server.js
