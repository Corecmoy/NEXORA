# Bundled local Qwen runtime

RIN's local text backend uses **Qwen2.5-0.5B-Instruct**, GGUF quantization **Q4_K_M**.

- Model source: https://huggingface.co/second-state/Qwen2.5-0.5B-Instruct-GGUF
- Quantized file: `Qwen2.5-0.5B-Instruct-Q4_K_M.gguf`
- File size: 396,883,264 bytes (about 398 MB / 379 MiB)
- SHA-256 verified by the Docker build: `750f8f144f0504208add7897f01c7d2350a7363d8855eab59e137a1041e90394`
- License: Apache-2.0 inherited from Qwen2.5
- Inference runtime: CPU-only llama.cpp, pinned to release tag `b5600`
- Standard Qwen2.5 Instruct chat template; no remote inference API.

The GGUF file is downloaded during Docker image build, not committed to Git. The model runs inside the existing Render web-service container on loopback port 8081. The Telegram bot calls that local endpoint; the launcher clears remote provider URL, model, and API-key variables for the bot process.

Q4_K_M is the publisher's balanced-quality quantization, replacing the previous Q2_K file that was heavily compressed. Context remains capped at 5,120 tokens, with one CPU thread and one parallel request slot. The 398 MB file size is not the same as total runtime RAM use; llama.cpp and the context cache need additional memory.

The previous Qwen2.5 Q2_K and Qwen3 experiments remain available in Git history for rollback and comparison.
