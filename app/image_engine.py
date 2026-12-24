"""
ImageForge image engine — original work by Ergin Kaplan (2026).

Local-only inspection, gallery helpers, privacy cleanup, perceptual
duplicate detection. No network calls. MIT License.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable

from PIL import Image, ExifTags, ImageOps

SUPPORTED = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff", ".gif"}
GPS_TAG = next((key for key, name in ExifTags.TAGS.items() if name == "GPSInfo"), None)

ORIENTATION_TAG = next(
    (key for key, name in ExifTags.TAGS.items() if name == "Orientation"), None
)


def is_supported(path: str | Path) -> bool:
    return Path(path).suffix.lower() in SUPPORTED


def list_images_in_folder(folder: str | Path, recursive: bool = False) -> list[Path]:
    root = Path(folder)
    if not root.is_dir():
        return []
    pattern_iter = root.rglob("*") if recursive else root.glob("*")
    files = [p for p in pattern_iter if p.is_file() and is_supported(p)]
    files.sort(key=lambda p: p.name.lower())
    return files


def _safe_exif(image: Image.Image) -> dict:
    result: dict = {}
    try:
        exif = image.getexif()
        for key, value in exif.items():
            name = ExifTags.TAGS.get(key, str(key))
            if name == "GPSInfo" or (GPS_TAG and key == GPS_TAG):
                result["GPS location"] = "Present"
            elif name in {
                "Make",
                "Model",
                "DateTime",
                "DateTimeOriginal",
                "Software",
                "Artist",
                "Copyright",
                "LensModel",
                "FocalLength",
                "ISOSpeedRatings",
                "FNumber",
                "ExposureTime",
            }:
                result[name] = str(value)[:160]
        if GPS_TAG and GPS_TAG in exif:
            result["GPS location"] = "Present"
    except Exception:
        result["EXIF"] = "Could not be read"
    return result


def inspect_image(path: str | Path) -> dict:
    file = Path(path)
    with Image.open(file) as source:
        image = ImageOps.exif_transpose(source)
        metadata = _safe_exif(source)
        return {
            "file": file.name,
            "path": str(file.resolve()),
            "format": source.format or file.suffix.lstrip(".").upper(),
            "width": image.width,
            "height": image.height,
            "mode": image.mode,
            "bytes": file.stat().st_size,
            "metadata": metadata,
            "gps": "GPS location" in metadata,
        }


def load_display_image(path: str | Path, max_edge: int = 0) -> Image.Image:
    """Load image with EXIF orientation applied, optionally capped for UI."""
    with Image.open(path) as source:
        image = ImageOps.exif_transpose(source).convert("RGBA")
        if max_edge > 0 and max(image.size) > max_edge:
            image.thumbnail((max_edge, max_edge), Image.Resampling.LANCZOS)
        return image.copy()


def make_thumbnail(path: str | Path, size: int = 160) -> Image.Image:
    with Image.open(path) as source:
        image = ImageOps.exif_transpose(source).convert("RGBA")
        image.thumbnail((size, size), Image.Resampling.LANCZOS)
        canvas = Image.new("RGBA", (size, size), (28, 32, 40, 255))
        offset = ((size - image.width) // 2, (size - image.height) // 2)
        canvas.paste(image, offset, image if image.mode == "RGBA" else None)
        return canvas


def _perceptual_hash(image: Image.Image) -> int:
    sample = ImageOps.grayscale(image).resize((9, 8), Image.Resampling.LANCZOS)
    if hasattr(sample, "get_flattened_data"):
        pixels = list(sample.get_flattened_data())
    else:
        pixels = list(sample.getdata())
    value = 0
    for y in range(8):
        for x in range(8):
            value = (value << 1) | int(pixels[y * 9 + x] > pixels[y * 9 + x + 1])
    return value


def find_visual_duplicates(
    paths: Iterable[str | Path], distance: int = 5
) -> list[tuple[str, str]]:
    """Find visually similar images using a 64-bit difference hash."""
    hashes: list[tuple[str, int]] = []
    for path in paths:
        try:
            with Image.open(path) as image:
                hashes.append((str(path), _perceptual_hash(image.copy())))
        except Exception:
            continue
    pairs: list[tuple[str, str]] = []
    for index, (left, left_hash) in enumerate(hashes):
        for right, right_hash in hashes[index + 1 :]:
            if (left_hash ^ right_hash).bit_count() <= distance:
                pairs.append((Path(left).name, Path(right).name))
    return pairs


def clean_image(
    source_path: str | Path,
    output_dir: str | Path,
    max_edge: int = 0,
    output_format: str = "ORIGINAL",
    quality: int = 92,
) -> Path:
    """Re-encode pixels without carrying source EXIF, GPS or other metadata."""
    source_path = Path(source_path)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    with Image.open(source_path) as opened:
        image = ImageOps.exif_transpose(opened).copy()
        image.info.clear()
        if max_edge > 0 and max(image.size) > max_edge:
            image.thumbnail((max_edge, max_edge), Image.Resampling.LANCZOS)
        fmt = output_format.upper()
        if fmt == "ORIGINAL":
            fmt = (opened.format or source_path.suffix.lstrip(".")).upper()
        if fmt == "JPG":
            fmt = "JPEG"
        if fmt == "GIF":
            fmt = "PNG"
        extensions = {
            "JPEG": ".jpg",
            "PNG": ".png",
            "WEBP": ".webp",
            "BMP": ".bmp",
            "TIFF": ".tiff",
        }
        if fmt not in extensions:
            fmt = "PNG"
        if fmt == "JPEG" and image.mode not in ("RGB", "L"):
            image = image.convert("RGB")
        target = output_dir / (source_path.stem + "_clean" + extensions[fmt])
        options = (
            {"quality": max(40, min(100, int(quality)))}
            if fmt in {"JPEG", "WEBP"}
            else {}
        )
        image.save(target, format=fmt, **options)
    return target


def audit_batch(
    paths: Iterable[str | Path], output_file: str | Path | None = None
) -> dict:
    records = []
    for path in paths:
        try:
            records.append(inspect_image(path))
        except Exception as error:
            records.append({"file": Path(path).name, "error": str(error)})
    report = {
        "tool": "ImageForge",
        "author": "Ergin Kaplan",
        "images": records,
        "gps_files": [r["file"] for r in records if r.get("gps")],
    }
    if output_file:
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(
            json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    return report


def format_bytes(num: int) -> str:
    value = float(num)
    for unit in ("B", "KB", "MB", "GB"):
        if value < 1024 or unit == "GB":
            return f"{value:.1f} {unit}" if unit != "B" else f"{int(value)} B"
        value /= 1024
    return f"{num} B"
