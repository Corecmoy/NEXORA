# NEXORA Core training

The project trains its own small decoder-only Transformer from random initialization. No pretrained Qwen, Llama, Mistral, GPT, or other vendor weights are loaded by this pipeline.

See [CORPUS_SOURCES.md](./CORPUS_SOURCES.md) for a provenance-first shortlist of Russian-language corpora and licensing exclusions. These are candidates, not automatically approved training data.

The current reviewed conversational corpus importer combines pinned OpenAssistant OASST1 (Apache-2.0), a capped CC0 synthetic supplement, original NEXORA-authored examples, and a checksum-verified MIT Russian instruction/QA supplement (up to 15,000 additional rows). It filters the MIT supplement by role structure, Russian Cyrillic ratio, length, contact-data redaction, deduplication, and deterministic train/validation/test assignment. No external model weights are used.

## First experiment

See the own-model README for installation, corpus format, training flags, checkpoint structure, and local inference API.

The starter corpus is only a smoke test. A useful language model requires a much larger, diverse, legally usable corpus. The new first-party BPE tokenizer is trained from the reviewed training split and stored in each checkpoint. It falls back to raw bytes for unseen text; this does not guarantee multilingual ability.

## Training rules

1. Collect text only where the project has the rights to use it; retain source, author/publisher, license, and access date.
2. Exclude credentials, private messages, personal identifiers, sensitive data, and unreviewed content.
3. Deduplicate and normalize the corpus. Keep documents grouped by source before splitting to prevent leakage.
4. Maintain separate train, validation, and held-out test sets when the corpus is large enough. Tiny smoke-test data is not a valid evaluation set.
5. Start with a small configuration and record seed, data manifest, config, training loss, validation loss, and checkpoint hash.
6. Compare checkpoints on fixed Russian, multilingual, instruction-following, reasoning, and safety evaluations.
7. Do not integrate a checkpoint into the Telegram bot until it passes the quality and safety gates.

## Preparing a pretraining corpus

Use `prepare_corpus.py` on a directory containing one UTF-8 `.txt` file per work/document. The script normalizes Unicode and whitespace, removes control characters, deduplicates exact documents by SHA-256, groups files by their top-level source folder, and assigns entire groups to deterministic train/validation/test splits. This reduces source leakage between splits.

Example after checking the exact dataset revision, rights, and source metadata:

```sh
python NEXORA-AI/training/prepare_corpus.py \
  --input-dir ./licensed-russian-corpus \
  --output-dir ./prepared-corpus \
  --source-name "Reviewed Russian corpus" \
  --source-url "https://example.org/dataset" \
  --license "CC0-1.0" \
  --rights-reviewed \
  --rights-review-notes "Exact revision and included works checked"
```

The `--rights-reviewed` flag is an explicit confirmation, not a legal determination by the script. It refuses to prepare a corpus unless that flag is supplied. Inspect `manifest.json` before training; it records per-document hashes, source groups, splits, and skipped duplicates. Keep `test.txt` held out. The trainer and evaluator verify the manifest's source/license metadata and the SHA-256 of the selected split file; prepared text files without a matching manifest are rejected. The bundled synthetic smoke-test file is the only text-training exception.

Train the pretraining corpus with its manifest:

```sh
python NEXORA-AI/own-model/train.py \
  --data ./prepared-corpus/train.txt \
  --validation-data ./prepared-corpus/validation.txt \
  --manifest ./prepared-corpus/manifest.json \
  --out checkpoints/nexora-core.pt
```


## PostgreSQL dataset pipeline

The live Neon database uses the PostgreSQL schema in `database/migrations/003_postgres_knowledge.sql`. Add training records to `nexora_training_examples` only with source provenance and the required review fields. The exporter reads only `nexora_approved_training_examples`; it never reads `rin_chat_memory`.

After reviewed records have been approved and assigned to `train`, `validation`, or `test`, export them locally:

```sh
npm run data:export
```

This writes three JSONL files under `NEXORA-AI/data/exported-training/`. The directory is local generated data and must not be committed. Train with the train and validation files kept separate:

```sh
python NEXORA-AI/own-model/train.py \
  --data NEXORA-AI/data/exported-training/train.jsonl \
  --validation-data NEXORA-AI/data/exported-training/validation.jsonl \
  --out checkpoints/nexora-core.pt
```

Keep the test split untouched for final evaluation. An empty export is expected until actual licensed and reviewed examples are added; do not fill it with private chat logs or unverified scraped text.

Evaluate only after training, using the untouched test split:

```sh
python NEXORA-AI/own-model/evaluate.py \
  --checkpoint checkpoints/nexora-core.pt \
  --data ./prepared-corpus/test.txt \
  --manifest ./prepared-corpus/manifest.json \
  --out reports/nexora-core-test.json \
  --prompt "Объясни, что такое внимание в трансформере."
```

The report stores checkpoint/test-data hashes, held-out loss/perplexity, and optional qualitative samples. Perplexity is only a next-token metric; it does not establish conversational quality, factuality, or safety.


## Free GPU experiment notebook

A Kaggle notebook template is available at [`kaggle_nexora_core.ipynb`](./kaggle_nexora_core.ipynb). It trains only NEXORA Core from random initialization, expects separate reviewed train/validation/test inputs, keeps the test split out of training, and can resume from a saved checkpoint. Kaggle GPU access is free when available but is quota- and queue-limited; it is not guaranteed continuous compute.

## Compute reality

CPU training is supported for tiny experiments and code validation. It is not a practical way to train a strong general-purpose assistant. A cloud notebook with a GPU can run experiments, but a free session may be temporary and can disconnect; persistent training needs durable checkpoint storage. The existing Render free web service is not a model-training or GPU host.

## Current status

A first-party BPE checkpoint exists on the model-state branch and has been trained from random initialization on the reviewed Russian corpus. Its held-out loss/perplexity are recorded, but qualitative Russian completions remain incoherent; it is not a usable general assistant and is not connected to production. A validation-gated CPU continuation is running through Deepnote and GitHub Actions. Vision Lite has separate first-party training code for geometric image classification/generation; it is not a general-purpose photo or photorealistic model. No production deployment has been performed.
