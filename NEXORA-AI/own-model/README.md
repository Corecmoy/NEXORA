# NEXORA Core — first-party model research

This directory contains NEXORA's own decoder-only Transformer plus separate first-party geometric vision/image models. Their architecture code, tokenizer, training loops, checkpoint formats, and inference servers are maintained in this repository. They do **not** load Qwen, Llama, Mistral, GPT, Stable Diffusion, or another vendor's pretrained weights.

## Honest status

- Architecture and training/inference code: implemented here.
- Pretrained external weights: none used.
- Public training corpus: pinned sources below are downloaded and curated during the Render Docker image build; raw datasets are not committed.
- NEXORA-trained weights: the Docker image builds a tiny initial checkpoint from the curated public corpus and records held-out test metrics. The Render service then continues validation-gated training in the background.
- Capability: this is a small research prototype, not a ChatGPT-level assistant. The architecture and dataset size impose serious quality limits.
- Training compute: PyTorch CPU supports tiny experiments; useful large-scale pretraining needs much more data and accelerator time.

## Model design

- Decoder-only Transformer with causal self-attention, learned position embeddings, residual MLP blocks, and LayerNorm.
- Corpus-trained byte-pair encoding (BPE) tokenizer. Its merges are learned from the reviewed training split and stored in each checkpoint; the 256 raw byte IDs remain the lossless fallback for unseen text.
- Next-token prediction objective. The tokenizer is first-party code and uses no downloaded tokenizer vocabulary.
- Checkpoints include exact model config, tokenizer metadata, optimizer state, completed steps, and corpus fingerprints.
- Local text HTTP inference endpoint with optional bearer-token authentication.
- Inference hot-reloads a text checkpoint only after the replacement has loaded successfully; failed reloads leave the previous model active.
- Separate Vision Lite classifier and conditional image generator trained from random initialization on procedurally generated geometric scenes; their checkpoint stores both model state dictionaries and held-out metrics.

## Public training data

The Render image build downloads two pinned, openly licensed sources:

1. **OpenAssistant OASST1** — Apache-2.0. The importer keeps Russian, positive-reviewed, non-deleted direct user-to-assistant replies; redacts obvious contact details; and keeps each conversation tree in one split.
2. **SonexaAI RU/EN Humanity Dataset** — CC0-1.0. This source is explicitly synthetic/template-generated. Only Russian user/assistant pairs are kept, and training examples are capped at 2,500 so the synthetic supplement does not dominate the human dialogue data.
3. **Lev384501 Russian Instructions Cleaned** — MIT. The importer downloads immutable file revision `e04fb14`, verifies SHA-256 `21aee4edee6fb748e77eb5c2307ad5f33bb4dd572aa80fef9360dd03cc98ca08`, filters to Russian two-turn pairs with minimum length and Cyrillic-ratio checks, deduplicates against OASST1, and deterministically selects up to 12,000 train, 1,500 validation, and 1,500 test rows. The source is declared MIT-licensed and contains curated Russian instruction/QA pairs; quality remains subject to held-out evaluation.

The original importer sources contributed **6,830 Russian prompt/response pairs**:
- OASST1: 4,107 pairs.
- CC0 synthetic supplement: 2,693 pairs across train/validation/test.
- First-party CC0 supplement: 30 original persona, capability, and safety examples in the training split.

The additional MIT supplement contributes up to 15,000 more curated pairs (12,000 train, 1,500 validation, 1,500 test), for a maximum corpus of **21,830 pairs** before any further reviewed database examples. Actual accepted counts are printed by the importer after filtering.

Source revisions, source cards, license information, and attribution are stored beside the generated corpus. CI downloads and verifies each pinned source and checks all resulting splits.

The optional DATABASE_URL exporter can add rows from nexora_approved_training_examples using a read-only database transaction. It does not read Telegram chats, rin_chat_memory, raw logs, or secrets. No Neon connection is required to use the public datasets.

## Quick local start

Python 3.10+ and PyTorch 2.x are required.

~~~bash
python -m venv .venv
source .venv/bin/activate
pip install -r NEXORA-AI/own-model/requirements.txt
python NEXORA-AI/own-model/train.py --data NEXORA-AI/own-model/data/bootstrap_ru.txt --out checkpoints/nexora-core.pt --steps 50 --context 128 --width 32 --layers 2 --heads 4 --device cpu
python NEXORA-AI/own-model/serve.py --checkpoint checkpoints/nexora-core.pt --host 127.0.0.1 --port 8088
~~~

On Windows, activate the virtual environment with .venv\\Scripts\\activate.

The bootstrap text is a tiny synthetic smoke-test corpus, not a sufficient training dataset. The trainer supports plain UTF-8 text files and JSONL rows containing text, or instruction rows with instruction and ideal_output. JSONL records are included only when review_status is approved or reviewed, license_reviewed and privacy_reviewed are true, and consent_status is not_required or granted. Pending, rejected, withdrawn, and unreviewed records are excluded. Knowledge-base title/content rows are not silently treated as training examples.

For prepared .txt corpora, pass the adjacent manifest.json with --manifest; the trainer checks the rights-review marker, source/license metadata, split name, and SHA-256. The bundled bootstrap smoke-test file is the only .txt exception.

## First-party Vision Lite

Vision Lite is intentionally narrow rather than pretending to be a general image model:

- vision_model.py defines a small CNN classifier and a conditional deconvolutional generator from scratch.
- train_vision.py creates its own synthetic dataset of colored circles, squares, and triangles. No external images, pretrained weights, or model APIs are used.
- serve.py exposes the text, geometric-image analysis, and geometric-image generation endpoints on one port; vision_serve.py remains an optional standalone development server.
- Held-out classifier accuracy and generator pixel L1 loss must pass configured quality gates before the checkpoint is saved.
- Ordinary photographs, people, text, complex scenes, and photorealistic image generation are outside this model's training scope.

Local training and serving:

~~~bash
python NEXORA-AI/own-model/train_vision.py --out checkpoints/nexora-vision.pt --samples 12000 --epochs 8 --classifier-epochs 16 --generator-epochs 8 --batch-size 64 --device cpu
python NEXORA-AI/own-model/vision_serve.py --checkpoint checkpoints/nexora-vision.pt --host 127.0.0.1 --port 8089
~~~

The production Docker image reuses a quality-gated Vision Lite checkpoint from `model-state` or trains one from scratch if none is available. The unified `serve.py` process loads both the text and vision checkpoints and exposes all three endpoints on port 8088.
## Reward-driven learning and curriculum

The trainer runs a deterministic reward benchmark after candidate training. It awards points only for fixed, verifiable tasks (identity consistency, arithmetic, honest limitation statements, and concise explanations). A candidate cannot replace the active model if its reward score is lower than the active checkpoint's score, even if its language-model loss improves.

Successful benchmark runs add points to `learning-progress.json`; badges are granted for a clean test run or measurable reward improvement. Failed tasks become a prioritized lesson list for the next reviewed training cycle. The reward report is stored beside the candidate checkpoint and its hash is tied to the exact promoted checkpoint.

This is a measurable training objective, not consciousness, feelings, or a claim that the model independently wants something. The model's own generated answers are never automatically added to its training corpus: only approved, licensed, privacy-reviewed examples can train it. Reward points guide candidate selection; they do not magically update weights without new training data and compute.

Run the reward benchmark manually:

~~~sh
python NEXORA-AI/own-model/reward.py --checkpoint checkpoints/nexora-core.pt --out checkpoints/learning-reward.json --device cpu
~~~

## Background / incremental training

The Render startup script launches three separate processes in one private service:

- one HTTP server exposing the text, geometric vision-analysis, and geometric image-generation endpoints;
- a low-priority trainer, defaulting to 100 steps every 15 minutes;
- an exporter that merges the pinned public corpus with optional approved database rows.

The trainer resumes from the active checkpoint, builds a candidate in a separate process, compares candidate and active **validation loss**, and promotes only a candidate that is no worse than the active model. The current `assistant-only-v1` objective masks user-prompt tokens from the loss and trains on assistant responses; evaluation uses the same response-only target mask and the `Пользователь: …\nРИН:` prompt format. The versioned `rin-system-v3` prefix is shared by corpus import, held-out generation, and inference. The held-out test split is recorded for audit and is not used to select the candidate. The active checkpoint is replaced atomically, and inference hot-reloads it without restarting the HTTP server. If training or loading fails, the previous checkpoint remains active.

The worker uses a Linux advisory lock, lowers its OS process priority where supported, and limits numerical-library threads. It never learns directly from live Telegram conversations.

For a one-off local experiment:

~~~sh
python NEXORA-AI/own-model/online_train.py --once --device cpu --steps 100
~~~

The default polling interval is 15 minutes. Keep the active checkpoint on persistent storage shared with inference.

## Deploy on Render

The repository root contains `render.yaml`, which defines an optional private Python model service and a 10 GB persistent disk. It does not replace the existing Node.js Telegram bot service.

Read the Render deployment and bot-connection guide in RENDER.md before applying the Blueprint. The private service uses the 1 CPU / 2 GB plan and a persistent disk, so it is paid; committing the Blueprint does not create resources or incur charges. The existing bot connects using NEXORA_LOCAL_AI_URL and NEXORA_LOCAL_AI_MODEL.

## API

POST /v1/chat/completions accepts a small OpenAI-compatible subset:

~~~json
{"model":"nexora-core","messages":[{"role":"user","content":"Привет"}],"max_tokens":80,"temperature":0.8}
~~~

An optional `mode` (`chat`, `code`, or `file`) selects the structured response contract used by the Telegram bot; generated source is explicitly marked as untested. Response contains choices[0].message.content. Set NEXORA_MODEL_API_KEY to require a bearer token. Bind to localhost during development; use a private network/reverse proxy before exposing it publicly.

## Limitations and next milestones

- A small model trained from scratch on a corpus of up to 21,830 curated pairs will not behave like a large pretrained assistant. Expect incoherent or repetitive output until the architecture, data volume, and compute are substantially improved.
- The earlier byte-token checkpoint is retained only for reproducibility. New candidates target a first-party BPE vocabulary of up to 2,048 IDs and a 256-token context, with a 128-wide, 4-layer Transformer for the upgraded training profile. Tokenizer or architecture migrations are not directly comparable by validation loss; they pass an explicit quality ceiling before replacing the active checkpoint.
- The CC0 supplement is synthetic and template-generated; it is capped and attributed, but still requires quality monitoring.
- Perplexity/loss are language-modeling metrics, not proof of factual accuracy, safety, or conversational quality.
- Before a public rollout, expand the rights-reviewed corpus, improve model capacity and context, evaluate hallucinations and safety, and run independent behavioral tests.

Do not describe the model as capable or production-ready until real evaluation results support that claim.


## User-timed training sessions

Use `timed_train.py` when a training session should run for a chosen wall-clock duration.
It repeats short, validation- and reward-gated text-training cycles until the deadline,
stops child processes at the time limit, and never replaces the active text checkpoint
unless the existing quality gates pass. Vision Lite is trained once per session because
its current trainer does not support resuming optimizer state.

Examples:

~~~sh
# Two hours of training (Vision Lite first, then repeated text cycles)
python NEXORA-AI/own-model/timed_train.py --duration 2h

# 45 minutes, 250 text-training steps per cycle, skip vision
python NEXORA-AI/own-model/timed_train.py --duration 45m --steps-per-cycle 250 --skip-vision

# Four hours with explicit persistent checkpoint locations
python NEXORA-AI/own-model/timed_train.py --duration 4h \\
  --active /data/checkpoints/nexora-core.pt \\
  --candidate /data/checkpoints/nexora-core-candidate.pt \\
  --vision-active /data/checkpoints/nexora-vision.pt
~~~

Accepted duration suffixes are `s`, `m`, and `h`; the minimum is 60 seconds.
The reviewed train/validation/test JSONL files must exist before starting. Keep the
checkpoint directory on persistent storage shared with inference. A timed run controls
how long the worker is allowed to operate; it does not guarantee a particular quality
gain or that a checkpoint will be promoted.
