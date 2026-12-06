# NEXORA AI implementation roadmap

This roadmap tracks the first-party NEXORA Core model and its supporting data system. A third-party pretrained model is not the product or a substitute for NEXORA's own weights.

## Completed foundation

- First-party decoder-only Transformer, corpus-trained BPE tokenizer (plus legacy byte-checkpoint support), training loop, checkpoint format, and local inference API in `own-model/`.
- First-party Vision Lite CNN classifier and conditional geometric image generator, trained from random initialization on procedurally generated data; separate endpoints are wired into the local inference server.
- GitHub Actions CPU workflow publishes accepted text checkpoints and Vision Lite checkpoints to the `model-state` branch; Deepnote provides a scheduled validation-gated CPU continuation.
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

- An experimental NEXORA Core checkpoint exists, but its Russian generations remain incoherent and it is not production-ready.
- No large Russian or multilingual corpus has passed rights review and been prepared.
- No GPU training run has been completed.
- The current BPE tokenizer and small Transformer remain research baselines, not a capable general assistant.
- No production inference endpoint for the first-party checkpoint is running.
- Vision Lite is limited to simple synthetic geometric shapes; it is not a general-purpose photo analyzer or photorealistic image generator.
- Production Telegram bot has not been switched to the experimental text checkpoint; Render has not been deployed.

## Next engineering stages

1. Continue validation-gated BPE training from the accepted checkpoint and inspect fixed Russian prompt generations after every run.
2. Increase model capacity and context only in separately evaluated experiments; keep the held-out test split untouched.
3. Expand the licensed Russian corpus only after exact revisions and rights are reviewed.
4. Evaluate factuality, Russian fluency, multilingual behavior, instruction following, safety, repetition, and latency across checkpoints.
5. Validate Vision Lite held-out metrics and generated images; keep its narrow geometric scope explicit.
6. Build a separate supervised instruction set from licensed/synthetic/reviewed examples; never convert private chat history into training data automatically.
7. Test text, vision, and image-generation endpoints together through the Telegram bot in a staging environment.
8. Only after text and multimodal checkpoints pass release gates, enable an opt-in feature flag and rollback path for Telegram integration.
9. Select an inference host without assuming a guaranteed free always-on GPU service; do not create paid infrastructure without approval.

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
