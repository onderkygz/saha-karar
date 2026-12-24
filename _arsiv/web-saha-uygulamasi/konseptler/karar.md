# Saha Karar — 390 px konsept kararı

Tarih: 2026-12-23
Kapsam: yerel prototip. Örnek veri. Sertifika, resmî uygunluk belgesi veya canlı iş yetkisi değildir.

## Üç konsept

### 01 — Premium Teknoloji
Dosya: `01-premium-teknoloji-390.html`
Estetik: graphite/acid, yatay bordo, 24 px iskelet, kompakt typografi.
Güçlü tarafı: kurumsal, sakin, marka hiyerarşisi net.
Zayıf tarafı: saha pilinde uzun liste ve geniş dokunma alanı daha az hissedilir; 11 kısayol için 2 kolonlu yapıya daha az yatkın.

### 02 — Akıllı Saha
Dosya: `02-akilli-saha-390.html`
Estetik: sıcak paper, graphite, acid ve signal; plan/Saha görseli, yatay kategori şeridi, alttan bağlamsal paneli ve yüzen nav.
Güçlü tarafı: saha akışına uygun; büyük birincil aksiyon; kısayol ızgarası; kategori yatay kaydırma; durum ve işlem paneli tek yerde.
Zayıf tarafı: inkubasyon ya da farklı platform diline daha az yaslanır; 01’in “premium teknoloji” hissi daha az.

### 03 — Modern Hizmet Platformu
Dosya: `03-modern-hizmet-390.html`
Estetik: beyaz, mavi, yuvarlatılmış kart, sakin hizmet kurulumu.
Güçlü tarafı: kullanıcı dostu ve sade.
Zayıf tarafı: saha hız/tek elle işlem ve zorlu ortam için görsel baskısı daha az; signal ve acid’ın operasyonel güçlüğü az.

## Seçim: Akıllı Saha (02)

Gerekçe: saha kullanımında birincil iş “fotoğraf çek / kanıtla” ve “ölçüm / karar”. Konsept 02 bunu büyük birincil aksiyon, 11 kısayol, yatay kategoriler ve alttan bağlamsal işlem paneliyle birleştirir. Plan/Saha görseli, plan ve saha ayrımını görsel olarak hatırlatır. Yüzen nav, aksiyon ve panel arasındaki mesafeyi azaltır. Premium Teknoloji’nin kurumsal duruşu kısmen korunur, Modern Hizmet Platformu’nun sade kurgusu ise operasyonel sinyali zayıflatır.

## Uygulama

- Web: `web-app/index.html`, `web-app/styles.css`, `web-app/app.js`. 390 / 768 / 1440’ta test edildi.
- Android: `android-app/app/src/main/kotlin/com/dijitalabi/sahakarar/ui/main/MainScreen.kt` ve `MainScreenViewModel.kt`; telefon ve tablet genişliği için farklı yerleşim.
- K1, teyit, plan–Saha ve rapor ayrımı korunur. Otomatik uygunluk üretmez. K1 eksikse “GÜVENLİ” yoktur.

## Sınırlamalar

- Görsel doğrulama için `vision_analyze` çalışmadığı için; ekran görüntüleri OCR ve uiautomator ile doğrulandı. Görsel kalite/erişilebilirlik denetimi yapıldı sayılmaz.
- Android resmi tablet AVD host belleği nedeniyle başlamadı; 640 dp telefon AVD’i tablet-benzeri olarak kullanıldı. Resmî tablet testi yok.
- “Geçmiş projeler” ve “Plan teyidi” mevcut akışın çalışan parçaları değildir; prototipte açık metinle durumu gösteriyor. Bu tuşlar çalışan bir liste/teyit akışı olarak sunulmuyor.
- Web uygulamasında gerçek oturum/analiz/rapor için canlı Oracle’ı ayarlamak gerekir. Dosya URL’sinde çalışır; sunucu varlığı ayrı doğrulanmalıdır.
- Bu dosya tasarım kararı kaydıdır; sertifika veya resmî uygunluk belgesi değildir.