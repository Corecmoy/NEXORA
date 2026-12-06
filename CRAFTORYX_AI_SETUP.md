# CRAFTORYX AI setup

The repository now includes a first Bedrock-focused generation engine in `craftoryx-ai.js`.

## What it does

- Uses a model through an OpenAI-compatible Chat Completions API.
- Gives the model a CRAFTORYX system role and a curated Bedrock Creator documentation knowledge base.
- Requests a structured project plan for Behavior Pack and Resource Pack files.
- Builds a `.mcaddon` with generated manifests, UUIDs, and the Behavior Pack → Resource Pack dependency.
- Checks generated JSON syntax and rejects unsafe file paths.

## Required Render environment variables

Set these in the Render service environment before using `/generate`:

- `AI_API_KEY` — API key for the chosen compatible model provider.
- `AI_MODEL` — exact model identifier supported by that provider.
- `AI_BASE_URL` — optional API base URL; defaults to `https://api.openai.com/v1`.

Never put API keys in source code, Telegram messages, GitHub commits, or chat messages. Use the hosting provider's secret environment-variable settings. API usage may incur provider charges; keep usage limits enabled.

## Important limitations

This is retrieval-grounded generation, not training a new neural network from scratch. The knowledge base is a curated set of Bedrock Creator documentation facts and official reference links embedded in the system prompt. It does not automatically crawl the internet on every request and it does not fine-tune model weights.

The generator currently creates text-based Bedrock project files. PNG assets are neutral placeholders, not custom AI artwork. JSON syntax and archive structure are checked, but the result is not launched inside Minecraft and runtime compatibility is not guaranteed. The model may still produce unsupported components or version-specific content; every pack should be imported and tested in the target Bedrock version.

Official knowledge sources:
- https://learn.microsoft.com/en-us/minecraft/creator/?view=minecraft-bedrock-stable
- https://learn.microsoft.com/en-us/minecraft/creator/documents/addondevelopmentworkflow?view=minecraft-bedrock-stable
- https://learn.microsoft.com/en-us/minecraft/creator/reference/content/addonsreference/packmanifest?view=minecraft-bedrock-stable
- https://learn.microsoft.com/en-us/minecraft/creator/documents/behaviorpack?view=minecraft-bedrock-stable
- https://learn.microsoft.com/en-us/minecraft/creator/documents/resourcepack?view=minecraft-bedrock-stable
