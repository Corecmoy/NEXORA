import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import online_train
from model import ModelConfig, NexoraCore, ByteTokenizer


class OnlineTrainerTests(unittest.TestCase):
    def test_unchanged_reviewed_corpus_does_not_consume_cpu(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            paths = [root / name for name in ("train.jsonl", "validation.jsonl", "test.jsonl")]
            for path in paths:
                path.write_text('{"text":"approved sample","review_status":"approved","license_reviewed":true,"privacy_reviewed":true}\\n', encoding="utf-8")
            args = SimpleNamespace(
                train=str(paths[0]), validation=str(paths[1]), test=str(paths[2]),
                active=str(root / "active.pt"), candidate=str(root / "candidate.pt"),
            )
            previous_digest = "".join(online_train.digest(path) for path in paths)
            result = online_train.run_cycle(args, previous_digest)
            self.assertEqual(result, previous_digest)
            self.assertFalse(Path(args.candidate).exists())

    def test_candidate_uses_validation_gate_and_keeps_test_report(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            train = root / "train.jsonl"
            validation = root / "validation.jsonl"
            test = root / "test.jsonl"
            row = {
                "text": "Пользователь: привет, расскажи коротко о погоде.\nРИН: Привет! Я могу помочь с вопросами.",
                "review_status": "approved",
                "license_reviewed": True,
                "privacy_reviewed": True,
                "consent_status": "not_required",
            }
            for path in (train, validation, test):
                path.write_text("\n".join(json.dumps(row, ensure_ascii=False) for _ in range(8)) + "\n", encoding="utf-8")

            config = ModelConfig(context_length=8, width=8, layers=1, heads=2)
            model = NexoraCore(config)
            active = root / "active.pt"
            torch.save({
                "format": "nexora-core-v1",
                "model_config": model.config_dict(),
                "tokenizer": ByteTokenizer().metadata(),
                "model_state_dict": model.state_dict(),
                "training": {"completed_steps": 0},
            }, active)

            args = SimpleNamespace(
                train=str(train), validation=str(validation), test=str(test),
                active=str(active), candidate=str(root / "candidate.pt"),
                steps=1, batch_size=1, context=8, tokenizer_vocab_size=320,
                lr=1e-4,
                width=8, layers=1, heads=2,
                device="cpu", threads=1, max_windows=2, max_loss_regression=100.0,
                allow_initial=False, max_initial_test_loss=100.0,
            )
            result = online_train.run_cycle(args, None)
            self.assertTrue(result)
            self.assertTrue(active.is_file())
            self.assertTrue(active.with_suffix(".test-evaluation.json").is_file())


if __name__ == "__main__":
    unittest.main()
