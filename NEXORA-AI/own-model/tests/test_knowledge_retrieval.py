import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from serve import retrieve_knowledge, load_knowledge_index


class KnowledgeRetrievalTests(unittest.TestCase):
    def setUp(self):
        self.rows = [
            {"id": "api-ru", "language": "ru", "domain": "Разработка ПО", "concept": "API",
             "text": "API — интерфейс обмена данными между программами.", "review_status": "approved"},
            {"id": "token-en", "language": "en", "domain": "Language models", "concept": "token",
             "text": "A token is a unit of text processed by a language model.", "review_status": "approved"},
        ]

    def test_retrieves_relevant_russian_fact(self):
        result = retrieve_knowledge([{"role": "user", "content": "Объясни API простыми словами"}], self.rows)
        self.assertIsNotNone(result)
        self.assertEqual(result["id"], "api-ru")
        self.assertIn("обмен", result["text"])

    def test_retrieves_relevant_english_fact(self):
        result = retrieve_knowledge([{"role": "user", "content": "What is a token in language models?"}], self.rows)
        self.assertIsNotNone(result)
        self.assertEqual(result["id"], "token-en")

    def test_does_not_mix_languages(self):
        result = retrieve_knowledge([{"role": "user", "content": "Explain what a token is"}], self.rows)
        self.assertEqual(result["id"], "token-en")

    def test_ignores_irrelevant_short_or_unreviewed_content(self):
        self.assertIsNone(retrieve_knowledge([{"role": "user", "content": "Привет"}], self.rows))
        unreviewed = [dict(self.rows[0], review_status="pending")]
        self.assertIsNone(retrieve_knowledge([{"role": "user", "content": "Объясни API простыми словами"}], unreviewed))

    def test_loads_only_approved_records(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "index.jsonl"
            path.write_text(
                '{"id":"ok","language":"ru","text":"approved","review_status":"approved"}\\n'
                '{"id":"bad","language":"ru","text":"unreviewed","review_status":"pending"}\\n',
                encoding="utf-8",
            )
            rows = load_knowledge_index(path)
            self.assertEqual([row["id"] for row in rows], ["ok"])


if __name__ == "__main__":
    unittest.main()
