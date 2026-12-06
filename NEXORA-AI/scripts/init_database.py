#!/usr/bin/env python3
"""Create the local NEXORA AI SQLite database and import the curated JSONL seed.

Run from the repository root:
    python NEXORA-AI/scripts/init_database.py
Only reviewed records are exposed through the approved_knowledge view.
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "nexora_knowledge.db"
SCHEMA_PATH = ROOT / "database" / "schema.sql"
SEED_PATH = ROOT / "data" / "knowledge_seed.jsonl"


def stable_source_id(source: dict) -> str:
    raw = json.dumps(source, ensure_ascii=False, sort_keys=True)
    return "src-" + hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


def main() -> None:
    if not SCHEMA_PATH.is_file() or not SEED_PATH.is_file():
        raise SystemExit("Missing schema.sql or knowledge_seed.jsonl")

    connection = sqlite3.connect(DB_PATH)
    try:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))

        imported = 0
        with SEED_PATH.open("r", encoding="utf-8") as seed:
            for line_number, line in enumerate(seed, start=1):
                if not line.strip():
                    continue
                try:
                    item = json.loads(line)
                    required = ("id", "topic", "title", "content")
                    if any(not item.get(field) for field in required):
                        raise ValueError("required field is empty")
                    source = item.get("source") or {}
                    source_id = stable_source_id(source) if source else None

                    if source_id:
                        connection.execute(
                            """INSERT OR IGNORE INTO sources
                            (id, source_type, title, url, publisher, author,
                             published_at, accessed_at, license_name, license_url,
                             usage_notes, trust_level)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                            (
                                source_id,
                                "internal_note" if not source.get("url") else "research",
                                source.get("title", "Unspecified source"),
                                source.get("url"),
                                source.get("publisher"),
                                source.get("author"),
                                source.get("published_at"),
                                source.get("accessed_at", "2026-12-06"),
                                source.get("license_name"),
                                source.get("license_url"),
                                source.get("license_notes", ""),
                                "official" if source.get("publisher") == "NEXORA AI project" else "medium",
                            ),
                        )

                    connection.execute(
                        """INSERT OR IGNORE INTO knowledge_items
                        (id, topic, subtopic, title, content, language, item_type,
                         confidence, review_status, source_id, tags)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                        (
                            item["id"], item["topic"], item.get("subtopic"),
                            item["title"], item["content"], item.get("language", "ru"),
                            item.get("item_type", "explanation"),
                            float(item.get("confidence", 0.5)),
                            item.get("review_status", "pending"), source_id,
                            json.dumps(item.get("tags", []), ensure_ascii=False),
                        ),
                    )
                    imported += 1
                except Exception as error:
                    raise SystemExit(f"Invalid seed at line {line_number}: {error}") from error

        connection.commit()
        total = connection.execute("SELECT COUNT(*) FROM knowledge_items").fetchone()[0]
        approved = connection.execute("SELECT COUNT(*) FROM approved_knowledge").fetchone()[0]
        print(f"Database ready: {DB_PATH}")
        print(f"Seed records processed: {imported}; total knowledge items: {total}; approved: {approved}")
    finally:
        connection.close()


if __name__ == "__main__":
    main()
