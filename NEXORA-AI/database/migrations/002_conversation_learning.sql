-- Privacy-first conversation learning tables (SQLite 3).
-- Store minimized/redacted examples only; do not store raw private chat logs here.
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS conversation_sample_permissions (
  sample_id TEXT PRIMARY KEY,
  consent_status TEXT NOT NULL CHECK (consent_status IN ('not_requested','granted','withdrawn','rejected')),
  consent_recorded_at TEXT,
  permitted_purposes TEXT NOT NULL DEFAULT '[]', -- JSON array: quality_review, rag, training
  source_category TEXT NOT NULL CHECK (source_category IN ('user_submitted','synthetic','public_permitted')),
  age_eligibility_checked INTEGER NOT NULL DEFAULT 0 CHECK (age_eligibility_checked IN (0,1)),
  third_party_rights_checked INTEGER NOT NULL DEFAULT 0 CHECK (third_party_rights_checked IN (0,1)),
  redaction_status TEXT NOT NULL DEFAULT 'not_checked' CHECK (redaction_status IN ('not_checked','redacted','rejected')),
  reviewer_status TEXT NOT NULL DEFAULT 'pending' CHECK (reviewer_status IN ('pending','approved','rejected')),
  retention_until TEXT,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS conversation_learning_examples (
  id TEXT PRIMARY KEY,
  sample_id TEXT NOT NULL UNIQUE REFERENCES conversation_sample_permissions(sample_id) ON DELETE CASCADE,
  skill_label TEXT NOT NULL,
  abstract_pattern TEXT NOT NULL,
  minimized_example TEXT NOT NULL DEFAULT '',
  language TEXT NOT NULL DEFAULT 'ru',
  quality_score REAL NOT NULL DEFAULT 0.5 CHECK (quality_score >= 0 AND quality_score <= 1),
  approved_for_rag INTEGER NOT NULL DEFAULT 0 CHECK (approved_for_rag IN (0,1)),
  approved_for_training INTEGER NOT NULL DEFAULT 0 CHECK (approved_for_training IN (0,1)),
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_conversation_permissions_review
  ON conversation_sample_permissions(consent_status, redaction_status, reviewer_status);

CREATE INDEX IF NOT EXISTS idx_conversation_examples_training
  ON conversation_learning_examples(approved_for_training, skill_label);

-- Safe default: only explicitly granted, purpose-matched, redacted, reviewed samples.
CREATE VIEW IF NOT EXISTS approved_conversation_training_examples AS
SELECT e.id, e.skill_label, e.abstract_pattern, e.minimized_example, e.language, e.quality_score
FROM conversation_learning_examples e
JOIN conversation_sample_permissions p ON p.sample_id = e.sample_id
WHERE p.consent_status = 'granted'
  AND p.redaction_status = 'redacted'
  AND p.reviewer_status = 'approved'
  AND p.age_eligibility_checked = 1
  AND p.third_party_rights_checked = 1
  AND e.approved_for_training = 1
  AND instr(p.permitted_purposes, '"training"') > 0;
