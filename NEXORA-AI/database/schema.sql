-- NEXORA AI starter schema (SQLite 3)
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS sources (
  id TEXT PRIMARY KEY,
  source_type TEXT NOT NULL CHECK (source_type IN ('official_docs','research','dataset','book','web_article','internal_note','other')),
  title TEXT NOT NULL,
  url TEXT,
  publisher TEXT,
  author TEXT,
  published_at TEXT,
  accessed_at TEXT NOT NULL,
  license_name TEXT,
  license_url TEXT,
  usage_notes TEXT NOT NULL DEFAULT '',
  trust_level TEXT NOT NULL DEFAULT 'unreviewed' CHECK (trust_level IN ('unreviewed','low','medium','high','official')),
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS knowledge_items (
  id TEXT PRIMARY KEY,
  topic TEXT NOT NULL,
  subtopic TEXT,
  title TEXT NOT NULL,
  content TEXT NOT NULL,
  language TEXT NOT NULL DEFAULT 'ru',
  item_type TEXT NOT NULL DEFAULT 'explanation' CHECK (item_type IN ('fact','definition','procedure','example','explanation','warning','faq')),
  confidence REAL NOT NULL DEFAULT 0.5 CHECK (confidence >= 0 AND confidence <= 1),
  review_status TEXT NOT NULL DEFAULT 'pending' CHECK (review_status IN ('pending','reviewed','rejected','outdated')),
  source_id TEXT REFERENCES sources(id) ON DELETE SET NULL,
  source_quote TEXT,
  valid_from TEXT,
  valid_until TEXT,
  tags TEXT NOT NULL DEFAULT '[]', -- JSON array
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_knowledge_topic ON knowledge_items(topic, subtopic);
CREATE INDEX IF NOT EXISTS idx_knowledge_status ON knowledge_items(review_status);
CREATE INDEX IF NOT EXISTS idx_knowledge_language ON knowledge_items(language);

CREATE TABLE IF NOT EXISTS documents (
  id TEXT PRIMARY KEY,
  source_id TEXT NOT NULL REFERENCES sources(id) ON DELETE CASCADE,
  title TEXT NOT NULL,
  language TEXT NOT NULL DEFAULT 'ru',
  raw_text TEXT NOT NULL,
  content_hash TEXT NOT NULL UNIQUE,
  ingestion_status TEXT NOT NULL DEFAULT 'pending' CHECK (ingestion_status IN ('pending','processed','rejected','error')),
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS chunks (
  id TEXT PRIMARY KEY,
  document_id TEXT NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
  chunk_index INTEGER NOT NULL,
  text TEXT NOT NULL,
  token_estimate INTEGER,
  embedding_model TEXT,
  embedding BLOB,
  UNIQUE(document_id, chunk_index)
);

CREATE INDEX IF NOT EXISTS idx_chunks_document ON chunks(document_id, chunk_index);

CREATE TABLE IF NOT EXISTS training_examples (
  id TEXT PRIMARY KEY,
  task_type TEXT NOT NULL,
  language TEXT NOT NULL DEFAULT 'ru',
  instruction TEXT NOT NULL,
  input_text TEXT NOT NULL DEFAULT '',
  ideal_output TEXT NOT NULL,
  source_id TEXT REFERENCES sources(id) ON DELETE SET NULL,
  license_reviewed INTEGER NOT NULL DEFAULT 0 CHECK (license_reviewed IN (0,1)),
  quality_score REAL NOT NULL DEFAULT 0.5 CHECK (quality_score >= 0 AND quality_score <= 1),
  review_status TEXT NOT NULL DEFAULT 'pending' CHECK (review_status IN ('pending','approved','rejected')),
  split TEXT NOT NULL DEFAULT 'unassigned' CHECK (split IN ('unassigned','train','validation','test')),
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_training_review ON training_examples(review_status, split);

CREATE TABLE IF NOT EXISTS ingestion_log (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  source_id TEXT REFERENCES sources(id) ON DELETE SET NULL,
  action TEXT NOT NULL,
  status TEXT NOT NULL,
  details TEXT NOT NULL DEFAULT '',
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Only reviewed knowledge should be exposed to normal RAG retrieval.
CREATE VIEW IF NOT EXISTS approved_knowledge AS
SELECT id, topic, subtopic, title, content, language, item_type, confidence, source_id, tags
FROM knowledge_items
WHERE review_status = 'reviewed';
