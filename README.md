# ImageForge

**Yerel galeri + gizlilik araçları · Windows, Android & Browser**  
**Local gallery + privacy tools · Windows, Android & Browser**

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

CI her `main` güncellemesinde Android APK ve Windows EXE üretir; tarayıcı aracı ayrıca kurulum gerektirmeden açılır.

- **Son sürüm:** https://github.com/eerrgin/ImageForge/releases/latest
- **Android (ARM64):** [ErginImage.apk](https://github.com/eerrgin/ImageForge/releases/latest/download/ErginImage.apk)
- **Windows (x64):** [ImageForge.exe](https://github.com/eerrgin/ImageForge/releases/latest/download/ImageForge.exe)
- **Tarayıcı aracı (deneysel):** [ImageForge Browser Lab'i aç](https://htmlpreview.github.io/?https://raw.githubusercontent.com/eerrgin/ImageForge/main/browser-lab.html)

Browser Lab Linux, Windows, macOS ve mobil tarayıcılarda çalışacak şekilde hazırlanmış tek HTML dosyasıdır. Kurulum, EXE veya indirme gerekmez. Görseller tarayıcı içinde işlenir; sunucuya yüklenmez. Deneysel sürümdür.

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
desktop_main.py      # Windows → Tkinter gallery (PyInstaller)
app/image_engine.py  # Ortak motor (orijinal)
app/desktop_ui.py    # Galeri arayüzü
app/android_ui.py    # Mobil arayüz
```

Windows paketi **Kivy kullanmaz** (PyInstaller + Tkinter daha stabil). Android paketi Buildozer + Kivy kullanır; ortak iş mantığı `image_engine` içindedir.

---

## Yerel derleme / Local build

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
