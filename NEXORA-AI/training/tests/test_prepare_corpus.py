import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from prepare_corpus import assign_group_splits, normalize_document, prepare


class CorpusPreparationTests(unittest.TestCase):
    def test_normalization_is_stable_and_removes_control_characters(self):
        value = normalize_document("Ёлка\r\n\r\n  текст\x00  \n")
        self.assertEqual(value, "Ёлка\n\nтекст")

    def test_group_split_is_deterministic_and_disjoint(self):
        groups = ["author-a", "author-b", "author-c", "author-a", "author-d", "author-e"]
        first = assign_group_splits(groups)
        second = assign_group_splits(list(reversed(groups)))
        self.assertEqual(first, second)
        self.assertEqual(set(first.values()), {"train", "validation", "test"})

    def test_prepare_deduplicates_and_keeps_source_groups_together(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            input_dir = root / "input"
            output_dir = root / "output"
            for author, name, text in [
                ("author-a", "one.txt", "Текст произведения автора А. " * 8),
                ("author-a", "two.txt", "Другой текст автора А. " * 8),
                ("author-b", "one.txt", "Текст произведения автора Б. " * 8),
                ("author-c", "one.txt", "Текст произведения автора В. " * 8),
                ("author-d", "one.txt", "Текст произведения автора Г. " * 8),
                ("author-e", "duplicate.txt", "Текст произведения автора Б. " * 8),
            ]:
                path = input_dir / author / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
            args = SimpleNamespace(
                rights_reviewed=True, input_dir=str(input_dir), output_dir=str(output_dir),
                min_chars=20, validation_percent=20, test_percent=20,
                source_name="Synthetic test corpus", source_url="https://example.invalid/corpus",
                license="CC0-1.0", rights_review_notes="unit test"
            )
            manifest = prepare(args)
            self.assertEqual(manifest["skipped"]["duplicate"], 1)
            assignments = {}
            for document in manifest["documents"]:
                assignments.setdefault(document["group"], set()).add(document["split"])
            self.assertTrue(all(len(splits) == 1 for splits in assignments.values()))
            self.assertTrue((output_dir / "train.txt").is_file())
            self.assertTrue((output_dir / "validation.txt").is_file())
            self.assertTrue((output_dir / "test.txt").is_file())
            saved = json.loads((output_dir / "manifest.json").read_text(encoding="utf-8"))
            self.assertTrue(saved["rights_reviewed"])
            for split in ("train", "validation", "test"):
                actual = hashlib.sha256((output_dir / f"{split}.txt").read_bytes()).hexdigest()
                self.assertEqual(saved["split_counts"][split]["sha256"], actual)

    def test_prepare_refuses_without_rights_confirmation(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            input_dir = root / "input"
            input_dir.mkdir()
            (input_dir / "one.txt").write_text("Long enough text", encoding="utf-8")
            args = SimpleNamespace(
                rights_reviewed=False, input_dir=str(input_dir), output_dir=str(root / "out"),
                min_chars=1, validation_percent=10, test_percent=10,
                source_name="test", source_url="https://example.invalid", license="unknown",
                rights_review_notes=""
            )
            with self.assertRaisesRegex(ValueError, "Rights review is required"):
                prepare(args)


if __name__ == "__main__":
    unittest.main()
