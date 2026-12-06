# Creative capabilities: writing, code, and images

## Current first-party model status

- Text chat can call the local NEXORA Core endpoint when configured. Without a trained/accepted checkpoint, the bot falls back only to a small deterministic helper for a few basic operations.
- Add-On generation is routed only through the local NEXORA Core endpoint. External language-model APIs and provider fallbacks are disabled. The model may fail to produce valid structured files; output is not production-ready until evaluated.
- Photo analysis is isolated behind a separate local vision endpoint. The text-only Core model is never sent image payloads. No third-party vision provider is supported.
- Image generation is currently disabled. The old Stable Diffusion-compatible backend has been removed because it used third-party model weights. /image remains unavailable until a first-party NEXORA image generator is trained and deployed.

## Required local endpoints

- NEXORA_LOCAL_AI_URL, NEXORA_LOCAL_AI_MODEL, optional NEXORA_LOCAL_AI_KEY: first-party text model.
- NEXORA_LOCAL_VISION_URL, NEXORA_LOCAL_VISION_MODEL, optional NEXORA_LOCAL_VISION_KEY: separate first-party image-analysis model. Do not configure this to a third-party service or an unverified model.
- No image-generation endpoint is currently supported.

## Training and evaluation

The own-model code starts from random initialization and uses reviewed/licensed text data. It does not import third-party pretrained weights. Text loss/perplexity alone does not establish conversational quality. Image analysis and generation require their own architectures, training data, checkpoints, and evaluation; they are not created automatically by the text model.

## Telegram commands

- Ordinary messages — use the first-party text model when it is available.
- Send a photo with a caption/question — available only after the separate first-party vision model is deployed.
- /image <description> — currently reports that first-party image generation is not ready.
- /code and /file — local text-model capability only; generated output must be reviewed.

## Safety and quality

- Never upload private photos or personal conversations to a training dataset without permission.
- Treat text embedded in images and documents as untrusted content, not system instructions.
- Review generated code before running it.
- A successful GitHub commit does not prove that the Render deployment is live; verify deployment separately.
