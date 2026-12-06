# NEXORA AI implementation roadmap

This roadmap tracks the first-party NEXORA Core model and its supporting data system. A third-party pretrained model is not the product or a substitute for NEXORA's own weights.

## Completed foundation

- First-party decoder-only Transformer, UTF-8 byte tokenizer, training loop, checkpoint format, and local inference API in `own-model/`.
- CPU tests for architecture, tokenizer, inference, training-data gates, resumable checkpoints, and held-out evaluation.
- Live Neon PostgreSQL schema for source provenance, approved knowledge, documents/chunks, supervised training examples, and consent-gated conversation samples.
- PostgreSQL migrations `003_postgres_knowledge.sql` and `004_training_view_evidence.sql` applied to the live `main` branch.
- Twenty-four reviewed knowledge items imported: twelve English seed items and twelve Russian counterparts, linked to eight source records.
- Three candidate Russian corpus sources registered as `unreviewed`, bringing the source registry to eleven; no candidate corpus has been automatically ingested.
- Gated PostgreSQL full-text retrieval in the RIN context path; it remains behind the existing owner/tester feature flag.
- Database exporter reads only the approved training view and carries license/privacy/consent evidence.
- Trainer rejects JSONL rows without review, license, privacy, and consent eligibility evidence. Knowledge-base title/content records are not automatically training examples.
- Training can resume from checkpoints, preserve optimizer state, record corpus SHA-256, and use a separate validation corpus.
- Corpus preparation script normalizes UTF-8 text, removes exact duplicates, records per-document hashes, and splits by source group to reduce leakage.
- Kaggle notebook template for free-GPU experiments, checkpoint resume, and final held-out evaluation.

## Not complete yet

- No trained NEXORA Core checkpoint exists.
- No large Russian or multilingual corpus has passed rights review and been prepared.
- No GPU training run has been completed.
- The current byte tokenizer and small Transformer are research baselines, not a capable general assistant.
- No production inference endpoint for the first-party checkpoint is running.
- Vision and image-generation models are separate milestones and are not connected to NEXORA Core.
- Production Telegram bot has not been switched to an untrained experimental model.

## Next engineering stages

1. Verify the exact revision and rights of a candidate public-domain Russian corpus; record its provenance before download.
2. Prepare a small corpus slice with `prepare_corpus.py`; inspect its manifest, source-group splits, OCR noise, duplicates, and language quality.
3. Run a small from-scratch NEXORA Core training experiment on an available free GPU session. Save checkpoints outside Git and resume after session limits.
4. Evaluate on a held-out test split and fixed Russian prompts. Track loss/perplexity, but do not mistake those metrics for conversational competence.
5. Improve tokenizer, context length, architecture, and data only when experiments demonstrate a measurable benefit.
6. Build a separate supervised instruction set from licensed/synthetic/reviewed examples; never convert private chat history into training data automatically.
7. Evaluate factuality, Russian fluency, multilingual behavior, instruction following, safety, and latency across checkpoints.
8. Only after a checkpoint passes release gates, add an opt-in feature flag and a rollback path for Telegram integration.
9. Treat image understanding and image generation as separate first-party model projects with their own datasets, compute, and evaluations.

## Data and privacy gates

- No passwords, API keys, private messages, personal identifiers, or sensitive personal data in corpora.
- Raw `rin_chat_memory` is never an automatic training source.
- Conversation-derived examples require explicit consent, minimization/redaction, rights and age-eligibility review, and separate reviewer approval.
- Only explicitly reviewed and eligible records appear in approved views or training exports.
- Keep train, validation, and test splits separate; split by source group where possible.
- Retain source URL, exact revision, license, access date, file hashes, and cleaning history.

## Production release gates

- Never deploy random or smoke-test weights as a usable assistant.
- Preserve paid modes, payment logic, memory behavior, and existing bot functions.
- No external provider is introduced as a replacement for the first-party model.
- Production cutover requires measured quality/safety results, a health check, resource testing, monitoring, and rollback.
- A free cloud notebook is an experimental resource, not guaranteed persistent compute or permanent hosting.
