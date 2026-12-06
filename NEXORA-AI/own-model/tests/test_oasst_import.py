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

    def test_only_positive_reviewed_russian_messages_pass(self):
        self.assertTrue(import_oasst1.positive({"lang": "ru", "review_result": True, "deleted": False}))
        self.assertFalse(import_oasst1.positive({"lang": "en", "review_result": True, "deleted": False}))
        self.assertFalse(import_oasst1.positive({"lang": "ru", "review_result": False, "deleted": False}))
        self.assertFalse(import_oasst1.positive({"lang": "ru", "review_result": True, "deleted": True}))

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
