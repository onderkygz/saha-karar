# Saha Karar: Birleşik İcra Planı ve Ajan Görev Talimatı (Faz A, Faz B, Faz C)

**Sonuç:** Bu belge, `web/index.html` (web ana sayfası) kesin olarak kapsam dışı tutularak; (1) Web Panel hizalama ve AI Önerisi HITL tam düzenleme arayüzünü (**Faz A**), (2) canlı web uçtan uca ve `GEOFENCE_MODE=strict` doğrulamasını (**Faz B**) ve (3) Android yerel Panel tasarımı, imzalı APK, fiziksel cihaz testi ile eski `8080` kapatma kapısını (**Faz C**) tek bir icra emrinde birleştirir.

**Versiyon:** 1.0
**Tarih:** 26.12.2026
**Tek Kaynak Referanslar:**
- Deterministik Panel Akışı (6 Diyagram): `docs/PANEL_MUSTERI_DENEYIMI_DIYAGRAMI.md`
- Canlı Ölçüm Aletleri ve HITL Referans Tasarımı: `docs/saha-karar-uygulama-prototipi.html`
- Proje Anlık Durumu: `DURUM.md` (Bölüm 17)
- Ertelenen Kararlar: `docs/ERTELENEN_KARARLAR.md`
- Mevcut UX Sözleşmesi: `docs/UX_MIMARISI_VE_KOMPONENT_HARITASI.md`

---

## 1. Kesin Kapsam Sınırı ve Değişmez Sistem Kuralları

### Kesin Yasak (Kapsam Dışı)
- **`web/index.html` (web ana sayfası / landing) ve buna bağlı vitrin görsel/metin düzenlemeleri bu görevde KESİNLİKLE YAPILMAYACAKTIR.** Ana sayfa en son ayrı fazda (Faz D) ele alınacaktır.
- Ertelenen ticari kararlar bu fazda değiştirilmez: özel alan adı (`EK-01`), gerçek POS (`EK-03`), Google Play hesabı (`EK-06`).

### Değişmez Ürün ve Güvenlik Kuralları (İhlali Görevi Durdurur)
1. `engine/decision_engine.py` içindeki deterministik `KARAR-1..6` kurallarına testle kanıtlanmış bir bug olmadan dokunma.
2. `KARAR-5` acil can güvenliği uyarısı (aktif elektrik çarpması, yanık kokusu/kıvılcım, ıslak hacimde açık 230V) kapatılamaz, atlanamaz ve hiçbir abonelik/deneme kilidi (paywall) arkasına konmaz.
3. K1 fiziksel ölçümü (`earth_resistance_ohm`, `meger_insulation_mohm`, `rcd_test_result`, ayrıca TN sistemde `loop_impedance_zs_ohm`, IT sistemde `imd_verified`) tamamlanmadan asla `KARAR-1 (GÜVENLİ)` üretilmez.
4. **HITL 5 Kuralı:** AI K2 çıktısı daima `AI Önerisi` rozetiyle sunulur; gerekçe tek tıkla açılır (Accordion); insan onayı olmadan kesinleşmez; düzenleme eski ve yeni değeri yan yana izler; her işlem `audit_log` tablosuna yazılır.
5. Mesleki belge admin tarafından onaylanmadan `emlakci` ve `eksper` yetkileri (`L3`, `review.html`, çoklu portföy) `403` ile kilitli kalır.
6. Her raporda ve PDF çıktısında zorunlu yetki sınırı kaydı ("belgesel/teknik uzman görüşüdür; resmi mahkeme bilirkişi raporu, sertifika veya canlı çalışma yetkisi değildir") korunur.
7. Açık onay olmadan `git push`, canlı Oracle deploy (`92.6.72.58`), `.env` değişikliği, servis restart veya `saha-karar.service` (port `8080`) kapatma işlemi yapılmaz. Asla `rm -rf` kullanılmaz.

---

## 2. Faz A: Web Panel Kod Hizalama ve AI Önerisi HITL Tam Düzenleme UI

Referans: `docs/PANEL_MUSTERI_DENEYIMI_DIYAGRAMI.md` Diyagram 1, 2, 3 ve 8. bölüm.

### A1. Rapor Sorgu Parametresi Hizalama
- `web/js/dashboard.js` satır 57 `/report.html?session_id=...` yerine kanonik `/report.html?session=...` üretmeli.
- `web/report.html` hem `params.get('session')` hem de geriye dönük uyumluluk için `params.get('session_id')` değerini okumalı.

### A2. Panel Rol ve Abonelik Bazlı Navigasyon (`web/dashboard.html`, `web/js/dashboard.js`)
- `GET /api/v1/auth/me` yanıtındaki `role`, `document_status` ve `subscription_status` alanlarına göre:
  - `Hakem Kuyruğu` (`/review.html`) bağlantısı yalnız belge onaylı `eksper` veya `admin` rollerinde görünür olacak.
  - `Admin Panel` (`/admin.html`) bağlantısı yalnız `admin` rolünde görünür olacak.
  - `subscription_status == expired` durumunda `Yeni Ekspertiz` CTA'sı kilitlenip `Paket Yükselt` (`/pricing.html`) gösterilecek; geçmiş okuma ve `KARAR-5` acil güvenlik uyarısı erişilebilir kalacak.
- `#sessionHistory` listesinde `loading` (iskelet), `empty` (açıklama + CTA), `error` (`Tekrar Dene` butonu) ve `data` durumları eksiksiz çalışacak.

### A3. `web/new-inspection.html` Deterministik 4 Adım + AI HITL + Canlı Ölçüm Aletleri
- **Adım 1 (Ön Kontrol, Adres ve Geofence):**
  - `KARAR-5` acil belirti kontrol kutuları ekle: aktif elektrik çarpması, yanık kokusu veya kıvılcım, ıslak hacimde açık 230V. Herhangi biri seçildiğinde akış anında durmalı, puanlama yapılmamalı ve kapatılamayan kalın kırmızı çerçeveli acil enerji kesme kartı gösterilmeli.
  - `KARAR-6` kapsam dışı talep kontrolü ekle (`OUT_OF_SCOPE_DOMAINS`).
  - Tesis bilgileri + `POST /api/v1/sessions` + Geocoding + GPS (`POST /api/v1/sessions/{id}/location`). `strict` modda `LOCATION_MISMATCH` dönerse Adım 2 bloke edilmeli; `test_bypass` modda `TEST_MODE_LOCATION_UNVERIFIED` damgası açıkça gösterilmeli.
- **Adım 2 (Fotoğraf, Vision K2 ve HITL 5 Kuralı):**
  - `submit` işleyicisi gerçek `POST /api/v1/sessions/{id}/vision/upload` çağrısını yapmalı (mevcut atlama hatası giderilmeli).
  - İstemci tarafı dosya doğrulaması: maks. 10 MB, yalnız `JPEG/PNG/PDF`, görsel veya dosya adı+boyut önizlemesi, SHA-256 özeti. Geçersiz dosyada `invalid` durumunda formda kal.
  - Dönen her K2 bulgusu için:
    - `AI Önerisi` rozeti,
    - Tek tıkla açılır gerekçe (`Accordion`),
    - **Onayla / Düzelt / Reddet** kontrolleri,
    - `Düzelt` seçildiğinde **eski değer -> yeni değer** yan yana izleme alanı,
    - Zorunlu insan kararı verilmeden Adım 3'e geçiş kilidi,
    - Onay/düzeltme/red kararının backend'e / `audit_log` kaydına işlenmesi (eksik uç varsa minimum backend desteği ekle ve test et).
- **Adım 3 (Canlı K1 Ölçüm Aletleri ve 422 Kilidi):**
  - `docs/saha-karar-uygulama-prototipi.html` görsel referansına uygun olarak canlı güncellenen **Ohm göstergesi**, **Meger barı** ve **RCD metre** arayüzünü entegre et.
  - Şebeke tipine göre koşullu zorunlu alanlar: `TN / TN-S / TN-C-S` için `loop_impedance_zs_ohm`, `IT` için `imd_verified`.
  - `422 INVALID_MEASUREMENT` yanıtında formda kal, hatalı alanları vurgula (`KARAR-4 GEÇERSİZ ÖLÇÜM`).
- **Adım 4 (Karar ve Rapor):**
  - `KARAR-1..6` kartı, 0-100 skor göstergesi, konum damgası, zorunlu yetki sınırı kaydı ve `Tam Raporu Görüntüle` (`/report.html?session={id}`) bağlantısı.
- **5 Kritik UI Kuralı:** Her formda `#Error/#Success/#Loading` (`role="alert"` / `role="status"`), her listede 4 durum, her butonda `disabled` ve `loading` durumu, `KARAR-1..6` semantik renkleri, 10 MB dosya önizlemesi.

### A4. Faz A Doğrulama ve Onay Kapısı
1. Tüm `web/js/*.js` dosyalarında `node --check` 0 hata.
2. `web/test_report_session_reset.js` PASS.
3. Backend ve engine testleri (`pytest`) %100 yeşil.
4. `git push` öncesi kullanıcıdan açık onay al -> push sonrası `gh run list --limit 5` ve `gh run view <id>` ile **4/4 CI job yeşil** doğrula.
5. Canlı Oracle (`92.6.72.58`, `saha-karar-new.service`) deploy öncesi yedek + geri alma planıyla **ayrı kullanıcı onayı** al. (Eski `saha-karar.service` port `8080` bu fazda kapatılmaz.)

---

## 3. Faz B: Canlı Web Uçtan Uca Testi ve `GEOFENCE_MODE=strict` Doğrulaması

Hedefler: `https://app.92-6-72-58.sslip.io/` ve `https://api.92-6-72-58.sslip.io/`.

### B1. Zorunlu Canlı Test Senaryoları (Ekran Görüntüsü Kanıtlı)
1. **Kayıt, Giriş ve Panel Yükleme:** 7 günlük Alıcı Deneme kaydı (`register.html`) -> giriş (`login.html`) -> `dashboard.html` yüklenmesi (`0` JS konsol hatası, `0` yatay taşma).
2. **`KARAR-5` Acil Veto Testi:** Adım 1'de acil belirti işaretlendiğinde puanlamanın durduğu, kapatılamaz kırmızı uyarının göründüğü ve paywall dışında çalıştığı ekran görüntüsüyle kanıtlanır.
3. **`GEOFENCE_MODE=strict` Doğrulaması:**
   - Mevcut canlı servisin `/health` çıktısındaki `geofence_mode` değeri kaydedilir.
   - `strict` modda uzak koordinat gönderildiğinde `LOCATION_MISMATCH` döndüğü ve görsel taramanın bloklandığı doğrulanır.
   - Canlı sunucu geçici olarak `test_bypass` modundaysa `TEST_MODE_LOCATION_UNVERIFIED` damgasının kullanıcıya açıkça gösterildiği kanıtlanır ve üretim öncesi `strict` geçişi kullanıcı onayına sunulur.
4. **Fotoğraf, HITL ve K1 Akışı:**
   - `>10 MB` veya geçersiz MIME dosyanın istemci/sunucu tarafından reddi.
   - Geçerli JPEG yükleme -> `vision/upload` -> `AI Önerisi` rozeti -> gerekçe açılımı -> `Düzelt` (eski -> yeni iz) -> onay.
   - Geçersiz K1 değeriyle `422` kontrolü -> geçerli K1 ölçümüyle deterministik `KARAR-1..4` sonucu.
5. **Rapor, PDF ve QR Doğrulama:** `dashboard.html` geçmiş listesinden Rapor linkine tıklama -> `report.html` açılması -> PDF indirme -> `/verify/{report_number}` kamusal doğrulama sayfasında orijinallik ve yetki sınırı kaydı.
6. **Rol Güvenliği:** Alıcı hesabıyla `admin.html` ve `review.html` erişiminde `403` koruması ve UI'da gizli olmaları; belge onaysız `emlakci`/`eksper` yetki kilidi (`documents.html` yönlendirmesi).

### B2. Faz B Kabul Kriteri
- Tüm 6 senaryo: `0` konsol hatası, `0` kırık bağlantı, her adım için alınmış ve `read_file` ile görsel denetimden geçmiş ekran görüntüsü kanıtı.
- Eksik veya başarısız tek senaryo varsa Faz C'ye geçmeden önce hata düzeltilir.

---

## 4. Faz C: Android Panel Tasarımı, İmzalı Sürüm, Fiziksel Cihaz ve 8080 Kapatma Kapısı

Referans: `docs/PANEL_MUSTERI_DENEYIMI_DIYAGRAMI.md` Diyagram 2 ve Diyagram 6.

### C1. Android Yerel Panel Tamamlama (Ajan İcrası)
- **Kapsam:** Web ana sayfası Android'e taşınmaz; yalnız Panel ekranının Jetpack Compose yerel tasarımı tamamlanır.
- `NavigationKeys.kt` ve `Navigation.kt` genişletmesi:
  - Oturumlarım (çevrimdışı kuyruk + filtre + rapor görüntüleme),
  - Yeni Ekspertiz (4 adımlı yerel sihirbaz: `KARAR-5` ön kontrol, GPS, kamera/galeri + 10 MB önizleme + HITL eski->yeni, canlı K1 ölçüm girişleri, sonuç kartı),
  - Belgelerim (`DocumentsRoute`, kamera/dosya yükleme ve red gerekçesi),
  - Hakem Kuyruğu (yalnız belge onaylı `eksper` ve `admin` için görünür),
  - Profil / 2FA / KVKK + `ACTION_VIEW` harici tarayıcı ile paket yükseltme.
- `OfflineDatabase` + `SyncWorker` çevrimdışı durum rozetlerinin (`PENDING_SYNC`, `SYNC_NEEDS_USER_ACTION`, `RETRY_SCHEDULED`, `SYNCED`) Panel üst çubuğunda görünür hale getirilmesi.
- **Derleme ve Test Doğrulaması:**
  - Sistemde Java 8 varsayılan olabilir; şu komut kullanılır:
    `JAVA_HOME="/opt/homebrew/opt/openjdk@17" ./android/gradlew -p android :app:assembleDevDebug :app:testDevDebugUnitTest`
  - iCloud kaynaklı `* 2.xml` çakışması olursa `./android/gradlew -p android :app:clean` çalıştır (asla `rm -rf`).
  - Beklenen sonuç: `BUILD SUCCESSFUL` ve tüm birim testleri yeşil.

### C2. İmzalı Sürüm ve Fiziksel Cihaz Testi (Kullanıcı Donanım Kapısı)
1. **Keystore oluşturma (yerelde, Git'e asla eklenmez):**
   `keytool -genkey -v -keystore android/saha-karar.jks -alias saha-karar -keyalg RSA -keysize 2048 -validity 10000`
2. **`android/keystore.properties` (`.gitignore` içinde olduğu doğrulanır):**
   `storeFile=saha-karar.jks`, `storePassword=<SIFRE>`, `keyAlias=saha-karar`, `keyPassword=<SIFRE>`.
3. **İmzalı release APK üretimi:**
   `JAVA_HOME="/opt/homebrew/opt/openjdk@17" ./android/gradlew -p android :app:assembleProdRelease`
4. **Fiziksel cihaz test listesi (her madde EVET olmalı):**
   - APK kurulumu ve açılışta çökme yok.
   - E-posta + şifre (+ 2FA açıksa TOTP) girişi ve oturum yenileme (`TokenAuthenticator`).
   - GPS konum doğrulama + kamera ile pano fotoğrafı çekme (10 MB doğrulama).
   - **Uçak Modu (Offline) Testi:** İnternet kapalıyken ekspertiz taslağı + fotoğraf + K1 girişi `PENDING_SYNC` rozetiyle kaydedilir.
   - Uçak modu kapatıldığında `SyncWorker` otomatik senkronize eder (`SYNCED`).
   - Aynı oturum ve rapor canlı web panelde (`https://app.92-6-72-58.sslip.io/`) eksiksiz görünür.

### C3. Eski `8080` Servisi Kapatma Kapısı (Yalnız C2 Yeşil Sonrası + Ayrı Kullanıcı Onayı)
- **Ön Koşul:** Faz B (canlı web E2E) VE Faz C2 (fiziksel cihaz imzalı APK + uçak modu senkron) %100 yeşil olmalı.
- Kullanıcının **ayrı ve açık onayı** alındıktan sonra:
  1. `sudo systemctl stop saha-karar.service && sudo systemctl disable saha-karar.service`
  2. OCI Console Security List üzerinden port `8080` kuralı kaldırılır (`22`, `80`, `443` ve ICMP kurallarına dokunulmaz).
  3. `https://api.92-6-72-58.sslip.io/health` ve `https://app.92-6-72-58.sslip.io/` yeniden doğrulanır.

---

## 5. En Sona Bırakılan Ayrı Faz (BU TALİMATTA UYGULANMAYACAK)

| Faz | Kapsam | Durum |
| :--- | :--- | :--- |
| **Faz D** | `web/index.html` (web ana sayfası / landing) tasarım ve içerik güncellemesi | En son yapılacak (kapsam dışı) |
| **EK-01 / EK-03 / EK-06** | Özel alan adı, gerçek POS (`iyzico`/`Stripe`), Google Play hesabı | `docs/ERTELENEN_KARARLAR.md` |

---

## 6. Red-Team, Geri Alma (Rollback) Senaryoları

| # | Risk / Kırılma Senaryosu | Önlem / Geri Alma Kuralı |
| :- | :--- | :--- |
| 1 | Ajanın `web/index.html` dosyasına kazara dokunması | Push öncesi `git diff --name-only` kontrolü; `web/index.html` varsa geri al. |
| 2 | Canlı deploy sonrası `500` veya Nginx hatası | Deploy öncesi yedekten geri dön, `systemctl restart saha-karar-new.service`, `/health` doğrula. |
| 3 | `GEOFENCE_MODE=strict` geçişinin testleri kilitlemesi | Önce test koordinatıyla doğrula; canlı kullanıcı akışı kırılırsa env yedeğiyle geri al ve raporla. |
| 4 | `422` veya `403` alan çevrimdışı Android kaydının kaybolması | `SyncWorker` kaydı sessizce silmez; `SYNC_NEEDS_USER_ACTION` durumuna alıp kullanıcı düzenlemesine bırakır. |
| 5 | iCloud/Desktop kaynaklı Android `* 2.xml` build hatası | `./android/gradlew -p android :app:clean` ile temizle; asla `rm -rf` kullanma. |
| 6 | Eski `8080` servisinin erken kapatılması | Faz B ve Faz C2 kanıtları ve ayrı kullanıcı onayı olmadan `saha-karar.service` durdurulmaz. |
| 7 | Keystore veya `.env` bilgisinin Git'e sızması | Commit öncesi `git status` ve `git diff --cached --name-only`; `*.jks` ve `keystore.properties` asla commit edilmez. |

---

## 7. Ajan Teslim Raporu Şablonu (Her Faz Sonunda Zorunlu)

Her faz bitiminde `DURUM.md` güncellenir ve aşağıdaki tablo doldurulur:

| Faz / Alt Madde | Değişen Dosyalar | Çalıştırılan Doğrulama Komutu / Test | Sonuç / Kanıt | Kalan Risk / Onay Bekleyen |
| :--- | :--- | :--- | :--- | :--- |
| A1-A3 (Web Panel + HITL) | | `node --check`, `test_report_session_reset.js`, `pytest` | | Push / Deploy onayı |
| B1 (Canlı Web E2E + Geofence) | | Tarayıcı E2E + ekran görüntüleri (`read_file`) | | `strict` mod kararı |
| C1 (Android Panel) | | `:app:assembleDevDebug :app:testDevDebugUnitTest` | | Cihaz testi |
| C2-C3 (İmzalı APK + 8080) | | `:app:assembleProdRelease` + fiziksel cihaz | | 8080 kapatma onayı |
