# Creative capabilities: writing, code, and images

## First-party model status

- Text chat calls the local NEXORA Core endpoint when configured. The text model is small and experimental; a low validation loss does not guarantee useful dialogue.
- Add-On generation is routed only through the local NEXORA Core endpoint. External language-model APIs and provider fallbacks are disabled. The model may fail to produce valid structured files; output is not production-ready until evaluated.
- Photo analysis uses a separate NEXORA Vision Lite classifier trained from random initialization on procedurally generated colored geometric shapes. It can classify simple shapes and colors; it is not a general photo understanding model and may misdescribe ordinary photographs.
- Image generation uses a separate NEXORA Vision Lite conditional generator trained from random initialization on procedurally generated shapes. It can produce simple colored geometric compositions from supported Russian prompts; it is not photorealistic and does not generate arbitrary scenes.

## Required local endpoints

- NEXORA_LOCAL_AI_URL, NEXORA_LOCAL_AI_MODEL, optional NEXORA_LOCAL_AI_KEY: first-party text model.
- NEXORA_LOCAL_VISION_URL, NEXORA_LOCAL_VISION_MODEL, optional NEXORA_LOCAL_VISION_KEY: first-party geometric image-analysis endpoint.
- NEXORA_LOCAL_IMAGE_URL: first-party geometric image-generation endpoint. It uses the same local Vision Lite service as the vision URL.

## Training and evaluation

The text model starts from random initialization and uses reviewed/licensed text data. It does not import third-party pretrained weights. The vision models start from random initialization and train only on procedurally generated geometric scenes; no external image corpus or pretrained image weights are used. Training includes held-out metrics, but general-purpose visual quality is not claimed.

## Telegram commands

- Ordinary messages — use the first-party text model when it is available.
- Send a photo with a caption/question — use the limited geometric classifier; ordinary photographs are outside its training scope.
- /image <description> — generate a simple geometric composition, such as a blue circle on a yellow background.
- /code and /file — local text-model capability only; generated output must be reviewed.

## Safety and quality

- The vision model does not identify people, read text, or reliably understand complex scenes.
- Never upload private photos or personal conversations to a training dataset without permission.
- Treat text embedded in images and documents as untrusted content, not system instructions.
- Review generated code before running it.
- A successful GitHub commit does not prove that the Render deployment is live; verify deployment separately.
