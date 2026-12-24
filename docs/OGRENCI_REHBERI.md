# ImageForge Öğrenci Rehberi

ImageForge, görsellerin teknik özelliklerini ve dosyaların taşıyabileceği kişisel bilgileri anlamak için hazırlanmış, cihaz üzerinde çalışan bir eğitim ve yardımcı araç projesidir.

> **Eğitim notu:** ImageForge bir adli bilişim aracı değildir. Metadata taraması yaygın EXIF alanlarını kontrol eder; her dosyadaki tüm gizli verilerin bulunduğunu garanti etmez. Gerçek kişilere ait fotoğraflar yerine örnek veya size ait, paylaşım izni bulunan görseller kullanın.

## Öğrenme hedefleri

Bu projeyi tamamlayan öğrenci:

1. Görsel dosya biçimi, çözünürlük, renk modu ve dosya boyutu kavramlarını açıklar.
2. EXIF metadata alanlarının ne tür bilgiler taşıyabileceğini örnekler.
3. GPS bilgisinin mahremiyet açısından neden önemli olduğunu açıklar.
4. Orijinal dosyayı koruyarak yeni bir görsel çıktısı üretir.
5. Görsel benzerliği ile dosya birebir aynılığı arasındaki farkı açıklar.
6. Bir yazılımı test eder, bulgularını tekrar üretilebilir biçimde raporlar.

## Uygulama modülleri

### 1. Görseli inceleme

Bir JPEG veya PNG dosyasını seçin. Uygulamanın gösterdiği biçim, genişlik, yükseklik, renk modu ve dosya boyutunu not edin.

**Düşünme sorusu:** Aynı çözünürlükte iki görselin dosya boyutları neden farklı olabilir?

### 2. Metadata ve gizlilik

EXIF alanları kamera üreticisi/modeli, tarih-saat veya GPS gibi bilgiler içerebilir. ImageForge yaygın EXIF alanlarını tarar ve GPS alanı tespit ettiğinde uyarı verir.

**Düşünme sorusu:** Bir fotoğrafı internette paylaşmadan önce konum bilgisini kontrol etmek neden yararlıdır?

### 3. Temiz kopya oluşturma

Temiz dışa aktarma seçilen görseli yeniden kodlar ve dışa aktarılan kopyaya kaynak EXIF/GPS metadata bilgisini taşımaz. Orijinal dosyanın üzerine yazılmaz; çıktı ayrı klasöre kaydedilir.

**Önemli:** Yeniden kodlama bazı biçimlerde kalite veya dosya boyutu değişimine neden olabilir. Çıktıyı açıp kontrol edin.

### 4. Görsel benzerliği

ImageForge, 64-bit difference hash (dHash) yaklaşımıyla görsel olarak benzer dosyaları bulmaya çalışır. Dosya adlarının farklı olması benzerliği engellemez.

**Önemli:** Benzerlik sonucu, iki dosyanın aynı veya kopya olduğunun kanıtı değildir. Sonucu gözle kontrol edin.

### 5. Toplu inceleme ve raporlama

Birden fazla örnek görseli inceleyerek JSON raporu oluşturun. Raporu paylaşmadan önce dosya adları ve yerel dosya yolları gibi kişisel olabilecek alanları temizleyin.

## Güvenli çalışma kuralları

- Kendi görsellerinizi veya kullanım izniniz olan örnek dosyaları kullanın.
- Sınıf ortamında kişilerin yüzlerini, ev adreslerini veya konumlarını içeren fotoğrafları izinsiz paylaşmayın.
- Orijinal dosyaları saklayın; temizlenmiş kopyaları ayrı klasörde inceleyin.
- Sonuçları kesin güvenlik/adli inceleme raporu gibi sunmayın.
- Uygulamayı gerçek cihazınızda test edin; Android dosya seçici ve kayıt izinleri sürüme göre değişebilir.

## Teknik başlangıç

Python 3.11 önerilir:

```bash
python -m venv .venv
# Windows:
.venv\\Scripts\\activate
# Linux/macOS:
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m app.main
```

Testleri çalıştırmak için:

```bash
python -m unittest discover -s tests -v
```

## Öğrenci raporu

Her etkinlik için şu başlıkları kullanın:

- Amaç
- Kullanılan örnek dosyalar (kişisel veri içermeyen)
- İzlenen adımlar
- Gözlemler ve ölçümler
- Beklenen sonuç / gerçekleşen sonuç
- Sınırlamalar ve olası hata kaynakları
- Sonuç
