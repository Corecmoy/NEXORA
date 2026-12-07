import sys
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from model import BpeTokenizer, ByteTokenizer, ModelConfig, NexoraCore, tokenizer_from_metadata


class OwnModelTests(unittest.TestCase):
    def test_byte_tokenizer_round_trip_multilingual(self):
        tokenizer = ByteTokenizer()
        text = "РИН — NEXORA 🌌"
        ids = tokenizer.encode(text)
        self.assertEqual(tokenizer.decode(ids), text)
        self.assertEqual(ids[0], tokenizer.bos_id)
        self.assertEqual(ids[-1], tokenizer.eos_id)

    def test_bpe_tokenizer_round_trip_and_checkpoint_metadata(self):
        corpus = ("Привет, мир! NEXORA — собственная модель. " * 20)
        tokenizer = BpeTokenizer.train(corpus, vocab_size=400, min_frequency=2)
        text = "РИН отвечает по-русски — NEXORA 🌌"
        ids = tokenizer.encode(text)
        self.assertEqual(tokenizer.decode(ids), text)
        self.assertLess(len(ids), len(ByteTokenizer().encode(text)))
        restored = tokenizer_from_metadata(tokenizer.metadata())
        self.assertEqual(restored.encode(text), ids)
        self.assertEqual(restored.decode(ids), text)
        self.assertEqual(restored.vocab_size, tokenizer.vocab_size)

    def test_forward_and_loss(self):
        config = ModelConfig(context_length=16, width=32, layers=2, heads=4, dropout=0)
        model = NexoraCore(config)
        tokens = torch.randint(0, config.vocab_size, (2, 12))
        logits, loss = model(tokens, tokens)
        self.assertEqual(tuple(logits.shape), (2, 12, config.vocab_size))
        self.assertTrue(torch.isfinite(loss).item())

    def test_generation(self):
        config = ModelConfig(context_length=16, width=32, layers=1, heads=4, dropout=0)
        model = NexoraCore(config)
        result = model.generate(torch.tensor([[256, 82, 73, 78]]), max_new_tokens=3, temperature=0)
        self.assertGreaterEqual(result.shape[1], 5)
        self.assertLessEqual(result.shape[1], 7)

    def test_config_rejects_bad_head_dimensions(self):
        with self.assertRaises(ValueError):
            ModelConfig(width=30, heads=4).validate()


if __name__ == "__main__":
    unittest.main()
