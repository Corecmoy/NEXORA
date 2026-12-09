# Bundled local Qwen3 runtime

RIN's local text backend uses **Qwen3-0.6B**, GGUF quantization **Q2_K**.

- Model source: https://huggingface.co/unsloth/Qwen3-0.6B-GGUF
- Quantized file: `Qwen3-0.6B-Q2_K.gguf`
- File size: 296,238,784 bytes (about 296 MB / 282 MiB)
- SHA-256 verified by the Docker build: `26d035ea15c4a2853e8d20ffc56a76f6164e17dbb6c9e532c5766700c404519d`
- License: Apache-2.0 inherited from Qwen3
- Inference runtime: CPU-only llama.cpp, pinned to release tag `b5600`
- Chat template: model-provided Qwen3 template; reasoning disabled with `--reasoning-budget 0`.

The GGUF file is downloaded during Docker image build, not committed to Git. The model runs inside the existing Render web-service container on loopback port 8081. The Telegram bot calls that local endpoint; the launcher clears remote provider URL, model, and API-key variables for the bot process.

Q2_K is a highly compressed quantization and sacrifices some response quality to keep the model small. Context remains capped at 5,120 tokens, with one CPU thread and one parallel request slot. Both K and V KV-cache tensors use Q4_0 with Flash Attention enabled to reduce memory use. The 296 MB file size is not the same as total runtime RAM use; llama.cpp and the context cache need additional memory.

The previous Qwen2.5 configuration remains available in Git history for rollback if the new model fails startup or quality checks.
