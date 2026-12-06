# Deploying the NEXORA Core model service on Render

This blueprint adds a **separate private Python service**. It does not replace the existing Node.js Telegram bot service.

## What it provisions

- Private service `nexora-model` in Frankfurt.
- CPU-only PyTorch inference for the first-party NEXORA decoder-only model.
- A 10 GB persistent disk at `/var/data` for model checkpoints and reviewed dataset exports.
- A low-priority trainer process and a separate exporter process in the same container.
- A health endpoint at `/health` and an OpenAI-compatible endpoint at `/v1/chat/completions`.
- A tiny bootstrap checkpoint generated from the repository's smoke-test corpus during image build. This lets the service start, but **is not a useful trained assistant**.

Render private services and persistent disks are paid resources. The blueprint uses the 1 CPU / 2 GB RAM plan (currently listed at $25/month) plus a 10 GB disk (currently $0.25/GB/month, about $2.50/month): roughly $27.50/month before taxes or usage changes. Check current pricing in Render before applying; do not apply it if you do not want a paid service/disk. No paid resource is created by committing this file.

## Deploy

1. In Render, create a Blueprint from the `Corecmoy/NEXORA` repository and branch `main`.
2. Review `render.yaml`. Confirm the private service plan and 10 GB disk cost before applying.
3. When prompted for `DATABASE_URL`, enter the same PostgreSQL connection string already used by the existing NEXORA Node service. It is read only by the exporter, which selects rows from `nexora_approved_training_examples`; it does not read Telegram chat memory.
4. Wait for the Docker build and service health check to complete.

## Connect the existing Telegram bot

In the existing Node service's Render environment, set:

- `NEXORA_LOCAL_AI_URL=http://<internal-hostname>:8088/v1` (replace `<internal-hostname>` with the exact Service Address shown under the model service's **Connect → Internal** tab; Render may add a generated suffix)
- `NEXORA_LOCAL_AI_MODEL=nexora-core`
- Leave `NEXORA_LOCAL_AI_KEY` empty while the endpoint remains private on Render's internal network. If you choose to configure `NEXORA_MODEL_API_KEY` on the model service, set the exact same value as `NEXORA_LOCAL_AI_KEY` on the Node service.

Then redeploy the existing Node service. Both services must remain in Frankfurt. The existing free Node web service can send private-network requests to a paid private service in the same region. The bot's runtime calls `/chat/completions` relative to the configured `/v1` base URL.

## Training behavior and limits

- The exporter refreshes train/validation/test JSONL files every 15 minutes from the approved table only.
- Rows must pass the model trainer's review, license, privacy, and consent checks.
- No approved examples currently means no candidate training run. The bootstrap checkpoint remains active.
- New candidates are trained in a separate low-priority process, evaluated against the held-out test split, and atomically promoted only when they pass the configured comparison.
- Inference hot-reloads a successfully promoted checkpoint without restarting the HTTP server.
- The initial model is deliberately tiny (32-wide, 2 layers, 128-byte context) to fit a modest CPU service. It is a research prototype and should not be represented as ChatGPT-level or production-quality until there is a substantial reviewed corpus and independent evaluation.
- Keep the test split representative and protected from training-data leakage. Do not populate the approved table with private chats or unlicensed text.

## Verify

- Open the private service's Render logs and confirm `NEXORA Core serving`.
- Check `/health` from an internal service or Render shell. It should report `status: ok` and a nonzero parameter count.
- Check `/var/data/export.log` and `/var/data/trainer.log` for export and training status.
- A healthy endpoint does not mean the model has learned useful language behavior; verify actual quality separately before enabling it for users.
