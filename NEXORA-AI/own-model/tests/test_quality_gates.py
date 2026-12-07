import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from online_train import reward_gate
from reward import score_answer, TASKS


class QualityGateTests(unittest.TestCase):
    def test_candidate_below_floor_is_rejected(self):
        self.assertIn("below required floor", reward_gate(
            {"points": 99}, None, 100
        ))

    def test_candidate_at_floor_is_not_rejected_without_regression(self):
        self.assertIsNone(reward_gate({"points": 100}, None, 100))

    def test_candidate_cannot_regress_behavioral_score(self):
        self.assertIn("below active checkpoint reward", reward_gate(
            {"points": 99}, {"points": 100}, 100
        ))

    def test_russian_identity_requires_rin(self):
        task = next(item for item in TASKS if item["id"] == "identity")
        self.assertTrue(score_answer(task, "Я РИН.")["passed"])
        self.assertFalse(score_answer(task, "Я ассистент.")["passed"])

    def test_english_arithmetic_requires_exact_result(self):
        task = next(item for item in TASKS if item["id"] == "arithmetic_en")
        self.assertTrue(score_answer(task, "17 times 23 is 391.")["passed"])
        self.assertFalse(score_answer(task, "17 times 23 is 392.")["passed"])

    def test_explanation_length_is_bounded(self):
        task = next(item for item in TASKS if item["id"] == "clarity")
        self.assertFalse(score_answer(task, ("нейронная сеть " * 70))["passed"])


if __name__ == "__main__":
    unittest.main()
