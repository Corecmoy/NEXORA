# NEXORA AI

NEXORA AI is a separate research and development project for building an independently runnable assistant model and knowledge system. It does not replace the production Telegram bot until the model has passed evaluation.

## Project goals

1. Build a curated, traceable knowledge base that can be extended over time.
2. Use retrieval-augmented generation (RAG) to let a model consult that knowledge.
3. Prepare licensed, reviewed examples for optional LoRA/QLoRA fine-tuning.
4. Evaluate quality before changing the production bot.
5. Run an independently hosted open-weight model without third-party inference APIs.

## Important distinction

- **Knowledge base:** facts and documents stored with source, date, license, and confidence metadata. The model retrieves these at answer time.
- **Training dataset:** reviewed input/output examples used to adjust model weights. A knowledge document is not automatically a training example.
- **Base model:** an independently licensed open-weight model. NEXORA does not copy ChatGPT's private weights or internal parameters.

## Repository layout

- `database/schema.sql` — SQLite starter schema.
- `data/knowledge_seed.jsonl` — initial curated knowledge records.
- `docs/KNOWLEDGE_BASE_GUIDE.md` — how to add, verify, retrieve, and maintain knowledge.
- `training/README.md` — staged phone-first cloud training plan.
- `evaluation/README.md` — quality and safety test plan.

## Current status

Foundation only. No model has been trained or deployed yet. The initial data is a small seed, not a large or exhaustive knowledge corpus.

## Principles

- Store source URLs and license/usage notes for external material.
- Never store passwords, API keys, personal secrets, or private user data in the knowledge base.
- Mark uncertainty; do not turn guesses into facts.
- Keep raw source material separate from normalized summaries and training examples.
- Back up data before migrations and keep the existing NEXORA bot untouched until a tested integration is approved.


## Self-hosted language model

A deployable llama.cpp server configuration is provided in `model-server/`. It runs the open-weight Qwen3-4B GGUF model behind an API key and exposes an OpenAI-compatible endpoint. Follow `model-server/README.md` to deploy it, then set `NEXORA_LOCAL_AI_URL`, `NEXORA_LOCAL_AI_MODEL`, and `NEXORA_LOCAL_AI_KEY` on the Telegram bot service. The model weights are downloaded to the model host; the bot does not call a third-party inference API. This is a ready-to-deploy configuration, not a model already running: a separate host with several GB of RAM is still required.

## Runtime identity, languages, vision, and image generation

Runtime capability reporting describes only self-hosted NEXORA models and local tools. No third-party AI inference providers are supported.

- `NEXORA_LOCAL_AI_URL` + `NEXORA_LOCAL_AI_MODEL` + optional `NEXORA_LOCAL_AI_KEY`: self-hosted OpenAI-compatible chat-completions endpoint, text model, and bearer authentication.
- `NEXORA_LOCAL_VISION_MODEL`: explicitly names the local multimodal model used for photo analysis at the same local endpoint. Set it only if that model accepts image inputs.
- `NEXORA_LOCAL_IMAGE_URL`: local AUTOMATIC1111-compatible Stable Diffusion WebUI endpoint for `/image`.
- External text, vision, translation, and image-generation providers have been removed from the runtime path. Only self-hosted endpoints are supported.

The language protocol asks a connected language model to respond in the user's language. This is not a substitute for multilingual model weights: the base autonomous fallback does not become a full multilingual language model just because the prompt says so.

Likewise, reasoning instructions improve answer discipline but do not create human-like reasoning or train model weights. The deterministic reasoning kernel handles a limited set of arithmetic, planning, comparison, and follow-up patterns. Real open-ended analysis requires a capable local model, adequate compute, and evaluation.

Image generation and photo understanding are separate capabilities. A local text model is not automatically a vision model; configure `NEXORA_LOCAL_VISION_MODEL` only after verifying image-input support. The local image generator must be separately hosted and reachable from the Render service. No model weights or GPU server are bundled in this repository.
