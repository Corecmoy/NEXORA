import sys
import unittest
from pathlib import Path

import torch
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from vision_model import ProceduralShapesDataset, ShapeVisionClassifier, ConditionedShapeGenerator, analyze_image, generate_image, parse_prompt


class FirstPartyVisionTests(unittest.TestCase):
    def test_procedural_dataset_is_local_and_well_formed(self):
        condition, image, labels = ProceduralShapesDataset(samples=8)[0]
        self.assertEqual(tuple(condition.shape), (6,))
        self.assertEqual(tuple(image.shape), (3, 64, 64))
        self.assertEqual(tuple(labels.shape), (3,))
        self.assertTrue(torch.isfinite(image).all().item())

    def test_prompt_parser_maps_shape_color_and_position(self):
        condition = parse_prompt("большой красный треугольник справа на синем фоне")
        self.assertEqual(condition[0], 2)
        self.assertEqual(condition[1], 0)
        self.assertEqual(condition[2], 1)
        self.assertEqual(condition[3], 6)
        self.assertEqual(condition[5], 3)

    def test_prompt_parser_rejects_unsupported_objects(self):
        with self.assertRaisesRegex(ValueError, "supports only circles, squares, and triangles"):
            parse_prompt("нарисуй собаку")
    def test_generator_outputs_rgb_image(self):
        generator = ConditionedShapeGenerator()
        image = generate_image(generator, "синий круг слева", device="cpu", output_size=96)
        self.assertIsInstance(image, Image.Image)
        self.assertEqual(image.mode, "RGB")
        self.assertEqual(image.size, (96, 96))

    def test_classifier_returns_limited_shape_analysis(self):
        classifier = ShapeVisionClassifier()
        result = analyze_image(classifier, Image.new("RGB", (80, 60), (30, 120, 200)), "cpu")
        self.assertIn(result["shape"], ("круг", "квадрат", "треугольник"))
        self.assertIn(result["color"], ("красный", "синий", "зелёный", "жёлтый", "фиолетовый", "оранжевый"))
        self.assertEqual(result["scope"], "synthetic geometric shapes only")
        self.assertGreaterEqual(result["shape_confidence"], 0)
        self.assertLessEqual(result["shape_confidence"], 1)


if __name__ == "__main__":
    unittest.main()
