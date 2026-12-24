"""Regression tests for the local image engine."""
import tempfile
import unittest
from pathlib import Path

from PIL import Image
from app.image_engine import clean_image, find_visual_duplicates, inspect_image, audit_batch


class ImageEngineTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.image = self.root / "sample.png"
        Image.new("RGB", (120, 80), (20, 80, 140)).save(self.image)

    def tearDown(self):
        self.temp.cleanup()

    def test_inspection_reports_dimensions(self):
        result = inspect_image(self.image)
        self.assertEqual((result["width"], result["height"]), (120, 80))
        self.assertEqual(result["format"], "PNG")

    def test_clean_export_resizes_and_preserves_original(self):
        output = clean_image(self.image, self.root / "out", max_edge=40)
        with Image.open(output) as cleaned:
            self.assertEqual(max(cleaned.size), 40)
        self.assertTrue(self.image.exists())
        self.assertIn("_clean", output.name)

    def test_visual_duplicate_detection(self):
        copy = self.root / "copy.png"
        Image.new("RGB", (120, 80), (20, 80, 140)).save(copy)
        self.assertEqual(len(find_visual_duplicates([self.image, copy])), 1)

    def test_batch_audit_writes_json(self):
        report_path = self.root / "report.json"
        report = audit_batch([self.image], report_path)
        self.assertEqual(len(report["images"]), 1)
        self.assertTrue(report_path.exists())


if __name__ == "__main__":
    unittest.main()
