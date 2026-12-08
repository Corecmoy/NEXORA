# Bundled local Qwen runtime

RIN's local text backend uses **Qwen2.5-0.5B-Instruct**, GGUF quantization **Q2_K**.

- Model source: https://huggingface.co/tensorblock/Qwen2.5-0.5B-Instruct-GGUF
- Base/instruct model: Qwen/Qwen2.5-0.5B-Instruct
- Quantized file: `Qwen2.5-0.5B-Instruct-Q2_K.gguf`
- Published file size: 339 MB (0.339 GB)
- SHA-256 verified by the Docker build: `8a817b744a4e38b35b45d79963a418090df3c6509aee8527bc3522aebc8b3bba`
- License declared by the model repository: Apache-2.0
- Inference runtime: CPU-only llama.cpp, pinned to release tag `b4510`

The GGUF file is downloaded during Docker image build, not committed to Git. The model runs inside the existing Render web-service container on loopback port 8081. The Telegram bot calls that local endpoint; the launcher clears remote provider URL, model, and API-key variables for the bot process.

The Q2_K quantization is chosen for the existing 512 MiB service constraint and has a significant quality trade-off. This small model is not equivalent to a large frontier assistant. Context is capped at 512 tokens, with one CPU thread and one parallel request slot.
