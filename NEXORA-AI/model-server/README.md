# NEXORA self-hosted language model server

This service runs the open-weight **Qwen3-4B** model with llama.cpp. Inference happens on the machine running this container; prompts are not sent to Groq, OpenAI, Moondream, or another hosted model API.

- Model: `ggml-org/Qwen3-4B-GGUF:Q4_K_M`
- Quantized weights: approximately 2.5 GB, downloaded on first start
- Runtime: llama.cpp OpenAI-compatible server
- Context: 8,192 tokens by default
- API authentication: required through `NEXORA_MODEL_API_KEY`
- Languages: multilingual; the base model card describes support for 100+ languages. Actual quality varies by language and task.
- This is a text model. It does not provide image understanding or image generation.

## Start

1. Install Docker Engine and the Docker Compose plugin on a host with enough RAM and disk.
2. Copy `.env.example` to `.env`.
3. Put a long random secret in `NEXORA_MODEL_API_KEY`. Keep it private.
4. Start the server:

```bash
docker compose up -d
docker compose logs -f nexora-model
```

The first start downloads the model weights. The endpoint is `http://YOUR_HOST:8080/v1`.

## Connect the Telegram bot

Set these environment variables on the NEXORA bot service:

- `NEXORA_LOCAL_AI_URL=https://YOUR_PRIVATE_MODEL_HOST/v1`
- `NEXORA_LOCAL_AI_MODEL=nexora-qwen3-4b`
- `NEXORA_LOCAL_AI_KEY=the-same-secret-as-NEXORA_MODEL_API_KEY`

Use a private network or TLS reverse proxy. Do not expose port 8080 to the public internet without access controls. Never put the secret in GitHub or in chat.

## Resource reality

Qwen3-4B Q4_K_M is a real generative language model, not a prompt template. It needs several GB for weights plus additional RAM for the runtime and context. CPU-only hosting can be slow, especially with concurrent users. A 2-vCPU/16-GB free CPU container may run it with reduced throughput, but it is not guaranteed to be continuously available or fast. Render's existing free bot service is not a suitable place to run this model alongside the Telegram bot.

This repository contains the server configuration; it does not provision a host, create an account, or guarantee free compute. The model weights are downloaded from the public Hugging Face model repository at first launch. That is a model-file download, not a third-party inference API.

## License and model limits

Qwen3-4B is published under Apache-2.0. Review the upstream model card and license before production use. It is not a model trained specifically for NEXORA; RIN's persona, memory, retrieval and safety rules are applied by the bot around the base model. Fine-tuning is a separate later step.
