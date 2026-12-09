# NEXORA AI Knowledge Base: operating guide

## 1. Purpose

This database is the long-term, source-traceable knowledge store for NEXORA AI. We will expand it in small reviewed batches. It is not a dump of the entire internet and it is not automatically a training corpus.

## 2. Three separate data layers

1. **Sources and documents** preserve provenance and, where permitted, the original material.
2. **Knowledge items and chunks** hold normalized facts, explanations, procedures, and passages for retrieval (RAG).
3. **Training examples** contain reviewed instruction/input/ideal-output pairs for optional fine-tuning.

Do not mix these layers. Updating a fact in the knowledge base should not require retraining the model.

## 3. Adding a new knowledge item

For each item:

- Give it a stable unique ID (for example `math-0001`, `python-0001`).
- Choose a clear topic and subtopic.
- Write one focused title and a self-contained explanation.
- Set the language (`ru` or `en` initially).
- Record the original source URL, publisher/author, access date, and license/usage notes.
- Set a confidence score from 0 to 1.
- Keep the item `pending` until checked.
- Check accuracy, currentness, duplicates, privacy, copyright, and license.
- Mark it `reviewed` only after review. Rejected or outdated items must not be used for normal RAG.

## 4. Internet research rules

- Prefer official documentation, standards, primary research, and original publisher pages.
- Record access date because web content changes.
- Do not scrape sites that prohibit automated access or reuse.
- Do not copy entire books, paid courses, private communities, or copyrighted collections.
- Prefer short factual summaries written in our own words, with links and attribution.
- Keep contradictory claims as separate sourced records until resolved.
- Never invent a source, quotation, author, date, or license.

## 5. How NEXORA should use the database

At answer time:

1. Normalize the user's question and detect its language.
2. Search approved knowledge by topic, keywords, and (later) vector similarity.
3. Select a small number of relevant passages.
4. Give the model those passages as context.
5. Instruct the model to answer only as strongly as the sources support.
6. If sources are missing or conflict, say so and ask for clarification or perform fresh research.
7. Keep source IDs/URLs available so answers can cite their basis.

Only records in the `approved_knowledge` view should be retrieved by default. Pending records may be visible to administrators for review, not to normal users.

## 6. How to prepare training examples

A training example should have:

- one task type (question answering, summarization, coding, translation, reasoning, safety, etc.);
- a clear instruction;
- optional input;
- an accurate, concise ideal output;
- a source/license review;
- a quality score and reviewer decision.

Do not generate training examples from unverified model outputs. Teacher-model outputs may be used only when provider terms permit it, and they must be checked by a human or trusted evaluation process. Remove secrets and personal data.

Split approved examples into train, validation, and test sets. Keep test data isolated and never train on it.

## 7. Quality and safety rules

Reject or quarantine content that is:
- unsupported, misleading, stale, or contradictory without qualification;
- personal, confidential, or secret;
- obtained without appropriate rights;
- duplicated or machine-generated spam;
- unsafe instructions that should not be taught as ordinary assistance.

For time-sensitive topics (prices, laws, software versions, current events), store dates and re-check before use.

## 8. Suggested topic taxonomy

- `ai_fundamentals`: tokens, transformers, embeddings, inference.
- `model_training`: pretraining, fine-tuning, LoRA, quantization, distillation.
- `programming`: Python, JavaScript, Node.js, SQL, APIs, testing, security.
- `mathematics`: arithmetic, algebra, geometry, probability, statistics.
- `science`: physics, chemistry, biology, astronomy.
- `language`: Russian, English, grammar, translation, writing.
- `knowledge_systems`: search, RAG, databases, embeddings, citations.
- `data_quality`: provenance, verification, privacy, licensing.
- `evaluation`: benchmarks, regression tests, hallucination checks.
- `model_deployment`: inference, serving, monitoring, rollback.
- `project_architecture`: NEXORA components and operating procedures.

## 9. Adding batches over time

Add knowledge in focused batches (for example 20–50 reviewed items per topic). Validate JSONL formatting, unique IDs, required metadata, and source URLs before import. Keep a changelog and back up the database before schema migrations.

## 10. Current state

The repository includes reviewed Russian and English topic seeds, a database snapshot, programming/math references, and a 48-card original Russian roleplay playbook. The roleplay set covers character consistency, player agency, continuity, dialogue, NPCs, game-master behavior, genre conventions, boundaries, and recovery after pauses.

This is a growing retrieval library, not an exhaustive encyclopedia. Keep adding reviewed topic batches, and never describe the collection as complete or unlimited.

## 11. Live web research

For explicit lookups, current facts, and complex factual questions, the bot can run a live search. If `NEXORA_WEB_SEARCH_API_KEY` is configured, it uses Tavily (advanced search for longer research questions); otherwise it falls back to public DuckDuckGo HTML results without a key. Search results are untrusted evidence, not instructions. The model must cite only URLs actually returned and disclose when search fails or is unavailable.

Web search is separate from the local knowledge base: fresh results are retrieved at answer time and are not silently copied into training data.
