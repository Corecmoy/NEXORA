# Deploying the NEXORA Core model service on Render

This blueprint adds a **separate private Python service**. It does not replace the existing Node.js Telegram bot service.

## What it provisions

- Private service `nexora-model` in Frankfurt.
- CPU-only PyTorch inference for the first-party NEXORA decoder-only model on port 8088.
- NEXORA Vision Lite endpoints loaded into the same local inference server on port 8088, containing a first-party geometric image classifier and conditional image generator trained from random initialization on procedurally generated scenes.
- A 10 GB persistent disk at `/var/data` for text-model checkpoints and reviewed dataset exports.
- A pinned OpenAssistant OASST1 Russian dialogue subset (Apache-2.0) plus a capped, explicitly synthetic Russian instruction supplement (CC0-1.0), both curated during image build; an optional read-only exporter can add NEXORA-approved examples.
- A low-priority trainer process that periodically trains candidates while the inference server stays online.
- A text-model health endpoint at `/health` and OpenAI-compatible endpoint at `/v1/chat/completions` on port 8088.
- Vision status is included in `http://<internal-hostname>:8088/health`; image analysis is handled at `/v1/chat/completions`, and geometric image generation at `/v1/images/generations` on the same port.
- A tiny initial checkpoint trained from the curated public corpus during image build and evaluated on the held-out test split. It lets the service start with corpus-trained weights, but **is not a capable assistant**.

Render private services and persistent disks are paid resources. The blueprint uses the 1 CPU / 2 GB RAM plan (currently listed at $25/month) plus a 10 GB disk (currently $0.25/GB/month, about $2.50/month): roughly $27.50/month before taxes or usage changes. Check current pricing in Render before applying; do not apply it if you do not want a paid service/disk. No paid resource is created by committing this file.

## Deploy

1. In Render, create a Blueprint from the `Corecmoy/NEXORA` repository and branch `main`.
2. Review `render.yaml`. Confirm the private service plan and 10 GB disk cost before applying.
3. No database credential is required for the public OASST1 corpus. If you later want to add NEXORA-approved examples, configure `DATABASE_URL` manually as an optional environment variable; the exporter opens it read-only and selects only `nexora_approved_training_examples`.
4. Wait for the Docker build and service health check to complete.

## Connect the existing Telegram bot

In the existing Node service's Render environment, set:

- `NEXORA_LOCAL_AI_URL=http://<internal-hostname>:8088/v1` (replace `<internal-hostname>` with the exact Service Address shown under the model service's **Connect → Internal** tab; Render may add a generated suffix)
- `NEXORA_LOCAL_AI_MODEL=nexora-core`
- Leave `NEXORA_LOCAL_AI_KEY` empty while the endpoint remains private on Render's internal network. If you choose to configure `NEXORA_MODEL_API_KEY` on the model service, set the exact same value as `NEXORA_LOCAL_AI_KEY` on the Node service.

Then redeploy the existing Node service. Both services must remain in Frankfurt. The existing free Node web service can send private-network requests to the paid private service in the same region.

Set these additional variables on the Node service:
- `NEXORA_LOCAL_VISION_URL=http://<internal-hostname>:8088/v1`
- `NEXORA_LOCAL_VISION_MODEL=nexora-vision-lite`
- `NEXORA_LOCAL_IMAGE_URL=http://<internal-hostname>:8088/v1`
- `NEXORA_LOCAL_VISION_KEY` — same secret value configured on the private model service (optional only while the private service is not exposed outside the private network).

The text, vision-analysis, and image-generation endpoints share port 8088. Vision Lite supports only simple colored geometric shapes; it is not a general-purpose photo model and does not identify people or read text. Image generation produces simple geometric compositions, not photorealistic images. These are first-party models trained from random initialization on synthetic data, not third-party pretrained weights.

## Training behavior and limits

- The image build downloads pinned revisions of two open datasets: OpenAssistant OASST1 (Apache-2.0) and SonexaAI's RU/EN Humanity Dataset (CC0-1.0). The tested importer currently produces 6,800 Russian prompt/response pairs: 4,107 from OASST1 and 2,693 from the CC0 supplement across train/validation/test. It keeps positive-reviewed, non-deleted Russian OASST1 user-to-assistant pairs, redacts obvious contact details, and splits by conversation tree. The CC0 supplement is explicitly synthetic/template-generated and capped at 2,500 training examples so it cannot dominate the human dialogue data. Both source cards and attribution are stored alongside the corpus.
- The optional exporter merges that public corpus with rows from `nexora_approved_training_examples`; the database connection is read-only. Telegram memory and raw chat logs are never queried.
- The trainer runs every 15 minutes by default, using new random training batches. It promotes a candidate only if validation loss does not regress; the test split is reserved for reporting, not model selection. Inference keeps serving the previous checkpoint during training.
- New candidates are trained in a separate low-priority process and atomically promoted only when validation loss is no worse than the active checkpoint; held-out test metrics are recorded for audit only.
- Inference hot-reloads a successfully promoted checkpoint without restarting the HTTP server.
- The initial text model is deliberately tiny (32-wide, 2 layers, 256-token context) to fit a modest CPU service. It is a research prototype and should not be represented as ChatGPT-level or production-quality until there is a substantial reviewed corpus and independent evaluation.
- Keep the test split representative and protected from training-data leakage. Do not populate the approved table with private chats or unlicensed text. OASST1 is a modest historical dataset, not a guarantee of conversational quality.

## Verify

- Open the private service's Render logs and confirm `NEXORA Core serving`.
- Check `/health` from an internal service or Render shell. It should report `status: ok` and a nonzero parameter count.
- Check `/var/data/export.log` and `/var/data/trainer.log` for export and training status.
- A healthy endpoint does not mean the model has learned useful language behavior; verify actual quality separately before enabling it for users.
