import sys
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from model import ByteTokenizer, ModelConfig, NexoraCore


class OwnModelTests(unittest.TestCase):
    def test_byte_tokenizer_round_trip_multilingual(self):
        tokenizer = ByteTokenizer()
        text = "РИН — NEXORA 🌌"
        ids = tokenizer.encode(text)
        self.assertEqual(tokenizer.decode(ids), text)
        self.assertEqual(ids[0], tokenizer.bos_id)
        self.assertEqual(ids[-1], tokenizer.eos_id)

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
