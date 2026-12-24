# GÖREV PROMPTU: Saha Karar Web ve Android Nihai Ürün Tamamlama (v2)

> Bu metin, projeyi devralacak yapay zeka kodlama modeline (Antigravity, Claude Code, Codex, Gemini vb.) olduğu gibi verilmek üzere hazırlanmıştır.
> **Revizyon v2 (24.12.2026):** Kullanıcı kararları işlendi: test aşaması ücretsiz altyapı, e-posta + şifre + iki aşamalı giriş, 7 günlük ücretsiz Alıcı deneme hesabı, ücretli meslek paketleri, mesleki belge ibrazı, alan adı yok, Google Play geliştirici hesabı yok, eski klasörler kanıtla arşivlenecek.

---

## 0. Rolün ve Görevin

Sen kıdemli bir full-stack ve Android mühendisisin. Görevin, `/Users/macbook-onderkygz/Desktop/Elektrik-Ekspertiz-AI-Projesi/` kökündeki **Saha Karar** (Elektrik Ekspertiz AI) projesini, mevcut prototip seviyesinden **üyelik ve ödeme altyapısı olan, test ortamında uçtan uca çalışan Web uygulaması ve imzalı Native Android uygulaması** seviyesine taşımaktır. Proje şu an **test aşamasındadır**: tüm altyapı önce ücretsiz katmanlarla kurulur, ücretli geçişler ayrı bir hatırlatıcı kayıtta tutulur.

Ürün özeti: Kullanıcı (alıcı, emlakçı veya eksper) bir konutun elektrik panosu, prizi, sayacı gibi noktaların fotoğrafını çeker. Yapay zeka (Göz) fotoğrafta yalnızca gördüğünü yapılandırılmış K2 kanıtı olarak çıkarır. Python deterministik karar motoru (Hakem) bu kanıtı ve K1 cihaz ölçümlerini (topraklama Ohm, Meger MΩ, RCD testi) TR mevzuatı ve TS/IEC eşikleriyle değerlendirip 0-100 skor, KARAR-1..6 ve L2 özet veya L3 Bilirkişi Ön Raporu üretir. Konum kilidi (geofence) fotoğrafın gerçekten adreste çekildiğini doğrular.

## 1. Başlamadan Önce Zorunlu Okuma (Bu sırayla)

1. `~/.agents/KR-KANON.md` (çalışma kuralları, tamamı geçerli)
2. `DURUM.md` (canlı altyapı, tamamlananlar, bilinen hatalar)
3. `CANLI-TEST-SINIRLARI.md` (prod sınırları ve onay kapıları)
4. `PROJE_TEKNIK_DOKUMANI_VE_GELISTIRME_SAFHALARI.md` (mimari ve 6 MCP aracı)
5. `plugin/rules/AGENTS.md` ve `skill/SKILL.md` (alan kuralları)
6. `backend-oracle/app.py`, `plugin/server/decision_engine.py`, `web-app/app.js`, `android-app/app/src/main/kotlin/com/dijitalabi/sahakarar/` altındaki tüm dosyalar

Okuduktan sonra ilk çıktın, kodu değiştirmeden önce **bir sayfalık fark raporu** olsun: `DURUM.md`'de yazan ile diskte gördüğün arasındaki farklar (örnek: `DURUM.md` ile `CANLI-TEST-SINIRLARI.md` arasındaki `GEOFENCE_MODE` çelişkisi). Fark varsa kullanıcıya bildir.

## 2. Değişmez Alan Kuralları (Asla İhlal Etme)

1. **Karar motoru dokunulmazdır.** `plugin/server/decision_engine.py`, `geofence.py`, `vision_schema.py`, `report_builder.py`, `standards_db.json` mantığı yalnızca test ile kanıtlanmış hata için değiştirilir. Her değişiklikte `plugin/server/tests/` tamamı yeşil kalmalıdır.
2. **K1 eksikse asla "GÜVENLİ" üretilmez.** Karar `VERİ YETERSİZ · K1 ölçüm şart` olarak kilitlenir.
3. **AI fotoğraftan tahmin yapmaz:** sıva altı boru, topraklama Ohm değeri, izolasyon direnci fotoğraftan çıkarılmaz; görülemeyen alan `unreadable` kalır.
4. **K4 (satıcı/emlakçı sözlü beyanı) teknik kanıt değildir.**
5. **KARAR-5 acil veto:** aktif çarpma, yanık kokusu, kıvılcım, ıslak hacimde açık 230V durumunda tüm akış durur ve ilk satırda enerji kesme uyarısı çıkar. Bu davranış her istemcide (web, Android) en üstte, kırmızı ve kapatılamaz şekilde gösterilir. **Deneme süresi dolmuş veya ödemesi yapılmamış hesaplarda da KARAR-5 uyarısı asla paywall arkasına konmaz.**
6. **Yetki sınırı kaydı** her raporda ve PDF'te korunur: "belgesel/teknik uzman görüşüdür; resmi mahkeme bilirkişi raporu, sertifika veya canlı çalışma yetkisi değildir".
7. **İnsan kontrolü (HITL) 5 kuralı:** (a) AI önerisi kullanıcı onayı olmadan kesinleşmez, (b) AI çıktısı arayüzde "AI Önerisi" etiketiyle gösterilir, (c) her önerinin gerekçesi tek tıkla açılır, (d) AI alanı insan tarafından düzenlenirse eski ve yeni değer görünür kalır, (e) her AI çıktısı, düzenleme ve onay `audit_log` tablosuna yazılır.
8. **Mesleki rol yetkisi belge onayına bağlıdır:** `eksper` ve `emlakci` rollerine ait yetkiler (L3 rapor, eksper onay kuyruğu, çoklu müşteri dosyası) mesleki belge **admin tarafından onaylanmadan** açılmaz.

## 3. Çalışma Kuralları

- **Silme yasak:** Hiçbir dosya veya klasörü onaysız silme. Eski kod `_arsiv/` altına taşınır (bkz. F0 eskilik ispatı).
- **Prod onayı:** `92.6.72.58` sunucusunda servis yeniden başlatma, `.env` değişikliği, DB migration, Nginx/TLS kurulumu, deploy işlemleri **her biri ayrı açık onay** ister. Önce yedek ve geri alma adımını yaz.
- **Ücretsiz önce:** Test aşamasında yalnız ücretsiz katman, sandbox veya açık kaynak çözümler kullanılır. Ücretli bir servise, ücretli plana veya kalıcı ücretli taahhüde **kullanıcı onayı olmadan geçilmez**.
- **Ertelenen Kararlar Kaydı (zorunlu hatırlatıcı):** `docs/ERTELENEN_KARARLAR.md` dosyasını F0'da oluştur ve sürekli güncel tut. Ücretsiz geçici çözüm seçtiğin **her** yerde bu dosyaya bir satır ekle: `ID | konu | şu anki ücretsiz çözüm | üretimde gereken çözüm | tahmini maliyet | tetikleyici (ne zaman ele alınmalı) | durum`. **Her faz raporunun sonunda bu tablonun açık satırlarını kullanıcıya hatırlat.** Başlangıç satırları bölüm 4.2'dedir.
- **Sırlar:** API anahtarı, SMTP şifresi, ödeme sağlayıcı anahtarı, SSH anahtarı, imzalama şifresi asla koda, loga, sohbete yazılmaz. Yalnız `.env` (chmod 600), GitHub Secrets veya Android `keystore.properties` (gitignore'da).
- **Seri uygulama:** Hazırlık paralel olabilir, yazma seridir. Her atomik değişiklikten sonra ilgili test/derleme çalıştırılır.
- **Kütüphane doğrulama:** FastAPI, SQLAlchemy/Alembic, argon2/pyotp, ödeme SDK'ları, Retrofit, Hilt, Room, WorkManager, CameraX, Compose gibi her dış kütüphane kodu yazılmadan önce Context7 (`resolve-library-id` + `query-docs`) ile güncel sürüm dokümanından doğrulanır. Sürüm `libs.versions.toml` ve `requirements.txt` ile sabitlenir.
- **Kanıt:** "Tamamlandı" demek için test çıktısı, derleme çıktısı ve UI işlerinde her sayfa ve her viewport (390, 768, 1440 web; telefon ve tablet Android) için ekran görüntüsü gerekir. Ekran görüntüsü `read_file` ile görsel olarak incelenmeden doğrulanmış sayılmaz.
- **Dil:** Kullanıcıya Türkçe yaz. Arayüz metinlerinde uzun tire kullanma, emoji kullanma.
- **Her faz sonunda** `DURUM.md`'ye tarihli bir bölüm ekle: yapılanlar, kanıtlar, kalan riskler, açık maddeler.

## 4. Kesinleşmiş Kullanıcı Kararları

### 4.1. Karar Tablosu

| Konu | Karar | Test aşaması uygulaması |
| :--- | :--- | :--- |
| Altyapı maliyeti | Önce ücretsiz, sonra mutlaka gözden geçirilecek | Ücretsiz katmanlar + `docs/ERTELENEN_KARARLAR.md` |
| Veritabanı | Ücretsiz | Mevcut Oracle Always Free VM üzerinde **PostgreSQL 16** (ek maliyet yok). Alternatif olarak Oracle Autonomous DB Always Free değerlendirilebilir; seçim gerekçesi fark raporunda yazılır |
| Giriş | E-posta + şifre + iki aşamalı doğrulama (2FA) | Argon2id şifre, TOTP (kimlik doğrulayıcı uygulama) + yedek kodlar; e-posta OTP ikincil yöntem |
| Deneme hesabı | 7 gün ücretsiz, yalnız **Alıcı** profili | Kayıtla başlar, ödeme bilgisi istenmez |
| Diğer üyelikler | Ödeme önce, üyelik sonra | Ödeme sağlayıcının **sandbox/test modu** |
| Alan adı | Henüz yok | `sslip.io` tabanlı ücretsiz ad (`92-6-72-58.sslip.io`) + Let's Encrypt HTTPS |
| Eski klasörler | Taşınabilir, eskilik ispatlanmalı | F0'da kanıt tablosu, onay sonrası `_arsiv/` |
| Google Play | Geliştirici hesabı yok | İmzalı APK ile doğrudan dağıtım (sideload veya Firebase App Distribution ücretsiz); AAB yine üretilir ama yüklenmez |
| iOS | Kullanıcı belge ibrazında iOS kamerasından söz etti, ama projede iOS kodu yok | Bu görevde native iOS **yapılmaz**. iOS kullanıcıları mobil web (Safari) üzerinden kamera ile belge yükler. Native iOS, `ERTELENEN_KARARLAR.md` içinde kayıtlıdır |

### 4.2. `docs/ERTELENEN_KARARLAR.md` Başlangıç Satırları

| ID | Konu | Test aşaması (ücretsiz) | Üretimde gereken | Tetikleyici |
| :--- | :--- | :--- | :--- | :--- |
| EK-01 | Alan adı | `sslip.io` | Kurumsal `.com.tr` / `.com` alan adı | İlk gerçek müşteri öncesi |
| EK-02 | E-posta gönderimi | Ücretsiz katman işlemsel e-posta sağlayıcısı (tek gönderici doğrulamalı) veya test SMTP; yerelde Mailpit | Kendi alan adıyla SPF/DKIM/DMARC doğrulanmış gönderim | EK-01 ile birlikte |
| EK-03 | Ödeme | iyzico sandbox (veya eşdeğer test modu) | Canlı üye işyeri sözleşmesi, canlı anahtarlar, fatura/e-arşiv entegrasyonu | Ücretli satış başlamadan |
| EK-04 | Google Play | APK doğrudan dağıtım | Play Console hesabı (tek seferlik ücret, kimlik doğrulama, yeni kişisel hesaplarda kapalı test şartı; güncel kurallar yayın öncesi doğrulanacak) | Genel kullanıcıya açılış |
| EK-05 | Android uygulama içi ödeme | Ödeme yalnız web'de, Android'de mevcut aboneliğin kullanımı | Google Play ödeme politikasına uygun model (Play Billing veya politikanın izin verdiği alternatif); yayın öncesi güncel politika doğrulanacak | EK-04 ile birlikte |
| EK-06 | iOS | Mobil web | Native iOS veya çapraz platform uygulama + Apple Developer hesabı | Talep doğrulanınca |
| EK-07 | Veritabanı ve yedek | VM içi PostgreSQL + günlük yerel/Object Storage yedek | Yönetilen veritabanı veya replikasyonlu kurulum, felaket kurtarma | Kullanıcı sayısı veya veri hacmi eşiği |
| EK-08 | Dosya saklama | OCI Object Storage Always Free kotası | Ücretli kota ve yaşam döngüsü kuralları | Kota %70 dolduğunda |
| EK-09 | Vision API | Ücretsiz/deneme kotaları | Ücretli kota, maliyet izleme | Kota uyarısı |
| EK-10 | Hukuki metinler | Taslak KVKK, mesafeli satış, üyelik sözleşmesi | Avukat onaylı metinler, VERBİS değerlendirmesi | Ücretli satış başlamadan |
| EK-11 | Mesleki belge doğrulama | Admin manuel inceleme | Kurum/oda doğrulama entegrasyonu (varsa) | Başvuru hacmi artınca |

### 4.3. Üyelik ve Paket Modeli

Paketler veritabanında `plans` tablosunda **admin tarafından yönetilebilir** tutulur; fiyatlar koda gömülmez (fiyatlar henüz belirlenmedi, test için yer tutucu değer kullanılır).

| Paket | Kayıt yolu | Ödeme | Mesleki belge | Yetkiler |
| :--- | :--- | :--- | :--- | :--- |
| **Alıcı Deneme** | Doğrudan kayıt | Yok, 7 gün | İstenmez | L2 rapor, kotalı oturum sayısı (admin ayarlı) |
| **Alıcı (Bireysel)** | Deneme içinden "Hesabı Yükselt" veya deneme bitince | Var | İstenmez | L2 rapor, artırılmış kota |
| **Emlakçı** | Ödeme sonrası kayıt veya denemeden yükseltme | Var | **Zorunlu** | Çoklu portföy dosyası, L2/L3, müşteriyle rapor paylaşımı |
| **Eksper** | Ödeme sonrası kayıt veya denemeden yükseltme | Var | **Zorunlu** | L3 Bilirkişi Ön Raporu, eksper onay kuyruğu, K1 ölçüm imzası |

> Yorum notu: Kullanıcının "bireysel kullanıcı deneme süresinin dolması ile mesleki kanıt belgesi" ifadesi şöyle uygulanır: deneme süresi dolan veya süre içinde yükselten kullanıcı **meslek paketi** (Emlakçı/Eksper) seçerse belge ibrazı adımına girer; **Alıcı (Bireysel)** seçerse belge istenmez. Bu yorum F1 başında kullanıcıya teyit ettirilir.

### 4.4. Üyelik Akışları

```mermaid
flowchart TD
    A["Ziyaretçi"] --> B{"Paket seçimi"}
    B -- "Alıcı Deneme" --> C["E-posta + şifre kaydı"] --> D["E-posta doğrulama bağlantısı"] --> E["2FA kurulumu"] --> F["Deneme aktif: 7 gün"]
    F --> G{"Süre içinde Hesabı Yükselt?"}
    G -- "Evet" --> P["Ödeme ekranı"]
    G -- "Hayır, süre doldu" --> H["Hesap kısıtlı: yeni ekspertiz kilitli, geçmiş raporlar salt okunur"] --> P
    B -- "Emlakçı / Eksper / Alıcı Bireysel" --> P
    P -- "Ödeme başarılı" --> Q{"Tamamlama yolu"}
    Q -- "Aynı oturumda" --> R["Üyelik oluşturma adımına yönlendir"]
    Q -- "E-posta" --> S["Tek kullanımlık güvenli bağlantı gönder"] --> R
    R --> T{"Meslek paketi mi?"}
    T -- "Evet" --> U["Mesleki belge ibrazı: Android kamera, web resim/PDF, iOS mobil web kamera"] --> V["Admin inceleme kuyruğu"]
    V -- "Onay" --> W["Rol yetkileri açılır"]
    V -- "Red + gerekçe" --> U
    T -- "Hayır" --> W
```

Akış kuralları:
1. **Ödeme önce:** Meslek paketlerinde ve Alıcı Bireysel'de hesap, ödeme sağlayıcısından **sunucu taraflı doğrulanmış** başarılı ödeme bildirimi (webhook/callback imza doğrulaması) gelmeden oluşturulmaz veya yükseltilmez. İstemciden gelen "ödendi" bilgisine asla güvenilmez.
2. **Güvenli bağlantı:** Tek kullanımlık, kriptografik rastgele token; veritabanında yalnız özeti (hash) saklanır; süre sınırı (öneri: 24 saat); ödeme kaydına ve e-posta adresine bağlı; kullanıldıktan sonra geçersiz.
3. **Ödeme ile kayıt arasında kopma:** Ödeme alındı ama üyelik tamamlanmadıysa kayıt `pending_registration` durumunda tutulur ve güvenli bağlantı yeniden gönderilebilir. Ödeme kaybolmaz.
4. **Deneme kötüye kullanımı:** E-posta başına tek deneme; e-posta doğrulanmadan deneme başlamaz; temel cihaz/IP sinyali ile şüpheli tekrar kayıt işaretlenir (engelleme değil, admin uyarısı).
5. **Deneme süresi bitişi:** Bitişten 2 gün ve 1 gün önce e-posta + uygulama içi hatırlatma. Süre dolunca yeni ekspertiz kilitlenir, geçmiş raporlar salt okunur kalır, KARAR-5 güvenlik uyarıları asla kilitlenmez.
6. **Mesleki belge:** İzinli biçimler JPEG/PNG/HEIC/PDF, boyut sınırı (öneri: 10 MB), MIME ve içerik doğrulaması, özel (public olmayan) depolama, yalnız admin erişimi, durum makinesi `beklemede -> onaylandı | reddedildi(gerekçe) -> yeniden yüklendi`. Belge kişisel veri içerir: KVKK aydınlatmasında amaç ve saklama süresi ayrıca belirtilir.
7. **2FA:** TOTP zorunlu kurulum adımı + 10 yedek kod; e-posta OTP ikincil yöntem; 2FA sıfırlama yalnız kimlik doğrulamalı destek akışıyla; başarısız deneme sınırı ve geçici kilit.
8. **Şifre:** Argon2id, minimum uzunluk ve sızdırılmış şifre kontrolü (yerel liste), şifre sıfırlama tek kullanımlık bağlantı ile.

## 5. Faz Planı ve Kabul Kriterleri

Her faz bitmeden sonrakine geçme. Her fazın sonunda kullanıcıya traceability tablosu sun: `madde -> durum (tamam/kısmi/eksik) -> kanıt`, ardından `ERTELENEN_KARARLAR.md` açık satırlarını hatırlat.

### F0. Proje Hijyeni ve Eskilik İspatı

1. Proje kökünde `git init`, kapsamlı `.gitignore` (`.env`, `*.db`, `build/`, `.venv/`, `local.properties`, `*.jks`, `keystore.properties`, ekran görüntüleri). İlk commit mevcut hâli olduğu gibi kaydeder (geri dönüş noktası).
2. **Eskilik ispatı (taşımadan önce zorunlu):** `mobile-app/`, `tablet-app/`, `web-saha-uygulamasi/` için her klasöre şu kanıtları içeren `docs/ARSIV_KANITI.md` hazırla:
   - Son değişiklik tarihleri (`stat`) ile aktif klasörlerin (`web-app/`, `android-app/`) karşılaştırması.
   - Referans taraması: Aktif kodda, sunucu yapılandırmasında (`saha-karar.service`, `Dockerfile`, `app.py` `StaticFiles` yolu) ve CI'da bu klasörlere yapılan **her** referans (`grep -rn`); sonuç sıfır olmalı.
   - Sunucuda bulunup bulunmadığı (DURUM.md 8.3'e göre sunucuda yalnız `backend-oracle`, `plugin`, `web-app` var; salt okunur SSH `ls` ile yeniden doğrula).
   - İşlev eşlemesi: eski klasördeki her ana işlevin aktif koddaki karşılığı (örnek: `mobile-app/src/api/oracleClient.ts` -> `android-app/.../OracleRepository.kt`). Karşılığı **olmayan** işlev varsa klasör "eski" değil "kısmen benzersiz" sayılır ve o işlev listelenir.
   - Proje kararlarıyla uyum: `DURUM.md` bölüm 8.5 ("Tek Web kaynağı web-app", Expo yerine Native Android kararı).
   - `web-saha-uygulamasi/.spacefast/space.json` yayınlanmış Spacefast alanına bağlı olduğundan, taşımanın yayındaki alanı etkileyip etkilemediği ayrıca belirtilir.
   Kanıt tablosunu kullanıcıya sun, **onay gelince** `git mv` ile `_arsiv/` altına taşı. Benzersiz işlev içeren dosyalar taşınmaz, işaretlenir.
3. Hedef klasör yapısı:
   ```
   backend/        (backend-oracle içeriği)
   engine/         (plugin/server, bağımsız Python paketi olarak)
   web/            (web-app)
   android/        (android-app)
   plugin/, skill/, protokol/  (değişmez)
   docs/           (tüm .md dokümanlar, ERTELENEN_KARARLAR.md, ARSIV_KANITI.md)
   _arsiv/         (kanıtla taşınan eski kod)
   ```
   Taşıma sonrası tüm import yolları, Dockerfile ve systemd yolları güncellenir.
4. GitHub Actions (ücretsiz dakikalar): `engine` testleri, `backend` testleri, web lint + test, Android `assembleDebug` + unit test.
5. `docs/ERTELENEN_KARARLAR.md` bölüm 4.2 satırlarıyla oluşturulur.
6. **Kabul:** CI'da tüm işler yeşil (`gh run list` kanıtı), mevcut 22 motor + 8 backend + 1 web testi geçiyor, `ARSIV_KANITI.md` kullanıcı tarafından onaylandı.

### F1. Backend Üretim Altyapısı (Test Ortamı, Ücretsiz Katman)

1. **Veri katmanı:** SQLAlchemy 2 + Alembic, PostgreSQL 16. Tablolar en az: `users`, `user_2fa`, `recovery_codes`, `plans`, `subscriptions`, `payments`, `registration_tokens`, `professional_documents`, `sessions`, `photos`, `evidence_k1`, `evidence_k2`, `reports` (sürümlü), `audit_log`, `consents`. Mevcut SQLite verisi için tek seferlik migration betiği ve geri dönüş adımı.
2. **Kimlik doğrulama:** Bölüm 4.4 kuralları 7-8. JWT (kısa ömürlü access + rotasyonlu refresh), roller `alici | emlakci | eksper | admin`, abonelik durumu `trial | active | expired | pending_payment | pending_registration | pending_document`. Tüm `/api/v1/*` uçları korumalı; `/health` açık. Başkasının oturumuna erişim 403.
3. **Abonelik ve yetki kapısı:** Her korumalı uçta rol + abonelik durumu + belge onayı birlikte kontrol edilir (tek merkezi bağımlılık fonksiyonu). Deneme süresi sunucu saatine göre hesaplanır, istemciye güvenilmez.
4. **Ödeme (sandbox):** Ödeme sağlayıcı soyutlama katmanı (`PaymentProvider` arayüzü) + iyzico sandbox uygulaması. Uçlar: `POST /api/v1/checkout` (paket seç, ödeme başlat), `POST /api/v1/payments/webhook` (imza doğrulamalı, idempotent), `POST /api/v1/registration/complete` (güvenli token ile). Kart verisi sunucudan geçmez (sağlayıcının barındırılan ödeme formu).
5. **E-posta servisi:** `EmailSender` soyutlaması; yerelde Mailpit, test sunucusunda ücretsiz katman sağlayıcı. Şablonlar: e-posta doğrulama, 2FA OTP, güvenli kayıt tamamlama bağlantısı, şifre sıfırlama, deneme bitiş hatırlatması, belge onay/red bildirimi.
6. **Mesleki belge:** `POST /api/v1/me/documents` (multipart, bölüm 4.4 kural 6), `GET /api/v1/admin/documents?status=beklemede`, `POST /api/v1/admin/documents/{id}/decision`. Belgeler özel depolamada, kısa ömürlü imzalı URL ile yalnız admin görür.
7. **Zamanlanmış işler:** Deneme bitiş hatırlatmaları, süresi dolan aboneliklerin durum geçişi, kullanılmamış token temizliği, KVKK kalıcı silme kuyruğu (APScheduler veya systemd timer).
8. **Güvenlik:** CORS yalnız web uygulaması kökeni; rate limit (giriş, 2FA, kayıt ve Vision uçları için ayrı sıkı limit); dosya boyutu ve MIME kontrolü; yapılandırılmış JSON log (PII maskeli); güvenlik başlıkları.
9. **Dosya saklama:** Fotoğraflar ve belgeler OCI Object Storage Always Free veya yerel şifreli dizinde; DB'de yalnız anahtar ve SHA-256.
10. **HTTPS (alan adı olmadan):** Nginx ters vekil + Let's Encrypt, ad olarak `api.92-6-72-58.sslip.io` ve `app.92-6-72-58.sslip.io` (onaylı). Uvicorn yalnız `127.0.0.1` dinler, `--workers 2`. Alan adı alınınca yalnız Nginx ve yapılandırma değişecek şekilde kurgula (EK-01).
11. **Geocoding:** Adres -> koordinat (Nominatim, kullanım politikasına uygun hız ve önbellek).
12. **Eksper onay akışı (Referee):** `GET /api/v1/review-queue`, `POST /api/v1/sessions/{id}/review` (onayla / düzelt / reddet + gerekçe); yalnız belge onaylı `eksper`.
13. **Rapor:** Sunucu taraflı PDF, rapor numarası, QR kod ve `GET /verify/{report_id}` doğrulama sayfası.
14. **KVKK:** `POST /api/v1/consents`, `GET /api/v1/me/export`, `DELETE /api/v1/me` (yumuşak silme + zamanlanmış kalıcı silme). Aydınlatma metni, üyelik sözleşmesi, mesafeli satış sözleşmesi sürümlü ve taslak olarak işaretli (EK-10).
15. **Staging:** Prod'dan ayrı port veya alt ad (`staging-api.92-6-72-58.sslip.io`).
16. **Kabul:** OpenAPI 3.1 sözleşmesi `docs/openapi.json` olarak donduruldu ve şu testler geçti: kayıt -> e-posta doğrulama -> 2FA -> deneme aktif; deneme 7 gün sonra `expired` (zaman sahteleme ile); deneme içinde yükseltme; sandbox ödeme webhook ile meslek paketi -> güvenli bağlantı -> kayıt tamamlama; sahte/imzasız webhook reddedildi; aynı webhook iki kez gelince tek abonelik; belge yüklenmeden eksper yetkisi 403; admin onayı sonrası 200; yetkisiz 401, başka kullanıcı 403, limit aşımı 429; geçerli K1 setinde KARAR-1, eksik K1'de VERİ YETERSİZ, acil durumda KARAR-5 (deneme süresi dolmuş hesapta dahil); HTTPS sertifikası doğrulandı.

### F2. Web Nihai Ürün (`web/`)

1. Kod düzeni: ES modülleri (`api.js`, `auth.js`, `billing.js`, `documents.js`, `session.js`, `capture.js`, `report.js`, `review.js`, `admin.js`, `ui/`), API tabanı yapılandırmadan okunur. "Akıllı Saha (02)" tasarım dili korunur.
2. **Üyelik ekranları:** paket karşılaştırma; kayıt (e-posta, şifre, sözleşme onayları); e-posta doğrulama sonucu; 2FA kurulumu (QR + yedek kod indirme) ve 2FA giriş; şifremi unuttum; ödeme sonucu (başarılı / başarısız / beklemede); güvenli bağlantı ile kayıt tamamlama; deneme sayacı (üst çubukta kalan gün) ve "Hesabı Yükselt"; süresi dolmuş hesap ekranı.
3. **Mesleki belge ekranı:** resim (JPEG/PNG/HEIC) veya PDF seçme, önizleme, yükleme ilerlemesi, durum (beklemede / onaylandı / reddedildi + gerekçe + yeniden yükle). Mobil tarayıcıda `<input accept="image/*,application/pdf" capture="environment">` ile kamera seçeneği (iOS Safari dahil).
4. **Ürün ekranları:** panel (oturum geçmişi, filtre, arama), yeni ekspertiz sihirbazı, kanıt toplama (AI Önerisi kartları + onay/düzelt), K1 ölçüm formu, rapor (L2/L3 role göre, dil, PDF, paylaş, QR), eksper onay kuyruğu, profil, güvenlik (2FA yönetimi), abonelik, veri silme.
5. **Admin paneli (web, yalnız `admin`):** belge inceleme kuyruğu (belge görüntüleyici + onay/red gerekçesi), paket/fiyat yönetimi, kullanıcı ve abonelik listesi, ödeme kayıtları, audit log görüntüleme.
6. Her ekranda boş, yükleniyor, hata ve çevrimdışı durumları.
7. PWA: manifest, service worker, çevrimdışı fotoğraf kuyruğu (IndexedDB). Ödeme ve 2FA ekranları çevrimdışı önbelleğe alınmaz.
8. Erişilebilirlik WCAG 2.2 AA.
9. Tanıtım sayfası, paketler, gizlilik politikası, KVKK aydınlatma, üyelik ve mesafeli satış sözleşmesi sayfaları (taslak damgalı).
10. **Kabul:** Playwright E2E: (a) deneme kaydı -> 2FA -> ekspertiz -> L2 PDF, (b) deneme -> yükselt -> sandbox ödeme -> Eksper -> belge yükle -> admin onay -> L3 rapor, (c) ziyaretçi -> Emlakçı ödeme -> e-postadaki güvenli bağlantı (Mailpit) -> kayıt tamamlama. 390/768/1440 her sayfa ekran görüntüsü incelendi; 0 konsol hatası; Lighthouse erişilebilirlik 90+.

### F3. Android Nihai Ürün (`android/`)

1. **Mimari:** `MainScreen.kt` (1.961 satır) ekran bazında bölünür: `auth/` (giriş, 2FA, kayıt), `subscription/`, `documents/`, `home/`, `newinspection/`, `capture/`, `measurement/`, `report/`, `review/`, `settings/`. Her ekran için ayrı ViewModel, UDF, `UiState` sealed sınıfları.
2. **Katmanlar:** Hilt DI; Retrofit + OkHttp + kotlinx.serialization (OpenAPI'den üretilen modeller); `HttpURLConnection` kodu kaldırılır; var olmayan `/plan/upload` çağrısı temizlenir.
3. **Kimlik:** E-posta + şifre + 2FA (TOTP kodu girişi, yedek kod, e-posta OTP); token'lar Keystore destekli şifreli depolamada; refresh OkHttp Authenticator ile; isteğe bağlı biyometrik kilit (yalnız uygulama açılışı için, 2FA yerine geçmez).
4. **Üyelik:** Deneme kaydı uygulama içinden yapılabilir. **Ödeme Android uygulaması içinde alınmaz** (EK-05): "Hesabı Yükselt" ve meslek paketi kaydı test aşamasında kullanıcıyı web ödeme sayfasına yönlendirir, ödeme ve kayıt tamamlandıktan sonra uygulama abonelik durumunu sunucudan yeniler. Bu yaklaşımın Google Play politikasına uygunluğu Play yayınından önce yeniden değerlendirilecek; bu not `ERTELENEN_KARARLAR.md` EK-05'te kalır.
5. **Mesleki belge (kamera):** CameraX ile belge çekimi (kenar çerçevesi rehberi, netlik ve ışık uyarısı, yeniden çek), alternatif olarak galeri/dosyadan resim veya PDF seçimi; yükleme durumu ve red gerekçesi gösterimi.
6. **Offline-first:** Room (oturum, fotoğraf kuyruğu, K1, rapor önbelleği) tek doğruluk kaynağı; WorkManager ile senkron kuyruğu; çakışmada sunucu kazanır ve kullanıcıya bildirilir. Abonelik süresi dolmuşsa çevrimdışı kuyruk yeni ekspertiz başlatmaz.
7. **Konum:** API 30+ `LocationManager.getCurrentLocation()` veya Fused Location; doğruluk göstergesi; alınamazsa net hata ve tekrar dene.
8. **Kamera (saha):** CameraX çekiminde EXIF ve SHA-256 cihazda hesaplanır; sıkıştırma; fotoğraf türü rehber çerçevesi.
9. **Tablet:** 600dp+ için iki bölmeli düzen ve stylus plan çizim masası korunur.
10. **Yapılandırma:** `dev`, `staging`, `prod` flavor; `BuildConfig.API_BASE_URL` (`sslip.io` adları); cleartext tamamen kapalı (yalnız `dev` flavor'da `10.0.2.2`).
11. **Dağıtım (Play hesabı olmadan):** R8 açık, imzalama `keystore.properties` ile (anahtar deposu yedeği kullanıcıya teslim edilir, kaybı geri dönüşsüzdür), `assembleRelease` ile imzalı APK + `bundleRelease` ile AAB (ileride Play için hazır). Test dağıtımı Firebase App Distribution (ücretsiz) veya doğrudan APK. Uygulama içi "yeni sürüm var" kontrolü sunucudaki sürüm ucundan.
12. **Play hazırlığı (yükleme yapılmadan):** Kamera ve konum izin gerekçe ekranları, `docs/play-data-safety.md` veri envanteri (mesleki belge dahil), gizlilik politikası URL'si, hedef SDK 36.
13. **Test:** ViewModel ve Room DAO unit testleri, Compose UI testleri (giriş + 2FA, belge çekimi, ekspertiz akışı), uçak modu senaryosu.
14. **Kabul:** İmzalı release APK fiziksel cihaza kuruldu; deneme kaydı + 2FA uygulama içinden tamamlandı; "Hesabı Yükselt" web ödemesine gidip dönüşte rol güncellendi; belge kamerayla çekilip yüklendi ve admin onayı sonrası eksper ekranları açıldı; uçak modunda fotoğraf ve K1 girilip bağlantı gelince otomatik senkron kanıtlandı; telefon ve tablet emülatöründe her ekranın görüntüsü incelendi.

### F4. QA, Güvenlik ve Test Yayını

1. Uçtan uca senaryo seti: K1 eksik, konum uyuşmazlığı, geçersiz ölçüm (422), KARAR-5 acil (süresi dolmuş hesap dahil), eksper düzeltmesi, rapor doğrulama QR, veri silme, deneme bitişi, ödeme başarısız, ödeme başarılı ama kayıt yarım kaldı, belge reddi ve yeniden yükleme, 2FA kaybı ve yedek kodla giriş.
2. `mobile-agent-testers` deposu (`onderkygz/saha-karar-testers`) ile Android ajan testi.
3. Güvenlik: bağımlılık taraması (`pip-audit`, Gradle dependency check), OWASP API Top 10 ve ASVS kimlik doğrulama bölümü kontrol listesi, sır taraması, webhook sahteleme testi, token yeniden kullanım testi.
4. KVKK dokümanları taslakları: aydınlatma metni (mesleki belge dahil), açık rıza metni, saklama-imha politikası, VERBİS gerekliliği değerlendirmesi (hukuki onay kullanıcıda, EK-10).
5. Test yayını: web `sslip.io` üzerinde HTTPS ile canlı (onaylı), Android imzalı APK test kullanıcılarına dağıtıldı, izleme ve geri alma planı yazıldı.
6. **Kabul:** Tüm senaryolar geçti, kritik/yüksek güvenlik bulgusu yok, test kullanıcıları web ve Android'de uçtan uca akışı tamamladı, `ERTELENEN_KARARLAR.md` güncel ve kullanıcıya sunuldu.

### F5. Kapsam Dışı (Bu Görevde Yapma)

Native iOS uygulaması (EK-06), canlı ödeme (EK-03), Google Play yükleme (EK-04), agentik System 1/System 2 mimarisi, YOLO tabanlı cihaz üstü tespit, WebSocket canlı akış. Bunlar `docs/gelecek-yol-haritasi.md` ve `ERTELENEN_KARARLAR.md` içinde not edilir.

## 6. Teslim Formatı

Her faz sonunda kullanıcıya şu formatta rapor ver:

1. **İlk satır:** Faz sonucu (tamam / kısmi / engellendi) ve tek cümle gerekçe.
2. **Traceability tablosu:** plan maddesi -> durum -> kanıt (komut çıktısı, test sayısı, ekran görüntüsü yolu).
3. **Değişen dosyalar listesi.**
4. **Onay bekleyen işlemler** (prod, taşıma, ücretli servis).
5. **Kalan riskler ve açık maddeler** (yumuşatmadan).
6. **Ertelenen Kararlar Hatırlatması:** `docs/ERTELENEN_KARARLAR.md` içindeki açık satırlar ve tetikleyicisi yaklaşanlar.
7. **Araç şeffaflığı:** kullanılan araçlar ve kullanılmayan ilgili araçlar ile nedeni.

Tek bir madde `kısmi` veya `eksik` ise "tamamlandı" deme; önce eksikliği açıkça raporla.
