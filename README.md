# ImageForge

**Private, offline image inspection and cleanup for Windows and Android.**  
**Windows ve Android için gizlilik odaklı, çevrimdışı görsel inceleme ve temizleme.**

ImageForge is an original, local-first image utility. It helps people understand what image files reveal, find visually similar files, and export cleaner copies without uploading photos to a server.

ImageForge özgün ve cihaz öncelikli bir görsel aracıdır. Fotoğrafların hangi bilgileri taşıdığını anlamaya, birbirine benzeyen görselleri bulmaya ve fotoğrafları herhangi bir sunucuya yüklemeden temiz kopyalar oluşturmaya yardımcı olur.

## What makes it different / Öne çıkan özellikler

- **Privacy Radar / Gizlilik Taraması:** checks common EXIF fields and flags images that contain GPS-location metadata.
- **Metadata-free export / Metadata temizleme:** re-encodes selected images and removes embedded EXIF and GPS data from the exported copy.
- **Visual duplicate finder / Görsel benzerlik bulucu:** uses a 64-bit difference hash to identify visually similar images, even when file names differ.
- **Batch workflow / Toplu işlem:** inspect and clean multiple images in one operation.
- **Smart resize / Akıllı boyutlandırma:** optionally limits the longest image edge while preserving aspect ratio.
- **Local-first / Cihaz içinde çalışma:** image processing is performed on the device; there is no account, upload endpoint, analytics SDK or paid API in this source.

## Official downloads / Resmî indirmeler

The Android and Windows builds are created independently, then published together only after both builds pass validation.

- **Latest release:** https://github.com/eerrgin/ImageForge/releases/latest
- **Android (ARM64):** [ErginImage.apk](https://github.com/eerrgin/ImageForge/releases/latest/download/ErginImage.apk)
- **Android compatibility alias:** [ImageForge-Android.apk](https://github.com/eerrgin/ImageForge/releases/latest/download/ImageForge-Android.apk)
- **Windows (x64):** [ImageForge.exe](https://github.com/eerrgin/ImageForge/releases/latest/download/ImageForge.exe)
- **Windows compatibility alias:** [ImageForge-Windows.exe](https://github.com/eerrgin/ImageForge/releases/latest/download/ImageForge-Windows.exe)
- **Checksums:** Android and Windows SHA-256 files are attached to each release.

The APK targets 64-bit ARM Android devices with Android 8.0 or newer. It is a debug-signed test build, not a Play Store production-signed package. The Windows executable is unsigned and may show a SmartScreen warning. Test both packages on the target device before relying on them. Binary installers are published as GitHub Release assets, not committed into the Git repository, to avoid repository size limits and history bloat.

## Run from source / Kaynaktan çalıştırma

Python 3.11 is recommended.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# Linux/macOS: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m app.main
```

## Build locally / Yerel derleme

### Windows executable

```bash
python -m pip install pyinstaller
pyinstaller --noconfirm --clean --onefile --windowed --name ImageForge app/main.py
```

### Android APK

Install Java 17, Android SDK/NDK prerequisites and Buildozer, then run:

```bash
python -m pip install buildozer==1.5.0 cython==0.29.36
buildozer -v android debug
```

The first Android build downloads toolchain components and can take a while. Test image selection, metadata inspection and export behavior on a real device before relying on the APK.

## Supported formats / Desteklenen biçimler

JPEG, PNG, WebP, BMP and TIFF (subject to the installed Pillow codec support).

## Privacy and limitations / Gizlilik ve sınırlamalar

- Original files are not overwritten. Cleaned copies are written to the `ImageForge-Export` folder.
- A metadata audit reports common EXIF fields; it is not a forensic guarantee that every possible metadata block or hidden payload has been detected.
- Clean export re-encodes image pixels and intentionally does not preserve EXIF, GPS, comments or other source metadata. Some format-specific ancillary chunks may be handled differently by the imaging library.
- Visual duplicate detection is approximate. Similarity is not proof that two files are identical.
- The app does not transmit selected images. Network access may still be used by the operating system or build/update infrastructure outside the image-processing flow.
- Android storage access differs by Android version and device vendor. Validate the picker and export folder on target devices before public release.

## Licensing / Lisans

ImageForge is created by **Ergin Kaplan** and is free to use under the **MIT License**. You may use, study, modify and redistribute the original project under the license terms; keep the copyright and license notice with copies or substantial portions. Third-party packages retain their own licenses; see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). Review dependency licenses and notices for each distributed build.

**Copyright (c) 2026 Ergin Kaplan.** ImageForge is intended to be free and ad-free. No paid API or account is required by this source code.

This project is not affiliated with or endorsed by any image editor, camera manufacturer or operating-system vendor.

## Contributing / Katkıda bulunma

Bug reports, reproducible test cases, accessibility improvements and translations are welcome. Please do not submit private photos or images containing personal information in public issues.

---

**ImageForge — Your images. Your device. Your control.**  
**ImageForge — Görsellerin senin. Cihazın senin. Kontrol sende.**
