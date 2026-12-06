# NEXORA Core training

The project trains its own small decoder-only Transformer from random initialization. No pretrained Qwen, Llama, Mistral, GPT, or other vendor weights are loaded by this pipeline.

## First experiment

See the own-model README for installation, corpus format, training flags, checkpoint structure, and local inference API.

The starter corpus is only a smoke test. A useful language model requires a much larger, diverse, legally usable corpus. UTF-8 byte tokenization is deliberately simple and multilingual at the encoding level, but inefficient in sequence length; it does not guarantee multilingual ability.

## Training rules

1. Collect text only where the project has the rights to use it; retain source, author/publisher, license, and access date.
2. Exclude credentials, private messages, personal identifiers, sensitive data, and unreviewed content.
3. Deduplicate and normalize the corpus. Keep documents grouped by source before splitting to prevent leakage.
4. Maintain separate train, validation, and held-out test sets when the corpus is large enough. Tiny smoke-test data is not a valid evaluation set.
5. Start with a small configuration and record seed, data manifest, config, training loss, validation loss, and checkpoint hash.
6. Compare checkpoints on fixed Russian, multilingual, instruction-following, reasoning, and safety evaluations.
7. Do not integrate a checkpoint into the Telegram bot until it passes the quality and safety gates.

## Compute reality

CPU training is supported for tiny experiments and code validation. It is not a practical way to train a strong general-purpose assistant. A cloud notebook with a GPU can run experiments, but a free session may be temporary and can disconnect; persistent training needs durable checkpoint storage. The existing Render free web service is not a model-training or GPU host.

## Status

The source implementation exists. No trained NEXORA checkpoint or production inference endpoint has been created yet. Do not claim otherwise.
