# CRAFTORYX AI setup

The repository now includes a first Bedrock-focused generation engine in `craftoryx-ai.js`.

## What it does

- Uses a model through an OpenAI-compatible Chat Completions API.
- Gives the model a CRAFTORYX system role and a curated Bedrock Creator documentation knowledge base.
- Requests a structured project plan for Behavior Pack and Resource Pack files.
- Builds a `.mcaddon` with generated manifests, UUIDs, and the Behavior Pack → Resource Pack dependency.
- Checks generated JSON syntax and rejects unsafe file paths.

## First-party model configuration

`/generate` calls only the local NEXORA Core endpoint:

- `NEXORA_LOCAL_AI_URL` — private URL of the NEXORA Core inference server.
- `NEXORA_LOCAL_AI_MODEL` — checkpoint/model label served by that endpoint.
- `NEXORA_LOCAL_AI_KEY` — optional bearer token for the local endpoint.

External model APIs and provider fallbacks are disabled. If the own model is not configured or cannot return valid JSON, generation fails closed rather than sending the prompt to another provider.

## Important limitations

The Bedrock documentation facts and templates are retrieval/prompt context, not model training data. The local NEXORA Core checkpoint is a small experimental model trained from random initialization; structured Add-On generation must not be described as reliable until it passes real output evaluation.

The generator currently creates text-based Bedrock project files. PNG assets are neutral placeholders, not custom AI artwork. JSON syntax and archive structure are checked, but the result is not launched inside Minecraft and runtime compatibility is not guaranteed. The model may still produce unsupported components or version-specific content; every pack should be imported and tested in the target Bedrock version.

Official knowledge sources:
- https://learn.microsoft.com/en-us/minecraft/creator/?view=minecraft-bedrock-stable
- https://learn.microsoft.com/en-us/minecraft/creator/documents/addondevelopmentworkflow?view=minecraft-bedrock-stable
- https://learn.microsoft.com/en-us/minecraft/creator/reference/content/addonsreference/packmanifest?view=minecraft-bedrock-stable
- https://learn.microsoft.com/en-us/minecraft/creator/documents/behaviorpack?view=minecraft-bedrock-stable
- https://learn.microsoft.com/en-us/minecraft/creator/documents/resourcepack?view=minecraft-bedrock-stable
