# NEXORA AI implementation roadmap

## Current foundation
- Source-traceable knowledge schema and starter seed.
- SQLite initializer.
- Consent-gated conversation learning policy and migration.
- Initial Russian programming and mathematics batch (pending review).

## Next engineering stages
1. Run the database initializer in a controlled environment and validate imported row counts.
2. Apply migration 002 and test that unconsented, unredacted, withdrawn, or unreviewed examples never appear in the approved training view.
3. Add a JSONL validator (unique IDs, required fields, source metadata, valid confidence/status values).
4. Implement SQLite full-text search over reviewed knowledge and return source references with each result.
5. Add a feedback queue that stores only a rating or a voluntarily submitted correction; never silently copies a full chat transcript.
6. Build a human review/export step that produces separate RAG and fine-tuning datasets.
7. Evaluate a small open-weight model against a fixed Russian/English test set before any adapter training.
8. Keep all experimental model services separate from the production Telegram bot until tests and rollback are ready.

## Release gates
- No private chat ingestion or hidden collection.
- Consent, rights, age eligibility, redaction, and reviewer checks pass for every conversation-derived training sample.
- No training on validation/test examples.
- No external provider is removed until the replacement passes the same functional tests.
