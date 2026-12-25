# ImageForge

**Yerel galeri + gizlilik araçları · Windows, Linux & Android**  
**Local gallery + privacy tools · Windows, Linux & Android**

Özgün eser · **Ergin Kaplan** · MIT License · 2026

ImageForge cihazınızda çalışan bir resim galerisi ve inceleme aracıdır. Fotoğrafları sunucuya yüklemez; hesap, analitik veya ücretli API yoktur.

---

## Özellikler / Features

| | TR | EN |
|---|----|----|
| Galeri | Klasör / çoklu dosya, film şeridi, yakınlaştır, kaydır, slayt | Folder / multi-file, filmstrip, zoom, pan, slideshow |
| Gizlilik | EXIF özeti, GPS uyarısı | EXIF summary, GPS flag |
| Temiz dışa aktarma | Metadata silinmiş kopya (`ImageForge-Export`) | Metadata-stripped copy |
| Benzer görseller | 64-bit fark karması ile görsel benzerlik | Visual similarity via difference hash |
| Dil | Türkçe / English | Turkish / English |

Desteklenen biçimler: JPEG, PNG, WebP, BMP, TIFF, GIF.

---

## Resmî indirmeler / Official downloads

CI her `main` güncellemesinde APK, EXE ve deneysel Linux aracını üretir; doğrulama geçince Release’e yükler.

- **Son sürüm:** https://github.com/eerrgin/ImageForge/releases/latest
- **Android (ARM64):** [ErginImage.apk](https://github.com/eerrgin/ImageForge/releases/latest/download/ErginImage.apk)
- **Windows (x64):** [ImageForge.exe](https://github.com/eerrgin/ImageForge/releases/latest/download/ImageForge.exe)
- **Linux (x86_64, experimental):** [ImageForge-Linux-Lab.tar.gz](https://github.com/eerrgin/ImageForge/releases/latest/download/ImageForge-Linux-Lab.tar.gz)

Linux Lab is an experimental command-line companion for metadata/GPS audits, clean exports, and visual-similarity scans. See [Linux guide](docs/LINUX_EXPERIMENTAL.md). Keep originals and verify exported files.

Android debug imzalı test derlemesidir (Play Store üretim imzası değildir). Windows imzasızdır; SmartScreen uyarısı çıkabilir. Kullanmadan önce kendi cihazınızda deneyin.

---

## Kaynaktan çalıştırma / Run from source

Python 3.11+ önerilir.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
python -m pip install -r requirements-desktop.txt
python desktop_main.py
```

Android arayüzünü masaüstünde denemek için Kivy ile:

```bash
python -m pip install -r requirements.txt
FORCE_KIVY=1 python main.py
```

Testler:

```bash
python -m pip install -r requirements-desktop.txt
python -m unittest discover -s tests -v
```

---

## Mimari / Architecture

```
main.py              # Android → Kivy UI
desktop_main.py      # Windows/Linux → Tkinter gallery (PyInstaller)
app/image_engine.py  # Ortak motor (orijinal)
app/desktop_ui.py    # Galeri arayüzü
app/android_ui.py    # Mobil arayüz
```

Windows paketi **Kivy kullanmaz** (PyInstaller + Tkinter daha stabil). Android paketi Buildozer + Kivy kullanır; ortak iş mantığı `image_engine` içindedir.

---

## Yerel derleme / Local build

### Linux Lab (experimental)

A native Linux x86_64 command-line companion is built in CI. See [docs/LINUX_EXPERIMENTAL.md](docs/LINUX_EXPERIMENTAL.md) for usage and limitations.

### Windows EXE

```bash
python -m pip install -r requirements-desktop.txt pyinstaller
pyinstaller --noconfirm --clean --onefile --windowed --name ImageForge desktop_main.py
```

### Android APK

Java 17, Android SDK/NDK ve Buildozer gerekir:

```bash
python -m pip install buildozer==1.5.0 cython==0.29.36
buildozer -v android debug
```

İlk Android derlemesi araç zincirini indirdiği için uzun sürebilir.

---

## Gizlilik / Privacy

- Orijinal dosyalar üzerine yazılmaz.
- Temiz dışa aktarma pikselleri yeniden kodlar; EXIF/GPS taşınmaz.
- Benzerlik taraması yaklaşık bir ölçüdür; birebir kopya kanıtı değildir.
- Uygulama seçilen görselleri iletmez.

---

## Lisans / License

**Copyright (c) 2026 Ergin Kaplan.**  
ImageForge MIT Lisansı altındadır. Üçüncü taraf paketler kendi lisanslarını korur; [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

Bu proje herhangi bir kamera üreticisi veya işletim sistemi satıcısı ile bağlantılı değildir.

**ImageForge — Görsellerin senin. Cihazın senin. Kontrol sende.**
