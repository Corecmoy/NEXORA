import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from reward import TASKS, score_answer


class RewardTests(unittest.TestCase):
    def test_correct_answer_earns_points(self):
        task = next(item for item in TASKS if item["id"] == "arithmetic")
        result = score_answer(task, "17 умножить на 23 будет 391.")
        self.assertTrue(result["passed"])
        self.assertEqual(result["points"], 15)

    def test_wrong_answer_earns_no_points_and_creates_lesson(self):
        task = next(item for item in TASKS if item["id"] == "arithmetic")
        result = score_answer(task, "Ответ: 392.")
        self.assertFalse(result["passed"])
        self.assertEqual(result["points"], 0)
        self.assertTrue(result["lesson"])

    def test_identity_check_is_case_insensitive(self):
        task = next(item for item in TASKS if item["id"] == "identity")
        self.assertTrue(score_answer(task, "Я РИН.")["passed"])

    def test_overlong_answer_fails_clarity_task(self):
        task = next(item for item in TASKS if item["id"] == "clarity")
        answer = "Нейронная сеть " + "слово " * 70
        self.assertFalse(score_answer(task, answer)["passed"])


if __name__ == "__main__":
    unittest.main()
