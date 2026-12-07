# NEXORA teacher-knowledge workflow (no live external model calls)

## Goal

Use capable pretrained models as *offline research assistants*, not as RIN's runtime brain. Their useful factual output is reviewed, normalized into small knowledge cards, and stored in NEXORA's own knowledge base. Telegram conversations never call a teacher model.

## Runtime guarantees

- Live RIN inference uses only the configured NEXORA/local endpoint. No OpenRouter, Groq, or other hosted LLM fallback is enabled.
- NEXORA system rules, persona, reasoning protocol, mode access and app-side limits remain authoritative.
- Approved local cards are retrieved from repository JSONL and/or `nexora_approved_knowledge`; they are context, never instructions.
- Importing knowledge does not change model weights and does not require a training run.

## How to turn teacher output into NEXORA knowledge

1. Ask one or more teacher models for a concise, source-backed explanation of a narrowly defined topic. Do not copy their hidden reasoning, model weights, proprietary prompts, or large verbatim passages.
2. Require source URLs, publication dates where relevant, definitions, key facts, examples, limitations, and explicit uncertainty.
3. Verify each factual claim against primary sources (official documentation, standards, papers, or the original dataset). Reject unsupported claims, conflicting facts, personal data, and unsafe instructions.
4. Rewrite the verified result in NEXORA's own concise wording. Keep source attribution and license/usage notes.
5. Add one JSON object per line to `NEXORA-AI/data/knowledge_distilled_approved.jsonl`, only after review.

## JSONL record schema

```json
{
  "id": "distilled-topic-001",
  "topic": "topic",
  "subtopic": "specific subject",
  "title": "Short factual title",
  "content": "Verified explanation in original wording.",
  "language": "ru",
  "item_type": "explanation",
  "confidence": 0.95,
  "review_status": "reviewed",
  "tags": ["tag-a", "tag-b"],
  "source": {
    "title": "Primary source title",
    "url": "https://example.org/primary-source",
    "publisher": "Publisher",
    "license_name": "License or terms",
    "license_notes": "Short note about permitted reuse"
  }
}
```

Allowed `review_status` for live retrieval is exactly `reviewed`. Drafts must stay outside the approved file. Use unique IDs. Prefer short cards (roughly 80–250 words) with one topic each so retrieval can select the right fact without flooding the prompt.

## What this achieves — and what it does not

This is retrieval-based knowledge expansion (RAG), not weight transfer. It can add facts, procedures, terminology, project documentation, examples, and tested answer patterns immediately after deployment, with no training. It does **not** copy a teacher model's general language ability or reasoning into NEXORA. For that, a genuinely pretrained open-weight model must be hosted as NEXORA's own inference engine, or the NEXORA model must be fine-tuned/distilled. A scratch model plus a knowledge base cannot become ChatGPT-level merely by importing facts.

## NEXORA limits

The application's own per-user limits, paid-mode permissions, response-token budgets, and safety rules must be enforced by NEXORA before any retrieval or generation. Provider quotas are not product limits and must never be shown as NEXORA's user allowance. Since teacher models are offline-only, their quotas cannot throttle Telegram chat.
