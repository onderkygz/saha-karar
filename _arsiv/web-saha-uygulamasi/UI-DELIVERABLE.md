# Saha Karar — arayüz yeniden tasarımı teslim notu

Tarih: 2026-12-23
Durum: yerel uygulama; canlı dağıtım, sunucu değişikliği ve dosya silme yok.

## Üç konsept (390 px)

1. `web-saha-uygulamasi/konseptler/01-premium-teknoloji-390.html` — Premium Teknoloji.
2. `web-saha-uygulamasi/konseptler/02-akilli-saha-390.html` — Akıllı Saha.
3. `web-saha-uygulamasi/konseptler/03-modern-hizmet-390.html` — Modern Hizmet Platformu.

Karar: Akıllı Saha. Gerekçe ve sınırlamalar: `web-saha-uygulamasi/konseptler/karar.md`.

## Uygulama dosya yolları

- Web (tek dosya, responsive): `web-app/index.html`, `web-app/styles.css`, `web-app/app.js`.
  - 390 × 844: `web-app/index.html` + `styles.css`; tek sütun, 2 kolonlu kısayol ızgarası, yatay kategori şeridi.
  - 768 × 1024: aynı dosyalar; 1 sütun çalışma alanı, 2 kolonlu kısayol ızgarası.
  - 1440 × 1000: aynı dosyalar; 3 sütun çalışma alanı, 4 kolonlu kısayol ızgarası.
- Android telefon: `android-app/app/src/main/kotlin/com/dijitalabi/sahakarar/ui/main/MainScreen.kt`; `MainScreenViewModel.kt`.
- Android tablet: aynı iki dosya; `maxWidth >= 600.dp` yatay 2 sütunlu plan/Saha masası + sağ kontrol paneli.
- APK: `android-app/app/build/outputs/apk/debug/app-debug.apk`.
- Görüntüler: `android-app/app/build/outputs/screenshots/ui_phone_new.png`, `ui_tablet_new.png`.
- Geri alma: `backups/ui-redesign-2026-12-23/`.

## Değişen kaynaklar

- `web-app/index.html`: yeni proje şeridi, saha komutları ızgarası, üç sütunlu çalışma alanı, örnek veri/uyarı notu.
- `web-app/styles.css`: paper/graphite/acid/signal renk sistemi, 390/768/1440 kırılma noktaları, erişilebilir odak, azaltılmış hareket.
- `web-app/app.js`: `data-shortcut` işleyicisi; geçmiş/plan teyidi için açık, çalışmayan akış uyarısı. Mevcut ID’ler ve API/K1/rapor mantığı korunuyor.
- `MainScreen.kt`: yeni ana ekran; proje şeridi, kısayol ızgarası, fotoğraf türü şeridi, K1/karar ve rapan. Telefon ve tablet ayrı yerleşim.
- `MainScreenViewModel.kt`: `photoType` ve `updateStatus` eklendi; fotoğraf yüklemesi seçilen türü kullanıyor.
- `Theme.kt` / `Color.kt`: paper ve signal temelli renk paleti.
- `DURUM.md`: yeni bölüm.

## Testler

- Web 390/768/1440: `window.innerWidth`, `document.scrollWidth`, grid kolonları ve yatay taşma kontrol edildi; 390’ta `overflowX=false`, 1440’ta 3 sütun, 900 ve altı tek sütun.
- Web kısayollar: `measure` -> `earthOhmInput` odak; `past` -> açık “bu prototipte liste yok” uyarısı; `verify-plan` -> açık “otomatik uygunluk yok” uyarısı; `ai` -> `pano` türü. `overflowX=false`.
- Web: `node --check app.js` OK; `app.js` tarafından referans edilen 36 ID’nin hepsi `index.html` içinde.
- Android: `./gradlew :app:assembleDebug --no-daemon` BUILD SUCCESSFUL (JDK 17).
- Emulator: 640 dp tablet-benzeri görünümde “Plan-Saha Stylus Çizim Masası”, “Aktif proje”, “Seçili bulgu”, “2. Canlı Fotoğraf Analizi” görünür; 1080x1920/420 telefon görünümünde “Yeni”, “Devam”, “Teyit”, “Geçmiş”, “Pano”, “Priz” kısayolları ve “Aktif proje” görünür.
- Plugin: `test_engine.py` 11/11 OK; `test_regression_v41.py` 8/8 OK.

## Eksikler / sınırlar

- Resmî tablet AVD host belleği nedeniyle başlamadı; tablet-benzeri 640 dp kullanıldı. Resmî tablet testi yok.
- `vision_analyze` çalışmadı; ekran görüntüleri OCR/uiautomator ile doğrulandı. Görsel kalite/erişilebilirlik denetimi yapıldı sayılmaz.
- “Geçmiş projeler” ve “Plan teyidi” çalışan liste/teyit akışı değildir; prototipte açık metinle durumu gösteriyor. Bu tuşlar taklit etmiş görünmemelidir.
- Web’de gerçek oturum/analiz/rapor için canlı Oracle ayarı gerekir; dosya URL’sinde statik arayüz testi yapıldı.
- Android’de CameraX/GPS/gerçek kat planı/Ink entegrasyonu bu turda eklenmedi; mevcut camera/gallery ve canvas mantığı korundu.
- K1 eksikte “GÜVENLİ” yok; plan–Saha otomatik uygunluk yok; bu sınırlar korundu.
- Canlı dağıtım, sunucu değişikliği, dosya silme ve lisans/logo/içerik kopyalama yapılmadı.