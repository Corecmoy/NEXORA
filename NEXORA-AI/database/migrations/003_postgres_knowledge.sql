-- PostgreSQL migration for the live NEXORA database (Neon).
-- Knowledge and training data are kept separate from private chat memory.
-- Raw rin_chat_memory rows are NEVER copied into training data automatically.

CREATE TABLE IF NOT EXISTS nexora_sources (
  id TEXT PRIMARY KEY,
  source_type TEXT NOT NULL CHECK (source_type IN ('official_docs','research','dataset','book','web_article','internal_note','other')),
  title TEXT NOT NULL,
  url TEXT,
  publisher TEXT,
  author TEXT,
  published_at TIMESTAMPTZ,
  accessed_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  license_name TEXT,
  license_url TEXT,
  usage_notes TEXT NOT NULL DEFAULT '',
  trust_level TEXT NOT NULL DEFAULT 'unreviewed' CHECK (trust_level IN ('unreviewed','low','medium','high','official')),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS nexora_knowledge_items (
  id TEXT PRIMARY KEY,
  topic TEXT NOT NULL,
  subtopic TEXT,
  title TEXT NOT NULL,
  content TEXT NOT NULL,
  language TEXT NOT NULL DEFAULT 'ru',
  item_type TEXT NOT NULL DEFAULT 'explanation' CHECK (item_type IN ('fact','definition','procedure','example','explanation','warning','faq')),
  confidence DOUBLE PRECISION NOT NULL DEFAULT 0.5 CHECK (confidence BETWEEN 0 AND 1),
  review_status TEXT NOT NULL DEFAULT 'pending' CHECK (review_status IN ('pending','reviewed','rejected','outdated')),
  source_id TEXT REFERENCES nexora_sources(id) ON DELETE SET NULL,
  source_quote TEXT,
  valid_from TIMESTAMPTZ,
  valid_until TIMESTAMPTZ,
  tags JSONB NOT NULL DEFAULT '[]'::jsonb CHECK (jsonb_typeof(tags) = 'array'),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS nexora_knowledge_topic_idx ON nexora_knowledge_items(topic, subtopic);
CREATE INDEX IF NOT EXISTS nexora_knowledge_review_idx ON nexora_knowledge_items(review_status, language);

CREATE OR REPLACE VIEW nexora_approved_knowledge AS
SELECT id, topic, subtopic, title, content, language, item_type, confidence, source_id, tags
FROM nexora_knowledge_items
WHERE review_status = 'reviewed'
  AND (valid_from IS NULL OR valid_from <= NOW())
  AND (valid_until IS NULL OR valid_until > NOW());

CREATE TABLE IF NOT EXISTS nexora_documents (
  id TEXT PRIMARY KEY,
  source_id TEXT NOT NULL REFERENCES nexora_sources(id) ON DELETE CASCADE,
  title TEXT NOT NULL,
  language TEXT NOT NULL DEFAULT 'ru',
  raw_text TEXT NOT NULL,
  content_hash TEXT NOT NULL UNIQUE,
  ingestion_status TEXT NOT NULL DEFAULT 'pending' CHECK (ingestion_status IN ('pending','processed','rejected','error')),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE TABLE IF NOT EXISTS nexora_chunks (
  id TEXT PRIMARY KEY,
  document_id TEXT NOT NULL REFERENCES nexora_documents(id) ON DELETE CASCADE,
  chunk_index INTEGER NOT NULL,
  content TEXT NOT NULL,
  token_estimate INTEGER,
  embedding_model TEXT,
  embedding BYTEA,
  UNIQUE(document_id, chunk_index)
);
CREATE INDEX IF NOT EXISTS nexora_chunks_document_idx ON nexora_chunks(document_id, chunk_index);

CREATE TABLE IF NOT EXISTS nexora_training_examples (
  id TEXT PRIMARY KEY,
  task_type TEXT NOT NULL,
  language TEXT NOT NULL DEFAULT 'ru',
  instruction TEXT NOT NULL,
  input_text TEXT NOT NULL DEFAULT '',
  ideal_output TEXT NOT NULL,
  source_id TEXT REFERENCES nexora_sources(id) ON DELETE SET NULL,
  license_reviewed BOOLEAN NOT NULL DEFAULT FALSE,
  consent_status TEXT NOT NULL DEFAULT 'not_required' CHECK (consent_status IN ('not_required','granted','withdrawn','rejected')),
  privacy_reviewed BOOLEAN NOT NULL DEFAULT FALSE,
  quality_score DOUBLE PRECISION NOT NULL DEFAULT 0.5 CHECK (quality_score BETWEEN 0 AND 1),
  review_status TEXT NOT NULL DEFAULT 'pending' CHECK (review_status IN ('pending','approved','rejected')),
  split TEXT NOT NULL DEFAULT 'unassigned' CHECK (split IN ('unassigned','train','validation','test')),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS nexora_training_approval_idx
  ON nexora_training_examples(review_status, license_reviewed, privacy_reviewed, split);

CREATE OR REPLACE VIEW nexora_approved_training_examples AS
SELECT id, task_type, language, instruction, input_text, ideal_output, source_id, split
FROM nexora_training_examples
WHERE review_status = 'approved'
  AND license_reviewed = TRUE
  AND privacy_reviewed = TRUE
  AND consent_status IN ('not_required','granted')
  AND split IN ('train','validation','test');

-- Learning from user conversations is opt-in, minimized, and separately reviewed.
CREATE TABLE IF NOT EXISTS nexora_conversation_sample_permissions (
  sample_id TEXT PRIMARY KEY,
  consent_status TEXT NOT NULL CHECK (consent_status IN ('not_requested','granted','withdrawn','rejected')),
  consent_recorded_at TIMESTAMPTZ,
  permitted_purposes JSONB NOT NULL DEFAULT '[]'::jsonb CHECK (jsonb_typeof(permitted_purposes) = 'array'),
  source_category TEXT NOT NULL CHECK (source_category IN ('user_submitted','synthetic','public_permitted')),
  age_eligibility_checked BOOLEAN NOT NULL DEFAULT FALSE,
  third_party_rights_checked BOOLEAN NOT NULL DEFAULT FALSE,
  redaction_status TEXT NOT NULL DEFAULT 'not_checked' CHECK (redaction_status IN ('not_checked','redacted','rejected')),
  reviewer_status TEXT NOT NULL DEFAULT 'pending' CHECK (reviewer_status IN ('pending','approved','rejected')),
  retention_until TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE TABLE IF NOT EXISTS nexora_conversation_learning_examples (
  id TEXT PRIMARY KEY,
  sample_id TEXT NOT NULL UNIQUE REFERENCES nexora_conversation_sample_permissions(sample_id) ON DELETE CASCADE,
  skill_label TEXT NOT NULL,
  abstract_pattern TEXT NOT NULL,
  minimized_example TEXT NOT NULL DEFAULT '',
  language TEXT NOT NULL DEFAULT 'ru',
  quality_score DOUBLE PRECISION NOT NULL DEFAULT 0.5 CHECK (quality_score BETWEEN 0 AND 1),
  approved_for_rag BOOLEAN NOT NULL DEFAULT FALSE,
  approved_for_training BOOLEAN NOT NULL DEFAULT FALSE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS nexora_conversation_permissions_idx
  ON nexora_conversation_sample_permissions(consent_status, redaction_status, reviewer_status);
CREATE INDEX IF NOT EXISTS nexora_conversation_examples_training_idx
  ON nexora_conversation_learning_examples(approved_for_training, skill_label);

CREATE OR REPLACE VIEW nexora_approved_conversation_training_examples AS
SELECT e.id, e.skill_label, e.abstract_pattern, e.minimized_example, e.language, e.quality_score
FROM nexora_conversation_learning_examples e
JOIN nexora_conversation_sample_permissions p ON p.sample_id = e.sample_id
WHERE p.consent_status = 'granted'
  AND p.redaction_status = 'redacted'
  AND p.reviewer_status = 'approved'
  AND p.age_eligibility_checked = TRUE
  AND p.third_party_rights_checked = TRUE
  AND e.approved_for_training = TRUE
  AND p.permitted_purposes @> '["training"]'::jsonb
  AND (p.retention_until IS NULL OR p.retention_until > NOW());
