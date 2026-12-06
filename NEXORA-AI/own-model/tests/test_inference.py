import json
import os
import sys
import threading
import tempfile
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from model import BpeTokenizer, ModelConfig, NexoraCore
from serve import load_checkpoint, make_handler
from train import load_text, make_batches


class TrainingPipelineTests(unittest.TestCase):
    def test_jsonl_loader_requires_review_license_privacy_and_consent(self):
        import tempfile
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "corpus.jsonl"
            path.write_text(
                json.dumps({"instruction": "Вопрос", "ideal_output": "Одобрено", "review_status": "reviewed", "license_reviewed": True, "privacy_reviewed": True, "consent_status": "not_required"}) + "\n" +
                json.dumps({"text": "Не брать", "review_status": "rejected", "license_reviewed": True, "privacy_reviewed": True}) + "\n" +
                json.dumps({"text": "Ожидает", "review_status": "pending", "license_reviewed": True, "privacy_reviewed": True}) + "\n" +
                json.dumps({"text": "Нет лицензии", "review_status": "approved", "privacy_reviewed": True}) + "\n" +
                json.dumps({"text": "Отозвано", "review_status": "approved", "license_reviewed": True, "privacy_reviewed": True, "consent_status": "withdrawn"}) + "\n",
                encoding="utf-8",
            )
            result = load_text(path)
            self.assertIn("Одобрено", result)
            self.assertNotIn("Не брать", result)
            self.assertNotIn("Ожидает", result)
            self.assertNotIn("Нет лицензии", result)
            self.assertNotIn("Отозвано", result)

    def test_bpe_checkpoint_round_trip_in_inference_loader(self):
        tokenizer = BpeTokenizer.train("Привет мир NEXORA " * 20, vocab_size=320)
        config = ModelConfig(vocab_size=tokenizer.vocab_size, context_length=16, width=16, layers=1, heads=2, dropout=0)
        model = NexoraCore(config)
        with tempfile.TemporaryDirectory() as directory:
            checkpoint = Path(directory) / "bpe.pt"
            torch.save({
                "format": "nexora-core-v1",
                "model_config": model.config_dict(),
                "tokenizer": tokenizer.metadata(),
                "model_state_dict": model.state_dict(),
            }, checkpoint)
            restored, restored_tokenizer = load_checkpoint(str(checkpoint), "cpu")
            self.assertEqual(restored.config_dict(), model.config_dict())
            sample = "РИН — NEXORA 🌌"
            self.assertEqual(restored_tokenizer.decode(restored_tokenizer.encode(sample)), sample)

    def test_batch_targets_are_shifted_one_token(self):
        tokens = torch.arange(80)
        x, y = make_batches(tokens, batch_size=3, context=8, device="cpu")
        self.assertEqual(tuple(x.shape), (3, 8))
        self.assertTrue(torch.equal(y[:, :-1], x[:, 1:]))
        self.assertTrue(torch.equal(y[:, -1], x[:, -1] + 1))

    def test_checkpoint_round_trip(self):
        import tempfile
        config = ModelConfig(context_length=16, width=32, layers=1, heads=4, dropout=0)
        model = NexoraCore(config)
        with tempfile.TemporaryDirectory() as directory:
            checkpoint = Path(directory) / "nexora.pt"
            torch.save({
                "format": "nexora-core-v1",
                "model_config": model.config_dict(),
                "tokenizer": {"type": "utf8-byte-v1"},
                "model_state_dict": model.state_dict(),
            }, checkpoint)
            restored, tokenizer = load_checkpoint(str(checkpoint), "cpu")
            self.assertEqual(restored.config_dict(), model.config_dict())
            self.assertEqual(tokenizer.decode(tokenizer.encode("NEXORA")), "NEXORA")


class InferenceApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        config = ModelConfig(context_length=32, width=32, layers=1, heads=4, dropout=0)
        cls.model = NexoraCore(config)
        cls.temp_dir = tempfile.TemporaryDirectory()
        cls.checkpoint = Path(cls.temp_dir.name) / "nexora.pt"
        torch.save({
            "format": "nexora-core-v1",
            "model_config": cls.model.config_dict(),
            "tokenizer": {"type": "utf8-byte-v1"},
            "model_state_dict": cls.model.state_dict(),
        }, cls.checkpoint)
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(str(cls.checkpoint), "cpu", "test-secret"))
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base_url = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)
        cls.temp_dir.cleanup()

    def request(self, payload, token="test-secret"):
        request = Request(
            self.base_url + "/v1/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json", "Authorization": f"Bearer {token}"},
            method="POST",
        )
        return urlopen(request, timeout=10)

    def test_health_endpoint(self):
        with urlopen(self.base_url + "/health", timeout=5) as response:
            self.assertEqual(json.loads(response.read())["status"], "ok")

    def test_checkpoint_hot_reload_after_atomic_promotion(self):
        with urlopen(self.base_url + "/health", timeout=5) as response:
            before = json.loads(response.read())["parameters"]
        config = ModelConfig(context_length=32, width=64, layers=1, heads=4, dropout=0)
        replacement = NexoraCore(config)
        next_path = self.checkpoint.with_suffix(".pt.next")
        torch.save({
            "format": "nexora-core-v1",
            "model_config": replacement.config_dict(),
            "tokenizer": {"type": "utf8-byte-v1"},
            "model_state_dict": replacement.state_dict(),
        }, next_path)
        os.replace(next_path, self.checkpoint)
        with urlopen(self.base_url + "/health", timeout=5) as response:
            after = json.loads(response.read())["parameters"]
        self.assertNotEqual(before, after)

    def test_requires_bearer_token(self):
        with self.assertRaises(HTTPError) as error:
            self.request({"messages": [{"role": "user", "content": "Привет"}]}, token="wrong")
        self.assertEqual(error.exception.code, 401)

    def test_rejects_empty_messages(self):
        with self.assertRaises(HTTPError) as error:
            self.request({"messages": []})
        self.assertEqual(error.exception.code, 400)

    def test_chat_completion_shape(self):
        with self.request({"messages": [{"role": "user", "content": "Привет"}], "max_tokens": 2, "temperature": 0}) as response:
            payload = json.loads(response.read())
        self.assertEqual(payload["object"], "chat.completion")
        self.assertEqual(payload["choices"][0]["message"]["role"], "assistant")
        self.assertIsInstance(payload["choices"][0]["message"]["content"], str)


if __name__ == "__main__":
    unittest.main()
