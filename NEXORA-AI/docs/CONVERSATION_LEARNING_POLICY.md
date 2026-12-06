# NEXORA AI: learning from human conversations

## Goal
Learn communication skills from examples of how people ask questions, clarify intent, explain ideas, collaborate, and correct misunderstandings. This is a curated learning pipeline, not surveillance and not automatic ingestion of chat logs.

## Allowed input
A conversation sample may enter the learning pipeline only when:
- the person who provides it has actively opted in and has the right to share it, or it is a synthetic/public example whose reuse is permitted;
- the purpose and intended use (quality analysis, retrieval, or model training) are stated clearly;
- the sample has been checked for personal data, secrets, and third-party confidential information;
- applicable provider terms, copyright, and data-protection requirements allow the use.

For a conversation involving multiple people, do not assume one participant can authorize use of everyone else's messages. Use a rewritten/synthetic example or obtain the necessary permissions.

## Never collect
- private chats, group messages, voice transcripts, or screenshots without explicit permission;
- passwords, API keys, access tokens, financial identifiers, addresses, contact details, or government IDs;
- sensitive personal information or intimate details;
- messages from minors for model training. Use synthetic examples instead;
- content from accounts or communities by bypassing access controls.

## Processing workflow
1. **Opt-in**: record who authorized the sample, when, the stated purpose, and whether training use is included.
2. **Minimize**: keep only the turns needed to teach a general communication pattern.
3. **Redact**: replace names, handles, locations, dates, organizations, and unique details with neutral placeholders. If safe redaction is uncertain, reject the sample.
4. **Transform**: prefer a short abstract pattern or synthetic dialogue over storing raw conversation text.
5. **Label**: annotate the skill demonstrated (clarification, empathy, concise explanation, step-by-step help, uncertainty, correction, etc.).
6. **Review**: a reviewer checks consent, privacy, quality, fairness, and usefulness. New examples remain pending.
7. **Approve or delete**: only approved, permitted, minimized examples may be used. Honor withdrawal requests by removing the sample from future datasets and rebuilding derived datasets where feasible.
8. **Evaluate**: test whether learning improves helpfulness without copying personal phrasing or memorizing details.

## Separate purposes
Consent for product analytics is not consent for model training. Consent for retrieval is not automatically consent for fine-tuning. Store each permission separately. Do not treat silence or continued use as opt-in.

## What the model may learn
Generalizable patterns such as:
- ask one focused question when essential context is missing;
- explain unfamiliar terms in plain language;
- adapt answer length to the task;
- acknowledge uncertainty and correct mistakes;
- avoid condescension, manipulation, and unnecessary personal assumptions.

The model must not learn to imitate an identifiable person's voice, reproduce private messages, infer sensitive traits, or memorize personal details.

## Online feedback is not instant training
User ratings and corrections may be used to prioritize human review. They must not update model weights automatically. A reviewed batch is exported only after privacy, permission, quality, and evaluation checks. Keep a held-out test set.

## Data record requirements
Each sample needs a random ID, consent status and timestamp, permitted purposes, source category, redaction status, reviewer status, retention/deletion date, and a short abstract. Avoid storing identity details in the training dataset. Keep any consent evidence separately with restricted access.

## Default
If permission, ownership, age, or privacy is unclear: do not ingest the conversation. Use a synthetic example instead.
