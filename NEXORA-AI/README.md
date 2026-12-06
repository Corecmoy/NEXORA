# NEXORA AI

NEXORA AI is a separate research and development project for building an independently runnable assistant model and knowledge system. It does not replace the production Telegram bot until the model has passed evaluation.

## Project goals

1. Build a curated, traceable knowledge base that can be extended over time.
2. Use retrieval-augmented generation (RAG) to let a model consult that knowledge.
3. Prepare licensed, reviewed examples for optional LoRA/QLoRA fine-tuning.
4. Evaluate quality before changing the production bot.
5. Eventually run the selected open-weight model without Groq or Moondream APIs.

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
