import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from train import load_text


class TrainingDataGateTests(unittest.TestCase):
    def write_jsonl(self, rows):
        handle = tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".jsonl", delete=False)
        with handle:
            for row in rows:
                handle.write(json.dumps(row, ensure_ascii=False) + "\n")
        self.addCleanup(Path(handle.name).unlink, missing_ok=True)
        return Path(handle.name)

    def test_only_reviewed_records_are_loaded(self):
        path = self.write_jsonl([
            {"review_status": "approved", "text": "approved sample"},
            {"review_status": "reviewed", "text": "reviewed sample"},
            {"review_status": "pending", "text": "pending sample"},
            {"review_status": "rejected", "text": "rejected sample"},
            {"text": "unreviewed sample"},
        ])
        result = load_text(path)
        self.assertIn("approved sample", result)
        self.assertIn("reviewed sample", result)
        self.assertNotIn("pending sample", result)
        self.assertNotIn("rejected sample", result)
        self.assertNotIn("unreviewed sample", result)

    def test_instruction_records_keep_user_and_assistant_format(self):
        path = self.write_jsonl([{
            "review_status": "approved",
            "instruction": "Объясни внимание",
            "ideal_output": "Механизм взвешивания контекста."
        }])
        result = load_text(path)
        self.assertIn("Пользователь: Объясни внимание", result)
        self.assertIn("РИН: Механизм взвешивания контекста.", result)

    def test_plain_text_corpus_is_supported(self):
        handle = tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".txt", delete=False)
        with handle:
            handle.write("Лицензированный учебный текст.")
        path = Path(handle.name)
        self.addCleanup(path.unlink, missing_ok=True)
        self.assertEqual(load_text(path), "Лицензированный учебный текст.")

    def test_invalid_jsonl_reports_line_number(self):
        handle = tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".jsonl", delete=False)
        with handle:
            handle.write("{broken}\n")
        path = Path(handle.name)
        self.addCleanup(path.unlink, missing_ok=True)
        with self.assertRaisesRegex(ValueError, "line 1"):
            load_text(path)


if __name__ == "__main__":
    unittest.main()
