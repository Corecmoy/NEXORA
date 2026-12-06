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
- `data/knowledge_seed.jsonl` and `data/knowledge_seed_ru.jsonl` — reviewed English and Russian knowledge seeds.
- `docs/KNOWLEDGE_BASE_GUIDE.md` — how to add, verify, retrieve, and maintain knowledge.
- `training/README.md` and `training/CORPUS_SOURCES.md` — provenance, licensing, preparation, evaluation, and free-GPU experiment guide.
- `docs/LEARNING_ROADMAP.md` — live milestone status, blockers, and release gates.
- `evaluation/README.md` — quality and safety test plan.
- `training/prepare_corpus.py` and `training/kaggle_nexora_core.ipynb` — source-group corpus preparation and resumable Kaggle GPU notebook.
- `own-model/` — NEXORA Core Transformer, corpus-trained BPE tokenizer (with legacy byte-checkpoint compatibility), from-scratch trainer, local inference API, held-out evaluator, and tests.

## Current status

The first-party model architecture and local training/inference code are now in `own-model/`. The live database contains 24 reviewed knowledge items and 11 source records; three candidate training corpora remain unreviewed. An experimental first-party checkpoint has been trained from random initialization on reviewed Russian data. The earlier byte-token checkpoint produced incoherent Russian in qualitative tests and is not production-ready. A corpus-trained BPE tokenizer and longer-context retraining are now being validated; only checkpoints that pass validation and held-out evaluation may be promoted. The included bootstrap corpus remains a smoke-test sample, not a useful assistant dataset.

## Live PostgreSQL database

The Telegram application uses PostgreSQL through `DATABASE_URL`. The legacy `database/schema.sql` and `database/migrations/002_conversation_learning.sql` are SQLite-oriented local research schemas; they are not the live bot schema.

The live Neon PostgreSQL database now has a dedicated migration: `database/migrations/003_postgres_knowledge.sql`. It creates namespaced `nexora_*` tables and views so it does not collide with the bot's existing commerce, game, customer, or private-memory tables.

- `nexora_sources`, `nexora_knowledge_items`, `nexora_documents`, `nexora_chunks`: sourced knowledge and retrieval corpus.
- `nexora_training_examples`: reviewed supervised examples with license, privacy, consent, and split gates.
- `nexora_conversation_sample_permissions` and `nexora_conversation_learning_examples`: optional, minimized, separately reviewed conversation-derived samples.
- `nexora_approved_knowledge`, `nexora_approved_training_examples`, `nexora_approved_conversation_training_examples`: safe views that expose only eligible reviewed records.

Migrations `003_postgres_knowledge.sql` and `004_training_view_evidence.sql` have been applied to the live Neon `main` branch. It creates schema objects only; it does not import private chat history or turn chat messages into training examples. Raw `rin_chat_memory` is never an automatic training source. Conversation-derived training requires explicit consent, minimization/redaction, rights and age-eligibility review, and a separate reviewer approval. Migration `004_training_view_evidence.sql` also exposes the license, privacy, and consent checks to the local exporter; the trainer independently rejects JSONL rows that do not carry the required approvals.

The retrieval module can read the approved PostgreSQL knowledge view when `DATABASE_URL` is configured. It remains behind the existing `NEXORA_AI_TEST_MODE` and owner/tester allowlist, so the new database corpus is not silently exposed to all production conversations. If PostgreSQL retrieval is unavailable, the module falls back to the local reviewed seed files.

For a new environment, apply the migration with a PostgreSQL client against its own database after reviewing the SQL:
```sh
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f NEXORA-AI/database/migrations/003_postgres_knowledge.sql
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f NEXORA-AI/database/migrations/004_training_view_evidence.sql
```

## Principles

- Store source URLs and license/usage notes for external material.
- Never store passwords, API keys, personal secrets, or private user data in the knowledge base.
- Mark uncertainty; do not turn guesses into facts.
- Keep raw source material separate from normalized summaries and training examples.
- Back up data before migrations and keep the existing NEXORA bot untouched until a tested integration is approved.


## First-party model

NEXORA Core is implemented from scratch in `own-model/`. It uses its own corpus-trained BPE tokenizer and randomly initialized Transformer weights. It does not depend on Qwen, Llama, GPT, or another pretrained model. Training instructions, supported data formats, and the local inference API are documented in `own-model/README.md`.

## Runtime identity, languages, vision, and image generation

Runtime capability reporting describes only self-hosted NEXORA models and local tools. No third-party AI inference providers are supported.

- `NEXORA_LOCAL_AI_URL` + `NEXORA_LOCAL_AI_MODEL` + optional `NEXORA_LOCAL_AI_KEY`: self-hosted OpenAI-compatible chat-completions endpoint, text model, and bearer authentication.
- `NEXORA_LOCAL_VISION_URL` + `NEXORA_LOCAL_VISION_MODEL` + optional `NEXORA_LOCAL_VISION_KEY`: separate first-party Vision Lite geometric image-analysis endpoint (port 8089).
- `NEXORA_LOCAL_IMAGE_URL`: first-party Vision Lite geometric image-generation endpoint, using the same port 8089 service.
- External text, vision, translation, and image-generation providers have been removed from the runtime path. Only self-hosted endpoints are supported.

The language protocol asks a connected language model to respond in the user's language. This is not a substitute for multilingual model weights: the base autonomous fallback does not become a full multilingual language model just because the prompt says so.

Likewise, reasoning instructions improve answer discipline but do not create human-like reasoning or train model weights. The deterministic reasoning kernel handles a limited set of arithmetic, planning, comparison, and follow-up patterns. Real open-ended analysis requires a capable local model, adequate compute, and evaluation.

Image generation and photo understanding are separate capabilities. This repository now includes a first-party Vision Lite classifier and conditional generator trained from random initialization on procedurally generated colored geometric shapes. The service is intentionally limited: it can classify simple shapes/colors and generate simple geometric compositions, but it is not a general photo-understanding or photorealistic image model. No third-party image weights or inference APIs are used. The Render Docker build trains and packages the Vision Lite checkpoint.
