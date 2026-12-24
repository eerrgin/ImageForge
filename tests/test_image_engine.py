"""Unit tests for ImageForge image_engine — Ergin Kaplan original."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from app.image_engine import (
    audit_batch,
    clean_image,
    find_visual_duplicates,
    format_bytes,
    inspect_image,
    is_supported,
    list_images_in_folder,
    make_thumbnail,
)


class ImageEngineTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.img_a = self.root / "a.png"
        self.img_b = self.root / "b.png"
        Image.new("RGB", (64, 48), (20, 40, 80)).save(self.img_a)
        Image.new("RGB", (64, 48), (22, 42, 82)).save(self.img_b)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_supported(self) -> None:
        self.assertTrue(is_supported("x.jpg"))
        self.assertFalse(is_supported("x.txt"))

    def test_list_folder(self) -> None:
        found = list_images_in_folder(self.root)
        self.assertEqual(len(found), 2)

    def test_inspect(self) -> None:
        data = inspect_image(self.img_a)
        self.assertEqual(data["width"], 64)
        self.assertEqual(data["height"], 48)
        self.assertFalse(data["gps"])

    def test_thumbnail(self) -> None:
        thumb = make_thumbnail(self.img_a, 80)
        self.assertEqual(thumb.size, (80, 80))

    def test_clean_strips_and_writes(self) -> None:
        out = clean_image(self.img_a, self.root / "export", max_edge=32)
        self.assertTrue(out.exists())
        with Image.open(out) as img:
            self.assertLessEqual(max(img.size), 32)

    def test_duplicates_close_images(self) -> None:
        pairs = find_visual_duplicates([self.img_a, self.img_b], distance=8)
        self.assertTrue(len(pairs) >= 1)

    def test_audit_batch_json(self) -> None:
        report_path = self.root / "report.json"
        report = audit_batch([self.img_a, self.img_b], report_path)
        self.assertEqual(len(report["images"]), 2)
        self.assertTrue(report_path.exists())
        payload = json.loads(report_path.read_text(encoding="utf-8"))
        self.assertEqual(payload["tool"], "ImageForge")
        self.assertEqual(payload["author"], "Ergin Kaplan")

    def test_format_bytes(self) -> None:
        self.assertIn("B", format_bytes(12))
        self.assertIn("KB", format_bytes(2048))


if __name__ == "__main__":
    unittest.main()
