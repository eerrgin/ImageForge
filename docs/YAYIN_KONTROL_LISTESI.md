# ImageForge Yayın ve Dağıtım Kontrol Listesi

Bu liste, Android APK ve Windows EXE dosyalarının öğrencilere sunulmasından önce izlenecek kontrolleri tanımlar.

## Otomatik yayın akışı

İş akışı: [release.yml](../.github/workflows/release.yml)

1. Android ARM64 APK ve Windows x64 EXE ayrı runner'larda derlenir.
2. Her iki dosyanın varlığı ve boyutu kontrol edilir.
3. SHA-256 kontrol toplamları oluşturulur.
4. İki platform işi de başarılı olmadan yayın işi başlamaz.
5. Yayın işi dosyaları indirir, kontrol toplamlarını doğrular ve GitHub Release'e ekler.

## Yayın öncesi

- [ ] Test iş akışı başarılı.
- [ ] Android derlemesi başarılı.
- [ ] Windows derlemesi başarılı.
- [ ] APK ve EXE dosyaları sıfırdan büyük ve beklenen boyut aralığında.
- [ ] SHA-256 doğrulaması başarılı.
- [ ] Sürüm notları ve desteklenen platformlar doğru.
- [ ] Üçüncü taraf lisans bildirimleri depoda mevcut.
- [ ] Gerçek Android cihazda yükleme, görsel seçme ve dışa aktarma denendi.
- [ ] Windows cihazda başlatma, görsel seçme ve dışa aktarma denendi.

## Öğrencilere dağıtım uyarıları

- İlk Android paketi debug imzalı test paketidir; Google Play üretim imzalı uygulama değildir.
- Windows EXE imzasızdır ve Windows SmartScreen uyarısı gösterebilir.
- Dosyaları yalnızca resmi GitHub Releases sayfasından indirin.
- İndirme sonrasında SHA-256 dosyasıyla bütünlüğü doğrulayın.
- İlk sürümü eğitim/test amaçlı değerlendirin; kritik veya tek kopya verilerde kullanmadan önce ayrıca doğrulayın.

## Resmî bağlantılar

- [Tüm sürümler](https://github.com/eerrgin/ImageForge/releases)
- [En son sürüm](https://github.com/eerrgin/ImageForge/releases/latest)
- [Actions derleme geçmişi](https://github.com/eerrgin/ImageForge/actions)

## Sürümleme

İlk yayın etiketi iş akışında `v1.0.0` olarak tanımlıdır. Yeni sürüm yayımlanmadan önce sürüm etiketi, iş akışındaki `tag_name` ve sürüm adı birlikte gözden geçirilmelidir. Aynı etiketi tekrar kullanarak farklı ikili dosyaları sessizce dağıtmayın; her yeni dağıtım için yeni sürüm etiketi tercih edin.
