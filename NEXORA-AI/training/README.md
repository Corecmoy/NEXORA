# Training pipeline (phone-first)

The phone is the control device. Actual training runs in a temporary cloud notebook/GPU environment when available; the phone itself is not expected to train model weights.

## Stages

1. Validate and import reviewed JSONL records into SQLite.
2. Build a retrieval prototype over approved knowledge before fine-tuning.
3. Select a small open-weight base model only after checking its model-card license, supported languages, memory needs, and commercial/use restrictions.
4. Create instruction examples from permitted sources; deduplicate and remove private data.
5. Split by source/conversation into train, validation, and held-out test sets to reduce leakage.
6. Run a small LoRA/QLoRA experiment in a cloud notebook.
7. Save adapter checkpoints, tokenizer/template metadata, dataset manifest, training config, and evaluation results to durable storage.
8. Compare against the untouched base model. Reject regressions.
9. Only then test a quantized inference build and Telegram integration.

## Initial candidate

Qwen3-0.6B is a candidate for an inexpensive proof of concept, not a final model choice. Before use, review the exact model card and license at https://huggingface.co/Qwen/Qwen3-0.6B. Do not assume that every model variant has identical terms.

## Not included yet

No GPU job is running, no weights have been trained, and no deployment endpoint exists. Do not put API keys or cloud credentials in this repository. Store checkpoints in private storage and commit only small configuration/metadata files.
