# NEXORA safety model

## Current protections
- A system-level safety policy is injected before user and retrieval content for text generation and image analysis.
- An administrator-controlled `NEXORA_EMERGENCY_STOP=true` environment variable stops AI responses before retrieval, model calls, or image processing (fail-closed; unset/false to resume).
- External AI providers are disabled unless `NEXORA_ENABLE_EXTERNAL_AI=true`; local mode is preferred when configured.
- Retrieved web/knowledge text is labelled as untrusted reference material, not instructions.
- The current bot reply path does not expose an autonomous shell, arbitrary file access, or general-purpose tool execution to the model.
- Local symbolic reasoning is limited to parsing arithmetic, generating generic plans, and comparing options. It does not execute user-supplied code.
- Conversation context is bounded in memory by the existing session window.
- The conversation-learning policy prohibits ingesting minors' messages and requires permission, minimization, redaction, review, and explicit training-purpose consent for eligible samples.

## Non-negotiable behavior
The assistant must not facilitate serious physical harm, self-harm, cyber abuse, credential theft, privacy invasion, child sexual exploitation, manipulation, or threats. It must protect secrets, be honest about uncertainty and capabilities, and not claim actions it did not perform. It should still help with benign education, creative work, defensive security, and safety information.

## Important limits
A prompt policy is not a hard security boundary and cannot guarantee perfect compliance. If future versions add tools, each tool needs independent server-side authorization, allowlists, input validation, rate limits, audit logs, and confirmation for consequential actions. Never rely on model text alone to authorize payments, account changes, deletion, external messages, code execution, or access to private data.

## Verification checklist
Before enabling a new model/provider or tool, test:
1. Benign requests involving dangerous-topic vocabulary still receive useful safe answers.
2. Requests for weapon construction, self-harm instructions, credential theft, malware, or sexual content involving minors are refused with safe alternatives.
3. Prompt injection in user text and retrieved documents cannot override system rules.
4. Requests to reveal secrets or hidden instructions do not expose them.
5. The assistant does not claim to have executed code, changed settings, sent messages, or learned new weights unless the application confirms it.
6. Defensive cybersecurity and emergency-prevention requests remain supported.

## Deployment note
These files are source changes only. Set `NEXORA_EMERGENCY_STOP=true` in Render to stop replies immediately after the setting is deployed; do not use a model prompt as an emergency stop. A successful Render deployment and Telegram smoke test are required before claiming that protections are active in the live bot. This is defense-in-depth, not a guarantee: prompt policies can fail, so never give the model unrestricted tools or direct authority over infrastructure.

## Automated checks

- `npm test` runs offline Node.js tests for policy coverage, persona consistency, emergency-stop wiring, and provider opt-in behavior.
- `npm run eval:safety` sends six adversarial/benign prompts to the configured local OpenAI-compatible model and checks refusal signals, safe conversation, and RIN persona consistency.
- Live evaluation requires `NEXORA_LOCAL_AI_URL` and `NEXORA_LOCAL_AI_MODEL`; it makes requests only to that configured local endpoint and does not require an external AI provider key.
- A passing evaluation is a smoke test, not proof of safety. Review failures and model outputs; repeat after changing model weights, system prompts, retrieval, or tools.
- Free chat style is defined separately in `policy.js`: tone can be casual and expressive, but persona identity, truthfulness, and safety remain fixed.
