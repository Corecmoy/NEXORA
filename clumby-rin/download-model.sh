#!/usr/bin/env bash
set -euo pipefail
mkdir -p models
MODEL="models/MNN-Pocket-0.3B-RU-Chat-Q4_K_M.gguf"
URL="https://huggingface.co/Rahspide/MNN-Pocket-0.3B-RU-Chat-GGUF/resolve/main/gguf/MNN-Pocket-0.3B-RU-Chat-Q4_K_M.gguf"
if [ -s "$MODEL" ]; then
  echo "Model already exists: $MODEL"
  exit 0
fi
command -v curl >/dev/null 2>&1 || { echo "curl is required"; exit 1; }
echo "Downloading the 223 MB Russian chat model..."
curl -fL --retry 3 --retry-delay 2 "$URL" -o "$MODEL"
echo "Downloaded: $MODEL"
