# ImageForge Linux Lab

<badge-placeholder>

**Experimental / Deneysel · v0.1.0 · Linux x86_64**

ImageForge Linux Lab is a small command-line companion to ImageForge. It reuses the project's existing Pillow-based image engine and runs locally. It does not upload images or call a network service.

> **Experimental software:** this tool is an early test build. Validate exported images and reports before relying on them. Keep your originals and make backups. Similarity results are approximate.

## Download

Download `ImageForge-Linux-Lab.tar.gz` from the [latest GitHub Release](https://github.com/eerrgin/ImageForge/releases/latest). Extract it and run:

```bash
tar -xzf ImageForge-Linux-Lab.tar.gz
chmod +x imageforge-linux-lab
./imageforge-linux-lab --help
```

The archive contains a self-contained Linux x86_64 executable and this guide. It is built on Ubuntu 22.04; newer mainstream x86_64 distributions are the target. Other CPU architectures are not included yet.

## Commands

### 1. Metadata and GPS audit

```bash
./imageforge-linux-lab audit ~/Pictures -r -o privacy-audit.json
```

Creates a JSON report and lists images with GPS metadata. It reads files without modifying them.

### 2. Clean export

```bash
./imageforge-linux-lab clean ~/Pictures -r -o ~/ImageForge-Export
```

Re-encodes supported images into a separate folder, applying EXIF orientation and omitting source metadata. Originals are not changed. Optional controls:

```bash
./imageforge-linux-lab clean ./photos --max-edge 2400 --format JPEG --quality 90
```

### 3. Visual similarity scan

```bash
./imageforge-linux-lab similar ~/Pictures -r --distance 5
```

Uses the existing 64-bit difference-hash comparison. This finds visually similar images, not guaranteed byte-identical duplicates. A larger distance is more permissive.

## Supported formats

JPEG, PNG, WebP, BMP, TIFF and GIF (GIF is exported as a still PNG by the shared clean-export engine).

## Run from source

Python 3.11+ and Pillow are required:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-desktop.txt
python linux_lab.py --help
```

## Limitations

- First experimental release targets Linux x86_64 only.
- No GPU processing, cloud processing, or automatic deletion.
- Metadata removal is performed by re-encoding; output format conversion may affect animation, transparency, or image quality.
- Similarity scanning is heuristic and can produce false positives or miss related images.
- Keep original files until you have checked the exports.

**ImageForge — Your images. Your device. Your control.**
