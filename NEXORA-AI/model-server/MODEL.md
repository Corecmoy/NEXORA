# Bundled local Qwen3 runtime

RIN's local text backend uses **Qwen3-0.6B**, GGUF quantization **Q2_K**.

- Model source: https://huggingface.co/unsloth/Qwen3-0.6B-GGUF
- Base/instruct model: Qwen/Qwen3-0.6B
- Quantized file: `Qwen3-0.6B-Q2_K.gguf`
- Published file size: approximately 296 MB (0.296 GB)
- SHA-256 verified by the Docker build: `26d035ea15c4a2853e8d20ffc56a76f6164e17dbb6c9e532c5766700c404519d`
- License: Apache-2.0 inherited from the Qwen3 model
- Inference runtime: CPU-only llama.cpp, pinned to release tag `b5600` (newer than the GGUF publisher's documented minimum `b5214`)
- Chat template: model-provided Qwen3 template; reasoning is disabled with llama.cpp's `--reasoning-budget 0` option, supported by the pinned `b5600` server build.

The GGUF file is downloaded during Docker image build, not committed to Git. The model runs inside the existing Render web-service container on loopback port 8081. The Telegram bot calls that local endpoint; the launcher clears remote provider URL, model, and API-key variables for the bot process.

The Q2_K quantization is heavily compressed and trades response quality for a small download. This is a 0.6B-parameter model, not a large frontier assistant. Context remains capped at 5,120 tokens, with one CPU thread and one parallel request slot. Both K and V KV-cache tensors use Q4_0 with Flash Attention enabled to reduce the 560 MiB FP16 cache requirement observed at this context length; this trades a little cache precision for fitting the 512 MiB service limit. The 296 MB file size is not the same as total runtime RAM use; llama.cpp and the context cache need additional memory.

The previous Qwen2.5 configuration remains available in the Git history so the deployment can be rolled back if the new model fails startup or quality checks.
