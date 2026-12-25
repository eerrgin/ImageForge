"""ImageForge Linux Lab — experimental local image privacy CLI.

Uses the shared ImageForge image engine. All processing stays on this machine.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from app.image_engine import (
    audit_batch,
    clean_image,
    find_visual_duplicates,
    list_images_in_folder,
)

VERSION = "0.1.0-experimental"


def collect(target: Path, recursive: bool) -> list[Path]:
    if target.is_file():
        return [target] if target.suffix.lower() in {
            ".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff", ".gif"
        } else []
    return list_images_in_folder(target, recursive=recursive)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="imageforge-linux-lab",
        description="Experimental, offline image privacy tools for Linux.",
        epilog="EXPERIMENTAL: review output files before deleting or sharing originals.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {VERSION}")
    sub = parser.add_subparsers(dest="command", required=True)

    audit = sub.add_parser("audit", help="inspect image metadata and flag GPS tags")
    audit.add_argument("input", type=Path, help="image file or folder")
    audit.add_argument("-o", "--output", type=Path, default=Path("imageforge-audit.json"))
    audit.add_argument("-r", "--recursive", action="store_true")

    clean = sub.add_parser("clean", help="re-encode images without embedded metadata")
    clean.add_argument("input", type=Path, help="image file or folder")
    clean.add_argument("-o", "--output-dir", type=Path, default=Path("ImageForge-Export"))
    clean.add_argument("--max-edge", type=int, default=0, help="optional maximum image edge; 0 keeps dimensions")
    clean.add_argument("--format", choices=("ORIGINAL", "JPEG", "PNG", "WEBP"), default="ORIGINAL")
    clean.add_argument("--quality", type=int, default=92)
    clean.add_argument("-r", "--recursive", action="store_true")

    similar = sub.add_parser("similar", help="find visually similar images with perceptual hashes")
    similar.add_argument("input", type=Path, help="image file or folder")
    similar.add_argument("--distance", type=int, default=5, help="maximum 64-bit hash distance (0-64)")
    similar.add_argument("-r", "--recursive", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.input.exists():
        parser.error(f"input does not exist: {args.input}")

    if args.command == "audit":
        files = collect(args.input, args.recursive)
        if not files:
            parser.error("no supported images found")
        report = audit_batch(files, args.output)
        gps = report["gps_files"]
        errors = [item for item in report["images"] if "error" in item]
        print(f"Scanned: {len(files)} | GPS-tagged: {len(gps)} | Errors: {len(errors)}")
        print(f"Report: {args.output.resolve()}")
        for name in gps:
            print(f"  [GPS] {name}")
        return 1 if errors else 0

    if args.command == "clean":
        if args.max_edge < 0 or not 40 <= args.quality <= 100:
            parser.error("--max-edge must be >= 0 and --quality must be 40..100")
        files = collect(args.input, args.recursive)
        if not files:
            parser.error("no supported images found")
        args.output_dir.mkdir(parents=True, exist_ok=True)
        failed = 0
        for source in files:
            try:
                result = clean_image(source, args.output_dir, args.max_edge, args.format, args.quality)
                print(f"OK  {source.name} -> {result.name}")
            except Exception as exc:
                failed += 1
                print(f"ERR {source.name}: {exc}", file=sys.stderr)
        print(f"Exported: {len(files) - failed}/{len(files)} | Folder: {args.output_dir.resolve()}")
        return 1 if failed else 0

    if args.command == "similar":
        if not 0 <= args.distance <= 64:
            parser.error("--distance must be 0..64")
        files = collect(args.input, args.recursive)
        if len(files) < 2:
            parser.error("at least two supported images are required")
        pairs = find_visual_duplicates(files, distance=args.distance)
        print(f"Compared: {len(files)} | Similar pairs: {len(pairs)}")
        for left, right in pairs:
            print(f"  {left}  <->  {right}")
        if not pairs:
            print("No pairs found at this threshold.")
        print("Note: perceptual similarity is approximate, not proof of identical files.")
        return 0

    parser.error("unknown command")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
