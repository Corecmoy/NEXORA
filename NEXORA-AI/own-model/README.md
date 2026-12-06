# NEXORA Core — first-party model research

This directory contains NEXORA's own decoder-only Transformer implementation. Its architecture code, byte tokenizer, training loop, checkpoint format, and inference server are maintained in this repository. It does **not** load Qwen, Llama, Mistral, GPT, or another vendor's pretrained weights.

## Honest status

- Architecture and training/inference code: implemented here.
- Pretrained external weights: none used.
- NEXORA-trained weights: **not yet produced**. A checkpoint exists only after a successful training run.
- Capability: an initially trained small model will be a research prototype, not a ChatGPT-level assistant.
- Training compute: PyTorch CPU is supported for tiny experiments; useful language-model training needs a substantial clean corpus and accelerator time. The existing Render free service is not a training host.

## Design

- Decoder-only Transformer with causal self-attention, learned position embeddings, residual MLP blocks, and LayerNorm.
- UTF-8 byte tokenizer (256 byte values plus BOS/EOS/UNK). It handles arbitrary scripts without importing a third-party tokenizer, at the cost of longer sequences.
- Next-byte prediction objective.
- Configurable dimensions, context length, batch size, learning rate, epochs, and device.
- Checkpoints include the exact model config and tokenizer metadata.
- Local HTTP inference endpoint with optional bearer-token authentication.

## Quick start

Python 3.10+ and PyTorch 2.x are required.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r NEXORA-AI/own-model/requirements.txt
python NEXORA-AI/own-model/train.py --data NEXORA-AI/own-model/data/bootstrap_ru.txt --out checkpoints/nexora-core.pt --steps 50 --context 128 --width 32 --layers 2 --heads 4 --device cpu
python NEXORA-AI/own-model/serve.py --checkpoint checkpoints/nexora-core.pt --host 127.0.0.1 --port 8088
```

On Windows, activate the virtual environment with `.venv\\Scripts\\activate`.

The bootstrap text is a tiny synthetic smoke-test corpus, not a sufficient training dataset. Replace or extend it with reviewed, licensed, high-quality text. Do not scrape private chats or ingest secrets. The trainer supports plain UTF-8 text files and JSONL rows containing `text`, or instruction rows with `instruction` and `ideal_output`. JSONL records are included only when `review_status` is `approved` or `reviewed`, `license_reviewed` and `privacy_reviewed` are true, and `consent_status` is `not_required` or `granted`; pending, rejected, withdrawn, and unreviewed records are excluded. Knowledge-base `title`/`content` rows are not silently treated as training examples. For database-exported corpora, keep train and validation files separate and pass `--validation-data`. For prepared `.txt` corpora, pass the adjacent `manifest.json` with `--manifest`; the trainer checks the rights-review marker, source/license metadata, split name, and SHA-256. The bundled bootstrap smoke-test file is the only `.txt` exception.

Training is resumable: pass `--resume checkpoints/nexora-core.pt` to continue from a prior checkpoint. Checkpoints retain model and optimizer state, completed step count, initialization metadata, and a SHA-256 fingerprint of the training corpus. Keep the same tokenizer and model configuration when resuming.

## API

`POST /v1/chat/completions` accepts a small OpenAI-compatible subset:

```json
{"model":"nexora-core","messages":[{"role":"user","content":"Привет"}],"max_tokens":80,"temperature":0.8}
```

Response contains `choices[0].message.content`. Set `NEXORA_MODEL_API_KEY` to require a bearer token. Bind to localhost during development; use TLS and a private network/reverse proxy before exposing it publicly.

## Next milestones

1. Build a legally usable Russian/multilingual corpus with source and license manifests.
2. Run tokenizer/data-quality checks and establish held-out validation/test sets.
3. Train small checkpoints, track loss/perplexity and behavioral evaluations.
4. Improve tokenizer, context length, architecture, and data only when measurements justify it.
5. Add supervised instruction tuning using reviewed examples.
6. Evaluate hallucinations, safety, multilingual quality, latency, and regressions before any Telegram rollout.

Do not describe the model as trained or capable until checkpoint files exist and evaluation results support the claim.
