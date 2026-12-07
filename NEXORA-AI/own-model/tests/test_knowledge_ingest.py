import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from knowledge_ingest import build_knowledge_corpus


def card(**overrides):
    row = {
        "id": "test-api", "language": "ru", "concept": "API", "domain": "software",
        "definition": "API — интерфейс обмена данными между программами.",
        "why_it_matters": "Он позволяет компонентам взаимодействовать по согласованным правилам.",
        "example": "Бот отправляет запрос серверу и получает ответ.",
        "review_status": "approved", "license_reviewed": True, "privacy_reviewed": True,
        "consent_status": "not_required", "source": "first-party-test",
        "source_revision": "test-v1", "source_license": "CC0-1.0",
    }
    row.update(overrides)
    return row


class KnowledgeIngestTests(unittest.TestCase):
    def test_builds_grounded_sft_and_retrieval_index(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "cards.jsonl"
            sft = root / "sft.jsonl"
            index = root / "index.jsonl"
            source.write_text(json.dumps(card(), ensure_ascii=False) + "\n", encoding="utf-8")
            stats = build_knowledge_corpus(source, sft, index)
            rows = [json.loads(line) for line in sft.read_text(encoding="utf-8").splitlines()]
            docs = [json.loads(line) for line in index.read_text(encoding="utf-8").splitlines()]
            self.assertEqual(stats["cards"], 1)
            self.assertEqual(len(rows), 4)
            self.assertEqual(len(docs), 1)
            self.assertTrue(all(row["split"] == "train" and row["review_status"] == "approved" for row in rows))
            self.assertIn("API — интерфейс", rows[0]["text"])

    def test_rejects_unreviewed_content(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "cards.jsonl"
            source.write_text(json.dumps(card(review_status="pending"), ensure_ascii=False) + "\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                build_knowledge_corpus(source, root / "sft.jsonl", root / "index.jsonl")

    def test_rejects_possible_secrets_and_personal_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "cards.jsonl"
            source.write_text(json.dumps(card(example="Contact admin@example.com"), ensure_ascii=False) + "\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                build_knowledge_corpus(source, root / "sft.jsonl", root / "index.jsonl")

    def test_rejects_duplicate_card_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "cards.jsonl"
            source.write_text("\n".join(json.dumps(card(), ensure_ascii=False) for _ in range(2)) + "\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                build_knowledge_corpus(source, root / "sft.jsonl", root / "index.jsonl")


if __name__ == "__main__":
    unittest.main()
