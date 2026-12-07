# NEXORA / Craftoryx — Project handoff

Last recorded project checkpoint: 2026-12-07
Repository: https://github.com/Corecmoy/NEXORA
Production Render service: srv-dca0hhh7lnhs739vtlhg
Render dashboard: https://dashboard.render.com/web/srv-dca0hhh7lnhs739vtlhg
Bot: @craftoryxbot

## Working agreement
- The user will test the currently prepared version first. Do not overwrite or redeploy their test version while they are testing.
- After the user reports test results, continue improving the same project from the latest tested repository state.
- Avoid unnecessary questions and do not claim background work continues after a response.
- Do not claim a feature, deployment, model, or training run is complete unless verified.
- User requires a free solution and does not want paid hosting or paid APIs.
- The intended product is first-party NEXORA AI. Do not silently route requests to third-party LLMs and label them as NEXORA.
- Never put secrets, API keys, bot tokens, database credentials, or private user conversations in this document or training data.

## Latest code checkpoint
Latest known main commit: 471877fb10c7a2bca35c4afd7127c3761a5a8d9f
Commit: https://github.com/Corecmoy/NEXORA/commit/471877fb10c7a2bca35c4afd7127c3761a5a8d9f
Core CI run: https://github.com/Corecmoy/NEXORA/actions/runs/47779382619
Safety/persona CI run: 47779382660

The CI checks completed successfully for source/config validation, model/tokenizer checks, Docker build, local inference smoke tests, Python checks, and related startup/configuration checks. Passing CI does not prove that the new image has been deployed to Render or that Telegram production behavior is correct.

## Render deployment state at checkpoint
- Render service is configured for the main branch and auto-deploy.
- The last observed live deployment was still the older commit 32cfee9...; no successful deployment of 471877f was confirmed.
- The user was given the Render dashboard link and intends to deploy/test the prepared version.
- Do not create a separate Private Service from Blueprint: the proposed private service uses a paid plan and conflicts with the user's free-only requirement.
- Verify deployment commit, deploy status, startup logs, health endpoints, database readiness, and Telegram webhook before saying production is updated.

## Current implementation shape
- Root Dockerfile combines the Node Telegram bot and CPU Python/PyTorch inference in one service image, intended to fit the existing free web service rather than a separate paid model service.
- Root start.sh starts the local model server on 127.0.0.1:8088, waits for its health endpoint, then starts the Node bot.
- craftoryx-nexus.js uses local-only model routing and separate local Vision configuration; no external LLM fallback should be represented as first-party inference.
- server.js routes local image generation through the local model API and handles base64 image responses.
- NEXORA-AI/runtime.js reports text, Vision, and image endpoint availability separately and accurately.
- NEXORA-AI/own-model/serve.py loads the local checkpoints, exposes a local OpenAI-compatible API, and periodically syncs approved checkpoints from the model-state branch with validation/hash checks.
- start.sh starts inference and bot services; it does not train the model at runtime.
- Daily training is a separate GitHub Actions workflow.

## Model and training status (important limitations)
- Text model is an experimental small prototype (about 1.08M parameters; context 256; width 128; 4 layers; 4 heads; BPE vocab 2048). It is not comparable to ChatGPT and generated samples were previously incoherent/weak.
- A recent candidate text checkpoint was rejected safely because validation loss worsened (candidate 2.5728 vs baseline 2.5704); previous weights were retained.
- Earlier recorded text checkpoint evaluation: loss 2.5099, perplexity 12.3039. These figures do not imply conversational quality.
- Vision Lite currently handles synthetic geometric shapes, not general photo understanding. Held-out shape accuracy was about 99.67%, color/background accuracy 100%; these are narrow synthetic-task metrics only.
- Image generation is a simple first-party geometric generator, not photorealistic general-purpose image synthesis.
- No free GPU hosting/training provider was confirmed. Deepnote CPU machine previously had 2 vCPU / 5 GiB RAM / no GPU and a long training run was preempted after about 62 minutes.
- Training examples must be licensed/approved public material. Never train on private Telegram conversations without a separate explicit, informed consent and privacy design.

## Data and services
- Neon project ID: curly-queen-50453633. The database previously had 41 tables.
- Previously observed approved training-example tables were empty; approved knowledge table had 24 records. Recheck live DB before relying on these counts.
- Deepnote workspace/project/notebook references and training notes are recorded in prior conversation context; verify current access before use.
- Do not store credentials in GitHub or this handoff. Use existing service environment variables/secrets.

## Next steps after user testing
1. Ask for/inspect the exact observed failure only if needed; use the user's test report as the starting point.
2. Check current GitHub main SHA and compare it with the checkpoint above before editing.
3. Check Render's actual deployed commit and logs; do not assume auto-deploy happened.
4. Reproduce and fix reported issues in code, add/adjust tests, run CI.
5. Keep experimental model limitations explicit. Improve quality only with measured data and available compute; do not pretend that a tiny CPU prototype is already a capable general assistant.
6. Do not merge handoff documentation into main while the user is testing unless the user asks; this checkpoint is on a separate branch to avoid triggering a Render deployment.

## Continuity
This file is the durable project handoff and technical checkpoint. Update it after substantial changes and keep it free of secrets. Use the repository history and model-state branch as the source of truth; chat memory alone is not a complete backup.


## Telegram AI no-reply incident (2026-12-07)
- Production Render is confirmed live on commit 471877fb10c7a2bca35c4afd7127c3761a5a8d9f (deploy dep-dcb7b4m7bikc73comsug succeeded at 2026-12-07T09:01:58Z).
- Startup logs show NEXORA Core serving on 127.0.0.1:8088, /health returned 200, Telegram webhook configured, and one POST /v1/chat/completions returned 200 at 09:04:08Z. This proves an inference request reached the local model, but does not prove Telegram accepted the outgoing message.
- Production logs did not expose webhook request logs in the queried window. The previous sendBot helper returned fetch Response without parsing Telegram's JSON ok or checking HTTP status; therefore Telegram could reject an outgoing sendMessage without the bot noticing. It also sent model replies as one message even though Telegram sendMessage has a 4096-character text limit.
- A fix is staged on branch fix/telegram-ai-no-reply, PR https://github.com/Corecmoy/NEXORA/pull/3, latest branch commit 567d425903a5746a276461c607d1fca365bcc389.
- Changes: sendBot splits replies into 3800-character chunks, validates each Telegram API response, logs rejected sends and throws; privacy-safe diagnostics log update id/type and inference duration/output length without message content or user ids.
- Safety/persona CI run 47786959041 completed successfully. Core CI run 47786959193 was still running at checkpoint; check its current status before merging.
- PR is not merged and does not change Render production yet. After CI passes and review, merge/ship only when appropriate, then verify the Render deploy and test Telegram replies end-to-end.
