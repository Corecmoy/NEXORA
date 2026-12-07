import hashlib
import json
import sys
import tempfile
import unittest
from unittest.mock import patch

import torch
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from train import DEFAULT_SYSTEM_PROMPT, load_text, main
import import_oasst1
from evaluate import evaluate_loss
from model import ModelConfig, NexoraCore


class TrainingDataGateTests(unittest.TestCase):
    def write_jsonl(self, rows):
        handle = tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".jsonl", delete=False)
        with handle:
            for row in rows:
                handle.write(json.dumps(row, ensure_ascii=False) + "\n")
        self.addCleanup(Path(handle.name).unlink, missing_ok=True)
        return Path(handle.name)

    def test_importer_and_training_share_the_same_system_prefix(self):
        self.assertEqual(import_oasst1.SYSTEM_PREFIX, DEFAULT_SYSTEM_PROMPT)
    def test_only_reviewed_records_are_loaded(self):
        path = self.write_jsonl([
            {"review_status": "approved", "license_reviewed": True, "privacy_reviewed": True, "consent_status": "not_required", "text": "approved sample"},
            {"review_status": "reviewed", "license_reviewed": True, "privacy_reviewed": True, "text": "reviewed sample"},
            {"review_status": "pending", "license_reviewed": True, "privacy_reviewed": True, "text": "pending sample"},
            {"review_status": "rejected", "license_reviewed": True, "privacy_reviewed": True, "text": "rejected sample"},
            {"review_status": "approved", "privacy_reviewed": True, "text": "missing license review"},
            {"review_status": "approved", "license_reviewed": True, "privacy_reviewed": True, "consent_status": "withdrawn", "text": "withdrawn sample"},
            {"review_status": "reviewed", "license_reviewed": True, "privacy_reviewed": True, "title": "knowledge title", "content": "not training data"},
            {"text": "unreviewed sample"},
        ])
        result = load_text(path)
        self.assertIn("approved sample", result)
        self.assertIn("reviewed sample", result)
        self.assertNotIn("pending sample", result)
        self.assertNotIn("rejected sample", result)
        self.assertNotIn("unreviewed sample", result)
        self.assertNotIn("missing license review", result)
        self.assertNotIn("withdrawn sample", result)
        self.assertNotIn("not training data", result)

    def test_instruction_records_keep_user_and_assistant_format(self):
        path = self.write_jsonl([{
            "review_status": "approved",
            "license_reviewed": True,
            "privacy_reviewed": True,
            "consent_status": "not_required",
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

    def test_training_checkpoint_can_resume(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            train_file = root / "train.txt"
            validation_file = root / "validation.txt"
            checkpoint = root / "nexora.pt"
            manifest_file = root / "manifest.json"
            train_file.write_text("Русский текст для проверки обучения. " * 20, encoding="utf-8")
            validation_file.write_text("Отдельная проверочная выборка. " * 12, encoding="utf-8")
            manifest_file.write_text(json.dumps({
                "format": "nexora-corpus-manifest-v1",
                "rights_reviewed": True,
                "source_name": "Test corpus",
                "source_url": "https://example.invalid/test",
                "license": "CC0-1.0",
                "split_counts": {
                    "train": {"sha256": hashlib.sha256(train_file.read_bytes()).hexdigest()},
                    "validation": {"sha256": hashlib.sha256(validation_file.read_bytes()).hexdigest()},
                },
            }), encoding="utf-8")
            common = [
                "--data", str(train_file),
                "--validation-data", str(validation_file),
                "--manifest", str(manifest_file),
                "--out", str(checkpoint),
                "--steps", "1",
                "--batch-size", "1",
                "--context", "16",
                "--width", "16",
                "--layers", "1",
                "--heads", "2",
                "--eval-every", "1",
                "--device", "cpu",
            ]
            with patch("sys.argv", ["train.py", *common]):
                main()
            first = torch.load(checkpoint, map_location="cpu", weights_only=True)
            self.assertEqual(first["training"]["completed_steps"], 1)
            self.assertEqual(first["training"]["objective"], "assistant-only-v1")
            self.assertEqual(first["training"]["system_prompt_version"], "rin-system-v3")
            self.assertEqual(len(first["training"]["corpus_sha256"]), 64)
            self.assertIn("optimizer_state_dict", first)

            with patch("sys.argv", ["train.py", "--data", str(train_file),
                                    "--validation-data", str(validation_file),
                                    "--manifest", str(manifest_file),
                                    "--resume", str(checkpoint), "--out", str(checkpoint),
                                    "--steps", "1", "--batch-size", "1",
                                    "--eval-every", "1", "--device", "cpu"]):
                main()
            second = torch.load(checkpoint, map_location="cpu", weights_only=True)
            self.assertEqual(second["training"]["completed_steps"], 2)
            self.assertEqual(second["training"]["initialization"], "resumed")

    def test_held_out_evaluation_reports_loss_and_perplexity(self):
        torch.manual_seed(7)
        model = NexoraCore(ModelConfig(context_length=16, width=16, layers=1, heads=2, dropout=0.0))
        tokens = torch.randint(0, 259, (80,), dtype=torch.long)
        result = evaluate_loss(model, tokens, "cpu", max_windows=2)
        self.assertEqual(result["windows"], 2)
        self.assertEqual(result["tokens"], 32)
        self.assertGreater(result["loss"], 0)
        self.assertGreaterEqual(result["perplexity"], 1)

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
