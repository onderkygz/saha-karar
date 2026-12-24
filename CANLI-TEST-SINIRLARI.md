# Saha Karar — Canlı Test Sınırları ve Ön Hazırlık

Tarih: 2026-12-23
Kapsam: Canlı test öncesi hazırlık. Bu belge değişiklik kağıdı değil; yürürlükteki çalışma ve güvenlik sınırlarını yazıyor.
Kanon: `~/.agents/KR-KANON.md`, proje `DURUM.md`, mevcut iş kuralı ve KVKK/kişisel veri ilkeleri.

## 1. Kısa kural

Canlı test, sahadaki gerçek kullanıcı verisiyle ve üretim değişikliğiyle yapılmaz. Şu ana kadar yalnızca okuma temelli ön hazırlık ve sentetik veriyle test yapılır. Sunucu, veritabanı, servis konfigürasyonu, TLS/nginx ve dağıtım değişikliği ayrı ve açık onay gerektirir.

## 2. Sınırlar

| Alan | Yasak | Yapılabilecek | Onay |
| :--- | :--- | :--- | :--- |
| Hedef ortam | Prod üzerinden anlık deneme | Staging/önce test; hedef yoksa okuma temelli kontrol | Kullanıcı ve hedef netleşmeli |
| Veri | Gerçek müşteri/kişisel veri dışa aktarma | Sentetik, maskeli veya test verisi | Test verisi kabulü |
| Değişiklik | Strict geçiş, servis restart, DB migration, deploy | Okuma, kontrol, yedekleme planı | Ayrı onay |
| Erişim | Şifre, API anahtarı, SSH anahtarının sohbette/koda görünmesi | SSH ile salt-okuma kontrol; anahtar yalnız `.env` | Zaten kural |
| Test verisi | Mevcut gerçek oturumların üzerine yazma | Yeni test oturumu; temizleme planı | Test senaryosu |
| Geri alma | Yedeksiz değişiklik | Yedek ve geri alma adımı | Onay |
| Çıktı | Ham log/logsuz iddia | Reddedilmiş log, kanıt dosyası, pass/fail | Teslim kuralı |

## 3. Kanun/kural sınırları

- KVKK ve kişisel veri ilkeleri: amaç, hukuki sebep, aydınlatma, saklama, erişim, silme ve ihlal bildirimi akışı test edilmeden gerçek veri işlenmez.
- Yetki: yetkisiz erişim, veri sızdırma veya geri dönüşsüz silme yapılmaz.
- K1/teyit: K1 eksikse “GÜVENLİ” üretilmez. Plan–Saha farkı otomatik uygunluk üretmez.
- Konum: strict modda konum kanıtı yoksa kullanıcıya “güvenli” denmez.
- Rapor: sertifika, resmî uygunluk belgesi veya canlı iş yetkisi değil, karar destek/teknik kontrol aracıdır.
- Kayıt: yasaklı ifade taraması, kanıt ve eksiklik raporu olmadan “tamamlandı” yazılmaz.

## 4. Canlı test öncesi zorunlu kapılar

1. Hedef ortam ve test kapsamı netleşmeli: staging mi, prod mu; test kullanıcı/ticket; test süresi.
2. Veri koruması: sentetik/maskeli veri; gerçek PII yok; test oturumlarının temizlenme planı.
3. Yedek ve geri alma: servis, veritabanı, konfigürasyon ve statik dosya yedeği; geri alma adımı.
4. Sağlık/sürüm: `/health`, `/openapi.json`, sürüm, `GEOFENCE_MODE`, log, depolama, Vision kredisi/kota.
5. Test senaryosu: K1 eksik, konum uyuşmazlığı, ticket geçmişi, strict/teyit, rapor dili/seviyesi, offline.
6. Güvenlik: API auth, rate limit, giriş doğrulama, token/ticket ömrü, log PII temizliği.
7. Uygulama uyumu: web `app.js` SHA’sı, Android build/install, test sürümleri.
8. HTTPS: tarayıcı/ChatGPT Actions/Gemini testi için TLS; yoksa bu kanal test edilemez.
9. İşletim: izleme, durma, onay, sorumlu ve geri alma.
10. Sonuç: kanıt, sonuç, kalan risk ve açık/eksik maddeler.

## 5. Bu turda yapılabilecekler

- Okuma temelli sağlık ve OpenAPI kontrolü.
- Yerel derleme/testleri yeniden çalıştırma.
- Sınır ve kontrol listesi belgesi.
- Sentetik veriyle yerel/ayrı ortam test planı.
- Yedek ve geri alma komutlarının hazırlığı (uygulama onayı olmadan uygulama).

## 6. Bu turda yapılamayanlar

- Prod üzerinde değişiklik, strict geçiş, deploy, TLS/nginx kurulumu veya DB migration.
- Gerçek kullanıcı verisiyle test.
- Görünmeyen görselleri görsel doğrulama yapılmış sayma.
- Çalışmayan akışı çalışıyor gibi sunma.

## 7. Başlangıç durumu

Bu turda başlanan iş: bu sınır belgesinin yazılması ve salt-okuma ön kontrollerin çalıştırılması. Sunucu değişikliği, strict geçiş ve canlı test başlatılmadı.

## 8. Okuma temelli ön kontrol sonuçları

Zaman: 2026-12-23. Bu adımlar salt-okuma; sunucu, veritabanı veya konfigürasyon değişikliği içermiyor.

- Canlı `/health`: `status=ok`, `service=saha-karar-oracle-core`, `version=4.1.0`, `deployment_profile=oracle-cpu-dual-vision`, `geofence_mode=test_bypass`, `ocr_enabled=false`.
- Canlı `/openapi.json`: OpenAPI 3.1.0, 10 yol.
- Sunucu servisi: `saha-karar.service` aktif.
- Uzak `web-app/app.js` SHA-256: `12d08abae22928eb3174667915d76bfdf435e312ccb784f282ecf6ab2d9eb9cb`.
- Yerel `web-app/app.js` SHA-256: `a98cc63291f05d9da08324bbf8a7248a7c3df2078f88276585ea3fc4657ca7f5`.
- Bulgu: yerel yeni web sürümü uzak Sunucu’ya aktarılmamış. Kısayol ve yeni arayüz kodları yerelde var, canlı hâlâ eski sürüme bağlı.
- `GEOFENCE_MODE=test_bypass` korunuyor.

### Sonuç

Canlı test öncesi en büyük açık nokta dağıtım uyumu: yerel web sürümü ile canlı web sürümü eşleşmiyor. Strict geçiş ve deploy ayrı onay gerektirir; bu turda yapılmadı.