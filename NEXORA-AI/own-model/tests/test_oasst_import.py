import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import import_oasst1


class OASSTImporterTests(unittest.TestCase):
    def test_contact_details_are_redacted(self):
        value = import_oasst1.clean("Пиши на test@example.org или +7 999 123-45-67 https://example.org")
        self.assertNotIn("test@example.org", value)
        self.assertNotIn("+7 999 123-45-67", value)
        self.assertNotIn("https://example.org", value)
        self.assertIn("[email removed]", value)
        self.assertIn("[phone removed]", value)
        self.assertIn("[link removed]", value)

    def test_only_positive_reviewed_russian_and_english_messages_pass(self):
        self.assertTrue(import_oasst1.positive({"lang": "ru", "review_result": True, "deleted": False}))
        self.assertTrue(import_oasst1.positive({"lang": "en", "review_result": True, "deleted": False}))
        self.assertFalse(import_oasst1.positive({"lang": "fr", "review_result": True, "deleted": False}))
        self.assertFalse(import_oasst1.positive({"lang": "ru", "review_result": False, "deleted": False}))
        self.assertFalse(import_oasst1.positive({"lang": "ru", "review_result": True, "deleted": True}))

    def test_cc0_supplement_accepts_russian_and_english_pairs_with_cc0_license(self):
        row = {
            "lang": "ru",
            "license": "CC0-1.0",
            "messages": [
                {"role": "user", "content": "Объясни, что такое цикл."},
                {"role": "assistant", "content": "Цикл повторяет набор действий."},
            ],
        }
        curated = import_oasst1.curate_cc0_row(row, "train")
        self.assertIsNotNone(curated)
        self.assertEqual(curated["source_license"], "CC0-1.0")
        self.assertEqual(curated["split"], "train")
        english = {
            "lang": "en",
            "license": "CC0-1.0",
            "messages": [
                {"role": "user", "content": "Explain what a loop does in a simple program."},
                {"role": "assistant", "content": "A loop repeats a set of instructions while a condition is true or for each item in a collection."},
            ],
        }
        english_curated = import_oasst1.curate_cc0_row(english, "train")
        self.assertIsNotNone(english_curated)
        self.assertEqual(english_curated["language"], "en")
        self.assertIn("You are RIN", english_curated["text"])
        row["license"] = "CC-BY-NC-SA-4.0"
        self.assertIsNone(import_oasst1.curate_cc0_row(row, "train"))

    def test_conversation_split_is_deterministic(self):
        self.assertEqual(import_oasst1.split_for("tree-123"), import_oasst1.split_for("tree-123"))
        self.assertIn(import_oasst1.split_for("tree-123"), {"train", "validation", "test"})

    def test_atomic_jsonl_writes_valid_rows(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "train.jsonl"
            import_oasst1.atomic_jsonl(path, [{"text": "Привет"}])
            self.assertEqual(path.read_text(encoding="utf-8").strip(), '{"text": "Привет"}')


if __name__ == "__main__":
    unittest.main()
