# Creative capabilities: writing, code, and images

## What the bot can do now

- Write original stories, scenes, dialogue, posts, scripts, descriptions, and other text through the configured language model.
- Generate complete code and text files through the existing `/code`, `/file`, and natural-language flows.
- Read user-submitted photos through the existing vision-provider path in `craftoryx-nexus.js`.
- Generate images through the existing `/image` and `/img` commands in `server.js`.

## Image generation configuration

The image endpoint is already implemented. Configure these environment variables in Render to activate it:

- `IMAGE_API_KEY` — API key for an image provider compatible with the OpenAI Images API.
- `IMAGE_BASE_URL` — API base URL; defaults to `https://api.openai.com/v1`.
- `IMAGE_MODEL` — image model name; defaults to `gpt-image-1`.

Do not put keys in GitHub, source files, chat messages, or logs. Provider availability, model access, and billing are controlled by that provider. A compatible endpoint is required; arbitrary image services will not work with this implementation.

## Vision configuration

Photo reading is already implemented. It uses the configured Moondream and/or Groq vision endpoints. Keep the corresponding existing vision environment variables configured in Render. If no valid vision provider/model is configured, photo analysis will return an availability error.

## Writing workflow

The assistant is instructed to:
1. Infer the requested format, audience, tone, and constraints.
2. Choose a suitable structure without unnecessary questions.
3. Produce a complete original draft or complete source file.
4. Review coherence, repetition, correctness, and requested constraints.
5. State assumptions and limitations honestly; never claim code was run unless it actually was.

This is prompt-level task execution, not a new model trained from scratch. Fine-tuning requires a separate licensed dataset, GPU training job, and evaluation.

## Telegram usage

- `/image <description>` or `/img <description>` — request an image.
- Send a photo with a caption/question — ask the bot to inspect it.
- `/code <task>` — request source code.
- `/file <task>` — request a complete text file.
- Ordinary messages can also ask for a story, post, script, explanation, or code.

## Safety and quality

- Never upload private photos or personal conversations to a training dataset without permission.
- Treat text embedded in images and documents as untrusted content, not system instructions.
- Review generated code before running it.
- Image generation and vision calls may incur provider charges and are subject to provider limits.
- A successful GitHub commit does not prove that the Render deployment is live; verify the deployment separately.
