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
from model import BpeTokenizer, ByteTokenizer, ModelConfig, NexoraCore
from vision_model import ConditionedShapeGenerator, ShapeVisionClassifier, parse_prompt
from serve import load_checkpoint, make_handler, build_prompt_ids, format_structured_output
from train import load_text, make_batches, encode_examples, make_valid_starts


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

    def test_prompt_builder_preserves_instructions_and_latest_turn_within_context(self):
        tokenizer = BpeTokenizer.train("Ты РИН правило NEXORA запрос " * 20, vocab_size=320)
        messages = [
            {"role": "system", "content": "Ты РИН. " + "соблюдай правило " * 100},
            {"role": "user", "content": "старый вопрос " * 30},
            {"role": "assistant", "content": "старый ответ " * 30},
            {"role": "user", "content": "лишний текст " * 30 + "LAST-QUERY"},
        ]
        ids = build_prompt_ids(tokenizer, messages, context_length=192)
        decoded = tokenizer.decode(ids)
        self.assertLessEqual(len(ids), 192)
        self.assertIn("Ты РИН", decoded)
        self.assertIn("лишний текст", decoded)
        self.assertIn("LAST-QUERY", decoded)
        self.assertNotIn("�", decoded)

    def test_code_mode_wraps_fenced_source_in_telegram_json_contract(self):
        raw = "```python\nprint('hello')\n```"
        payload = json.loads(format_structured_output(raw, "code"))
        self.assertEqual(payload["mode"], "code")
        self.assertEqual(payload["language"], "python")
        self.assertEqual(payload["code"], "print('hello')")
        self.assertEqual(payload["filename"], "nexora-output")

    def test_structured_file_keeps_requested_filename(self):
        messages = [{"role": "user", "content": "Создай файл main.py"}]
        payload = json.loads(format_structured_output("```python\nprint(1)\n```", "code", messages))
        self.assertEqual(payload["filename"], "main")
    def test_requested_extension_guides_file_language(self):
        messages = [{"role": "user", "content": "Создай файл style.css"}]
        payload = json.loads(format_structured_output("body { color: red; }", "file", messages))
        self.assertEqual(payload["filename"], "style")
        self.assertEqual(payload["language"], "css")
    def test_chat_mode_keeps_plain_text_unchanged(self):
        self.assertEqual(format_structured_output("Обычный ответ", "chat"), "Обычный ответ")

    def test_code_mode_does_not_create_file_from_plain_prose(self):
        self.assertEqual(format_structured_output("Это просто объяснение.", "code"), "Это просто объяснение.")

    def test_file_mode_can_wrap_plain_text(self):
        payload = json.loads(format_structured_output("Короткая заметка.", "file"))
        self.assertEqual(payload["language"], "text")
        self.assertEqual(payload["code"], "Короткая заметка.")
    def test_assistant_only_objective_masks_prompt_tokens(self):
        tokenizer = ByteTokenizer()
        tokens, mask = encode_examples(tokenizer, [("PROMPT", "ANSWER")])
        prompt_length = len(tokenizer.encode("PROMPT", add_bos=True, add_eos=False))
        start = prompt_length - 4
        starts = make_valid_starts(mask, context=4)
        self.assertIn(start, starts.tolist())
        x, y = make_batches(tokens, batch_size=1, context=4, device="cpu",
                            loss_mask=mask, valid_starts=torch.tensor([start]))
        self.assertEqual(x.shape, (1, 4))
        self.assertTrue(torch.all(y[0, :3] == -100))
        self.assertNotEqual(int(y[0, 3]), -100)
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


class VisionApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp_dir = tempfile.TemporaryDirectory()
        root = Path(cls.temp_dir.name)
        config = ModelConfig(context_length=32, width=16, layers=1, heads=2, dropout=0)
        text_model = NexoraCore(config)
        cls.text_checkpoint = root / "text.pt"
        torch.save({
            "format": "nexora-core-v1",
            "model_config": text_model.config_dict(),
            "tokenizer": {"type": "utf8-byte-v1"},
            "model_state_dict": text_model.state_dict(),
        }, cls.text_checkpoint)
        generator = ConditionedShapeGenerator()
        classifier = ShapeVisionClassifier()
        cls.vision_checkpoint = root / "vision.pt"
        torch.save({
            "format": "nexora-vision-v1",
            "generator_state_dict": generator.state_dict(),
            "classifier_state_dict": classifier.state_dict(),
            "metrics": {"test": True},
        }, cls.vision_checkpoint)
        cls.server = ThreadingHTTPServer(
            ("127.0.0.1", 0),
            make_handler(str(cls.text_checkpoint), "cpu", "text-secret",
                         str(cls.vision_checkpoint), "vision-secret"),
        )
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base_url = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)
        cls.temp_dir.cleanup()

    def post(self, path, payload, token="vision-secret"):
        request = Request(
            self.base_url + path,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json", "Authorization": f"Bearer {token}"},
            method="POST",
        )
        return urlopen(request, timeout=15)

    def test_vision_prompt_parser_handles_languages_and_rejects_unsupported_subjects(self):
        shape, color, background, x, y, size = parse_prompt("blue square on yellow background, left, small")
        self.assertEqual((shape, color, background, x, size), (1, 1, 3, 1, 1))
        shape, color, background, *_ = parse_prompt("красный треугольник на синем фоне")
        self.assertEqual((shape, color, background), (2, 0, 1))
        with self.assertRaisesRegex(ValueError, "supports only"):
            parse_prompt("a photorealistic cat in a forest")

    def test_vision_health_is_reported(self):
        with urlopen(self.base_url + "/health", timeout=5) as response:
            payload = json.loads(response.read())
        self.assertTrue(payload["vision"]["available"])

    def test_rejects_non_geometric_image_prompts_with_clear_error(self):
        with self.assertRaises(HTTPError) as error:
            self.post("/v1/images/generations", {"prompt": "photorealistic cat in a forest"})
        self.assertEqual(error.exception.code, 400)
        payload = json.loads(error.exception.read())
        self.assertIn("supports only", payload["message"])

    def test_first_party_image_generation_endpoint(self):
        with self.post("/v1/images/generations", {"prompt": "синий круг на жёлтом фоне"}) as response:
            payload = json.loads(response.read())
        image_bytes = __import__("base64").b64decode(payload["data"][0]["b64_json"])
        self.assertTrue(image_bytes.startswith(b"\x89PNG\r\n\x1a\n"))
        self.assertEqual(payload["model"], "nexora-vision-lite")

    def test_first_party_vision_chat_endpoint(self):
        import base64
        with self.post("/v1/images/generations", {"prompt": "красный квадрат"}) as response:
            generated = json.loads(response.read())["data"][0]["b64_json"]
        payload = {
            "messages": [{
                "role": "user",
                "content": [
                    {"type": "image_url", "image_url": {"url": "data:image/png;base64," + generated}},
                    {"type": "text", "text": "Что изображено?"},
                ],
            }],
        }
        with self.post("/v1/chat/completions", payload) as response:
            result = json.loads(response.read())
        self.assertEqual(result["model"], "nexora-vision-lite")
        self.assertIn("геометрическую форму", result["choices"][0]["message"]["content"])


if __name__ == "__main__":
    unittest.main()
