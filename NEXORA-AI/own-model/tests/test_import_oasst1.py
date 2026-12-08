import importlib.util
from pathlib import Path
import sys
import unittest


# import_oasst1.py loads sibling modules from its own directory. The test imports
# it by file path, so add that directory explicitly to reproduce normal script use.
OWN_MODEL_DIR = Path(__file__).resolve().parents[1]
if str(OWN_MODEL_DIR) not in sys.path:
    sys.path.insert(0, str(OWN_MODEL_DIR))


MODULE_PATH = Path(__file__).resolve().parents[1] / "import_oasst1.py"
SPEC = importlib.util.spec_from_file_location("nexora_import_oasst1", MODULE_PATH)
IMPORTER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(IMPORTER)


class RussianInstructionCuratorTests(unittest.TestCase):
    def row(self, prompt, answer):
        return {"messages": [
            {"role": "user", "content": prompt},
            {"role": "assistant", "content": answer},
        ]}

    def test_accepts_russian_two_turn_example(self):
        item = IMPORTER.curate_ru_instruction_row(self.row(
            "Объясни, как работает обычный домашний маршрутизатор и зачем он нужен.",
            "Маршрутизатор соединяет устройства в локальную сеть и направляет пакеты данных между ними. Он помогает компьютеру, телефону и другим устройствам обмениваться информацией и выходить в интернет через провайдера."
        ))
        self.assertIsNotNone(item)
        self.assertEqual(len(item["key"]), 64)

    def test_rejects_non_russian_example(self):
        self.assertIsNone(IMPORTER.curate_ru_instruction_row(self.row(
            "Explain how a home router works and why people need one.",
            "A router connects devices to a local network and forwards data packets between them. It allows computers and phones to communicate and access the internet through a provider."
        )))

    def test_rejects_short_or_malformed_examples(self):
        self.assertIsNone(IMPORTER.curate_ru_instruction_row(self.row("Привет", "Привет!")))
        self.assertIsNone(IMPORTER.curate_ru_instruction_row({"messages": []}))

    def test_split_is_deterministic(self):
        key = "a" * 64
        self.assertEqual(IMPORTER.split_for(key), IMPORTER.split_for(key))


if __name__ == "__main__":
    unittest.main()
