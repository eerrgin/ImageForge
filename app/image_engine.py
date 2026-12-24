"""Local image inspection, privacy cleanup, resizing and duplicate detection."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable

from PIL import Image, ExifTags, ImageOps

SUPPORTED = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff"}
GPS_TAG = next((key for key, name in ExifTags.TAGS.items() if name == "GPSInfo"), None)


def _safe_exif(image: Image.Image) -> dict:
    result = {}
    try:
        exif = image.getexif()
        for key, value in exif.items():
            name = ExifTags.TAGS.get(key, str(key))
            if name == "GPSInfo":
                result["GPS location"] = "Present"
            elif name in {"Make", "Model", "DateTime", "DateTimeOriginal", "Software", "Artist", "Copyright"}:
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
            "file": file.name, "path": str(file),
            "format": source.format or file.suffix.lstrip(".").upper(),
            "width": image.width, "height": image.height, "mode": image.mode,
            "bytes": file.stat().st_size, "metadata": metadata,
            "gps": "GPS location" in metadata,
        }


def _perceptual_hash(image: Image.Image) -> int:
    sample = ImageOps.grayscale(image).resize((9, 8), Image.Resampling.LANCZOS)
    pixels = list(sample.getdata())
    value = 0
    for y in range(8):
        for x in range(8):
            value = (value << 1) | int(pixels[y * 9 + x] > pixels[y * 9 + x + 1])
    return value


def find_visual_duplicates(paths: Iterable[str | Path], distance: int = 5) -> list[tuple[str, str]]:
    """Find visually similar images using a 64-bit difference hash."""
    hashes = []
    for path in paths:
        try:
            with Image.open(path) as image:
                hashes.append((str(path), _perceptual_hash(image.copy())))
        except Exception:
            continue
    pairs = []
    for index, (left, left_hash) in enumerate(hashes):
        for right, right_hash in hashes[index + 1:]:
            if (left_hash ^ right_hash).bit_count() <= distance:
                pairs.append((Path(left).name, Path(right).name))
    return pairs


def clean_image(source_path: str | Path, output_dir: str | Path,
                max_edge: int = 0, output_format: str = "ORIGINAL",
                quality: int = 92) -> Path:
    """Re-encode pixels without carrying source EXIF, GPS or other metadata."""
    source_path = Path(source_path)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    with Image.open(source_path) as opened:
        image = ImageOps.exif_transpose(opened).copy()
        # PIL may retain source metadata in Image.info after copying.
        # Clear it explicitly before encoding the new output.
        image.info.clear()
        if max_edge > 0 and max(image.size) > max_edge:
            image.thumbnail((max_edge, max_edge), Image.Resampling.LANCZOS)
        fmt = output_format.upper()
        if fmt == "ORIGINAL":
            fmt = (opened.format or source_path.suffix.lstrip(".")).upper()
        if fmt == "JPG":
            fmt = "JPEG"
        extensions = {"JPEG": ".jpg", "PNG": ".png", "WEBP": ".webp", "BMP": ".bmp", "TIFF": ".tiff"}
        if fmt not in extensions:
            fmt = "PNG"
        if fmt == "JPEG" and image.mode not in ("RGB", "L"):
            image = image.convert("RGB")
        target = output_dir / (source_path.stem + "_clean" + extensions[fmt])
        options = {"quality": max(40, min(100, int(quality)))} if fmt in {"JPEG", "WEBP"} else {}
        image.save(target, format=fmt, **options)
    return target


def audit_batch(paths: Iterable[str | Path], output_file: str | Path | None = None) -> dict:
    records = []
    for path in paths:
        try:
            records.append(inspect_image(path))
        except Exception as error:
            records.append({"file": Path(path).name, "error": str(error)})
    report = {"tool": "ImageForge", "images": records,
              "gps_files": [r["file"] for r in records if r.get("gps")]}
    if output_file:
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report
