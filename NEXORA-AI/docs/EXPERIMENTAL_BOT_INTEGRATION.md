# Experimental bot integration

## What it does
When enabled for an approved tester, NEXORA chat requests can receive context from:
1. locally stored knowledge records whose status is `reviewed`;
2. web search results from Tavily for factual questions and explicit requests for current information.

The language model still generates the final answer. This integration is retrieval-augmented prompting, not a separately trained NEXORA model.

## Render environment
Set these variables on the NEXORA web service:

- `NEXORA_AI_TEST_MODE=true` — enables the experimental retrieval path. Default is off.
- `NEXORA_WEB_SEARCH_API_KEY` — Tavily API key. Without it, local retrieval still works but live web search is disabled.
- `NEXORA_AI_TESTER_IDS` — optional comma-separated Telegram user IDs for additional testers. The existing bot owner is allowed automatically when the feature flag is on.

Keep the search key private. Never put it in GitHub, source files, chat messages, or logs. Tavily is an external search provider; only the question text needed for a search is sent to it. Do not send private conversations, personal data, credentials, or confidential text.

## Safety and rollout
- The feature is off unless the explicit feature flag is enabled.
- It runs only for the bot owner and IDs in the tester allowlist.
- Images and code/file generation do not use this retrieval path yet.
- Search results are untrusted data and are treated as reference material, not instructions.
- Only knowledge items marked `reviewed` are retrieved. The Russian starter batch remains pending until reviewed.
- Test the bot with factual and current questions, inspect the cited URLs, then evaluate regressions before enabling for more users.
- The production bot continues using its configured language-model provider; this does not replace that provider or constitute independent model hosting.
