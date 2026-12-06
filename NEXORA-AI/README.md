# NEXORA AI

NEXORA AI is a separate research and development project for building an independently runnable assistant model and knowledge system. It does not replace the production Telegram bot until the model has passed evaluation.

## Project goals

1. Build a curated, traceable knowledge base that can be extended over time.
2. Implement and train NEXORA's own decoder-only Transformer from random initialization.
3. Prepare licensed, reviewed corpora and instruction examples; keep source provenance.
4. Evaluate each NEXORA checkpoint before changing the production bot.
5. Add retrieval, supervised instruction tuning, and multimodal components as separate measured milestones.

## Important distinction

- **Knowledge base:** facts and documents stored with source, date, license, and confidence metadata. The model retrieves these at answer time.
- **Training dataset:** reviewed input/output examples used to adjust model weights. A knowledge document is not automatically a training example.
- **NEXORA Core:** the first-party architecture, tokenizer, training loop, checkpoint format, and inference server in `own-model/`. It starts with random weights; no third-party pretrained weights are loaded.

## Repository layout

- `database/schema.sql` — SQLite starter schema.
- `data/knowledge_seed.jsonl` — initial curated knowledge records.
- `docs/KNOWLEDGE_BASE_GUIDE.md` — how to add, verify, retrieve, and maintain knowledge.
- `training/README.md` — staged phone-first cloud training plan.
- `evaluation/README.md` — quality and safety test plan.
- `own-model/` — NEXORA Core Transformer, UTF-8 byte tokenizer, from-scratch trainer, local inference API, and tests.

## Current status

The first-party model architecture and local training/inference code are now in `own-model/`. No trained NEXORA checkpoint exists yet. The included bootstrap corpus is a tiny smoke-test sample, not enough to create a useful assistant.

## Principles

- Store source URLs and license/usage notes for external material.
- Never store passwords, API keys, personal secrets, or private user data in the knowledge base.
- Mark uncertainty; do not turn guesses into facts.
- Keep raw source material separate from normalized summaries and training examples.
- Back up data before migrations and keep the existing NEXORA bot untouched until a tested integration is approved.


## First-party model

NEXORA Core is implemented from scratch in `own-model/`. It uses its own byte tokenizer and randomly initialized Transformer weights. It does not depend on Qwen, Llama, GPT, or another pretrained model. Training instructions, supported data formats, and the local inference API are documented in `own-model/README.md`. The old `model-server/` configuration is an optional third-party pretrained-model experiment only; it is not NEXORA Core and is not the project's own model.

## Runtime identity, languages, vision, and image generation

Runtime capability reporting describes only self-hosted NEXORA models and local tools. No third-party AI inference providers are supported.

- `NEXORA_LOCAL_AI_URL` + `NEXORA_LOCAL_AI_MODEL` + optional `NEXORA_LOCAL_AI_KEY`: self-hosted OpenAI-compatible chat-completions endpoint, text model, and bearer authentication.
- `NEXORA_LOCAL_VISION_MODEL`: explicitly names the local multimodal model used for photo analysis at the same local endpoint. Set it only if that model accepts image inputs.
- `NEXORA_LOCAL_IMAGE_URL`: local AUTOMATIC1111-compatible Stable Diffusion WebUI endpoint for `/image`.
- External text, vision, translation, and image-generation providers have been removed from the runtime path. Only self-hosted endpoints are supported.

The language protocol asks a connected language model to respond in the user's language. This is not a substitute for multilingual model weights: the base autonomous fallback does not become a full multilingual language model just because the prompt says so.

Likewise, reasoning instructions improve answer discipline but do not create human-like reasoning or train model weights. The deterministic reasoning kernel handles a limited set of arithmetic, planning, comparison, and follow-up patterns. Real open-ended analysis requires a capable local model, adequate compute, and evaluation.

Image generation and photo understanding are separate capabilities. A local text model is not automatically a vision model; configure `NEXORA_LOCAL_VISION_MODEL` only after verifying image-input support. The local image generator must be separately hosted and reachable from the Render service. No model weights or GPU server are bundled in this repository.
