import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT.parent / "data"

class ReviewedKnowledgeSeedTests(unittest.TestCase):
    def test_seed_records_are_reviewed_and_traceable(self):
        files = [
            "knowledge_seed.jsonl",
            "knowledge_seed_ru.jsonl",
            "programming_math_seed.jsonl",
            "programming_math_seed_en.jsonl",
            "knowledge_expansion_ru.jsonl",
            "knowledge_expansion_en.jsonl",
        ]
        ids = set()
        languages = set()
        for filename in files:
            path = DATA / filename
            self.assertTrue(path.is_file(), filename)
            rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
            self.assertGreater(len(rows), 0, filename)
            for row in rows:
                self.assertEqual(row.get("review_status"), "reviewed", row.get("id"))
                self.assertIn(row.get("language"), {"ru", "en"})
                self.assertTrue(row.get("title", "").strip())
                self.assertTrue(row.get("content", "").strip())
                source = row.get("source") or {}
                self.assertTrue(str(source.get("url") or "").startswith("https://") or source.get("publisher") == "NEXORA AI project")
                self.assertNotIn(row.get("id"), ids, row.get("id"))
                ids.add(row.get("id"))
                languages.add(row["language"])
        self.assertEqual(languages, {"ru", "en"})
        self.assertGreaterEqual(len(ids), 80)

if __name__ == "__main__":
    unittest.main()
