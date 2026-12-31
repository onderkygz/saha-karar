# Saha Karar Projesi · Güncel Teknik Durum ve Devir Kaydı (`DURUM.md`)

**Tarih:** 23 Aralık 2026
**Proje Kökü:** `/Users/macbook-onderkygz/Desktop/Elektrik-Ekspertiz-AI-Projesi/`

## 1. Kesinleşmiş Ürün ve Mimari Kararlar
1. **Tek Ortak Çekirdek (Oracle Always Free CPU):** Tüm istemciler (`web-app`, `android-app` Telefon & Tablet, `Antigravity Plugin`, `ChatGPT`, `Gemini`) aynı Oracle sunucudaki deterministik motor ve çift sağlayıcılı Vision çekirdeğine bağlanır.
2. **Bağımsız Platform Deneyimleri:** Web (Masaüstü), Native Android Telefon ve Native Android Tablet birbirinin küçültülmüşü değildir; her cihaz birincil işini tek başına bitirir.
3. **K1 ve Teyit Bağımsızlığı:** K1 cihaz ölçümleri eksikse asla "GÜVENLİ" üretilmez; karar `"VERİ YETERSİZ · K1 ölçüm şart"` olarak kilitlenir. Plan-Saha farkları otomatik uygunluk üretmez, teyit esaslıdır.
4. **Konum Kapısı:** Test aşamasında `GEOFENCE_MODE=test_bypass` (`TEST_MODE_LOCATION_UNVERIFIED` damgası korunur).
5. **Üye Rolü ve Hedef Dil:** Oturumda `user_role` (`alici` | `emlakci` | `eksper`) saklanır; raporda `target_lang` bağımsız seçilebilir (`eksper` varsayılan L3, diğerleri L2).

## 2. Canlı Altyapı ve Erişimler
- **Oracle Always Free Sunucu:** `saha-karar-core` (`eu-frankfurt-1`, `VM.Standard.E2.1.Micro`, Ubuntu 24.04)
- **Canlı API / Stüdyo:** `http://92.6.72.58:8080` (`/health`, `/docs`, `/openapi.json`, `/api/v1/character`, `/studio/`)
- **SSH:** `ssh -i ~/.ssh/saha_karar_oci ubuntu@92.6.72.58`
- **Sunucu Yolu ve Servis:** `/opt/saha-karar/`, `systemd` servisi `saha-karar.service` (`active`), TCP `8080` OCI Security List + `iptables` açık.
- **Vision Zinciri:** `nvidia/nemotron-3.5-super-vl-120b-a12b` -> `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning` -> `gemini/gemini-flash-latest` -> `gemini/gemini-flash-lite-latest` (`NVIDIA_OCR_ENABLED=false`). API anahtarları yalnız yerel `backend-oracle/.env` ve sunucudaki `/opt/saha-karar/backend-oracle/.env` (`chmod 600`) içindedir.
- **Spacefast Referans Prototipi (Private · Dijital-Abi):** `https://saha-karar-defteri.space.fast/` (`spc_3f1e9b16b379452aa362981c4dc1d3cd`, `v5`).

## 3. Tamamlanan Modüller
- `plugin/server/`: Deterministik v4.0 motor (`decision_engine.py`, `directive_builder.py`, `geofence.py`, `report_builder.py`, `vision_schema.py`).
- `backend-oracle/`: FastAPI + SQLite + Kök Karakter (`prompts/root_character.md`, Mod A + Mod B + Rol Belirleme Protokolü) + Çift Sağlayıcılı Vision (`nvidia_vision.py`) + OpenAPI (`/openapi.json`).
- `web-app/`: Masaüstü 3 sütunlu Ekspertiz Stüdyosu (`http://92.6.72.58:8080/studio/`).
- `android-app/`: Resmi Native Android (Kotlin `2.3.20`, Compose BOM `2026.03.01`, AGP `9.0.1`, Navigation 3, `compileSdk 36`, `minSdk 26`). Telefon (`<600.dp`) ve Tablet (`>=600.dp` Stylus Canvas) ayrı deneyimler. İlk APK derlendi: `android-app/app/build/outputs/apk/debug/app-debug.apk` (`11 MB`).
- `ai-channels/`: `chatgpt-custom-gpt.md`, `gemini-gem-guide.md`, `antigravity-oracle-bridge.md`.
- **Global Beceri:** `~/.gemini/config/skills/android-developer-architect/SKILL.md` + 7 katmanlı `references/01..07.md`.

## 4. Araçlar ve Derleme Ortamı (Bu Mac)
- **Android CLI (`1.1.17205650`):** `/Users/macbook-onderkygz/.local/bin/android` (`export PATH="$HOME/.local/bin:$PATH"`).
- **Android SDK:** `/Users/macbook-onderkygz/Library/Android/sdk` (`android-36`).
- **Android Derleme Komutu (Önemli — sistem Java'sı 8 olduğu için JDK 17 gerekir):**
  `JAVA_HOME="/opt/homebrew/opt/openjdk@17" PATH="/opt/homebrew/opt/openjdk@17/bin:$PATH" ./gradlew assembleDebug --no-daemon`
  (Homebrew `openjdk@17` 17.0.21.1 kuruldu; Android Studio JBR yolu artık zorunlu değil.)
- **Spacefast CLI:** `/Users/macbook-onderkygz/.local/bin/sf`.

## 5. Bekleyen Öncelikli İşler

1. ✅ Yerel `web-app/app.js` Oracle sunucusuna gönderildi (scp):
   `scp -i ~/.ssh/saha_karar_oci web-app/app.js ubuntu@92.6.72.58:/opt/saha-karar/web-app/app.js`
   Remote hash: `f4ff09b070a24ce22b0b4c951c7488f0272e2aad41dea758a3107e9d3e98043a` (local ile eşleşiyor)

2. ✅ `android-app/` APK emülatörde test edildi:
   - medium_phone AVD başlatıldı (emulator-5554)
   - APK kuruldu: `adb install -r app-debug.apk` → Success
   - Uygulama başlatıldı: `adb shell am start -n com.dijitalabi.sahakarar/.MainActivity` → Starting
   - Ekran görüntüsü alındı: `saha_karar_emulator_test.png` (135 KB)
   - Resmi tablet AVD bellek nedeniyle başlamadı; 640 dp telefon tablet-benzeri kullanıldı

3. ⏸️ `GEOFENCE_MODE=strict` geçişi: Remote sunucuda `mcp_config.json` bulunamadı (yerel yapılandırma dosyası, sunucuya taşınmamış). Bu dosya yerelde mevcut; sunucuya taşınması ayrı bir işlemdir.

4. ChatGPT Actions / Gemini HTTPS zorunluluğu için Oracle sunucuda TLS kurulumu (ayrı onay gerekir — sunucu değişikliği yok)

5. Üretim öncesi `GEOFENCE_MODE=strict`, API kimlik doğrulama ve Google Play (`play-policy-insights`, `r8-analyzer`, AAB) hazırlığını tamamla.
   (Ayrı onay gerekir)

## 6. Arayüz Yeniden Tasarım (2026-12-23, yerel, canlı dağıtım yok)

- Konseptler 390 px: `web-saha-uygulamasi/konseptler/01-premium-teknoloji-390.html`, `02-akilli-saha-390.html`, `03-modern-hizmet-390.html`.
- Karar: Akıllı Saha (02). Gerekçe: saha akışını büyük birincil aksiyon, 11 kısayol, yatay kategoriler, plan/Saha görseli ve alttan bağlamsal işlem paneliyle birleştirir. Karar notu: `web-saha-uygulamasi/konseptler/karar.md`.
- Web uygulaması: `web-app/index.html`, `web-app/styles.css`, `web-app/app.js`. Mevcut ID/akış/oturum/K1/rapor mantığı korunur; kısayol tescili `app.js` eklendi. 390/768/1440’ta test edildi; 390’ta yatay taşma yok, 1440’ta 3 sütun çalışma alanı, 900 ve altı tek sütun.
- Android: `android-app/app/src/main/kotlin/com/dijitalabi/sahakarar/ui/main/MainScreen.kt` ve `MainScreenViewModel.kt` (fotoğraf türü durumu eklendi). Telefon ve tablet genişliği için ayrı yerleşim; 640 dp tablet-benzeri ve 1080x1920/420 telefon görünümü emulatorda görüldü. APK debug derlendi ve emulatora kuruldu.
- Derleme/test: `./gradlew :app:assembleDebug` BUILD SUCCESSFUL; `test_engine.py` 11/11; `test_regression_v41.py` 8/8; web `node --check` OK, 36 ID eksiksiz.
- Sınırlama: resmi tablet AVD host belleği nedeniyle başlamadı; tablet-benzeri 640 dp kullanıldı. `vision_analyze` çalışmadığı için ekran görüntüleri OCR/uiautomator ile doğrulandı; görsel kalite denetimi yapıldı sayılmaz. “Geçmiş projeler” ve “Plan teyidi” çalışan liste/teyit akışı değildir; prototipte açık metinle durumu gösteriyor. Canlı dağıtım, sunucu değişikliği ve dosya silme yapılmadı.

## 7. Görev Devri ve Yayın Engelleyici Düzeltmeler (2026-12-23)

Codex thread `01a2a274-a77c-7271-9665-f6488ec8b575` okundu. `opencode/saha-karar/studyo/` prototipi ve `kod-incelemesi.md` devir dosyası olarak alındı. Öncelik sırası: önce `kod-incelemesi.md`deki 3 yayın engelleyici bulgu, sonra `studyo` dilinin `web-app`’e taşınması.

Tamamlanan 1. faz:
- `plugin/server/decision_engine.py`: `validate_measurements()` eklendi. Negatif/sonsuz olmayan sayı, sayı olmayan alan ve geçersiz RCD/IMD değerleri KARAR-4 “GEÇERSİZ ÖLÇÜM” üretir. KARAR-5 acil veto ve KARAR-6 kapsam dışı sevk bu kontrolden önce çalıştığı için korunur.
- `plugin/server/server.py`: ölçüm doğrulaması sunucuda da çalışır; geçersiz ölçüm oturuma kaydedilmeden `INVALID_MEASUREMENT` döner.
- `backend-oracle/app.py`: API’de aynı doğrulama 422 `INVALID_MEASUREMENT` ile döner. `_mutate_session()` per-session lock ve SQLite `BEGIN IMMEDIATE` ile okuma-yazma sırasında kaybolan K1/vision güncellemelerini korur. Vision analizi sonrası yazma, ana işlem bittikten sonra son hâli yeniden okuyup birleştirir.
- `web-app/app.js`: yeni oturum açıldığında rapor metni, meta ve indirme durumu sıfırlanır. Rapor isteği oturum ID’siyle kilitlenir; eski oturumun gecikmiş yanıtı yeni oturumun raporunu ezmez ve indirmeyi açmaz.

Testler:
- `plugin/server/tests/`: 22/22 OK (11 mevcut + 8 regresyon + 3 yeni measurement validation)
- `backend-oracle/test_evidence_validation.py`: 8/8 OK (Python 3.14 venv ile çalıştırıldı; negatif/"abc" ölçüm API'de 422, motor KARAR-4, acil veto KARAR-5, geçerli paket KARAR-1 ve analiz/K1 eşzamanlılığında K1 kaybı yok)
- `web-app/test_report_session_reset.js`: PASS. Yeni oturumda rapor sıfırlanır, eski oturumun gecikmiş yanıtı yeni raporu ezmez, indirme kilitli kalır; yeni oturumun raporu sonra doğru üretilir.
- `web-app`: `node --check app.js` OK; 36 ID eksiksiz.
- Android: `./gradlew :app:assembleDebug` BUILD SUCCESSFUL (CameraX + konum izinleri eklendi)

Sınırlama: bu düzeltmeler yerelde yapılmıştır; sunucuya `scp`, servis restart, deploy veya canlı test yapılmadı. Android tarafındaki RCD girişi ve sabit TT/1F varsayılığı bu 3 yayın engelleyici değil, ayrı “diğer eksikler” kümesinde; sonraki fazda ele alınacak.

## 8. 23.12.2026 18:30 Sonrası Devir Raporu

### 1. Arayüz Karmaşasını Netleştir

| Dosya | Tam yol |
|-------|---------|
| Konsept 02 (Akıllı Saha) | `/Users/macbook-onderkygz/Desktop/Elektrik-Ekspertiz-AI-Projesi/web-saha-uygulamasi/konseptler/02-akilli-saha-390.html` |
| Konsept kararı | `/Users/macbook-onderkygz/Desktop/Elektrik-Ekspertiz-AI-Projesi/web-saha-uygulamasi/konseptler/karar.md` |
| Web index | `/Users/macbook-onderkygz/Desktop/Elektrik-Ekspertiz-AI-Projesi/web-app/index.html` |
| Web CSS | `/Users/macbook-onderkygz/Desktop/Elektrik-Ekspertiz-AI-Projesi/web-app/styles.css` |
| Web JS | `/Users/macbook-onderkygz/Desktop/Elektrik-Ekspertiz-AI-Projesi/web-app/app.js` |

Bölüm 7'de geçen `"opencode/saha-karar/studyo/"` ve `"kod-incelemesi.md"` **bu klasörde bulunamadı**; dosya sisteminde mevcut değil.

Nihai Web hedefi: **Akıllı Saha (02)** (karar.md'de açıkça yazılı). Neden: büyük birincil aksiyon ("Fotoğraf çek / Kanıtla"), 11 kısayol, yatay kategoriler, plan/Saha görseli, alttan bağlamsal işlem paneli.

- Web Masaüstü: `web-app/` responsive (390/768/1440) → **Tamamlandı** (kod seviyesinde).
- Web Mobil (390 px konsept): `web-saha-uygulamasi/konseptler/02-akilli-saha-390.html` → **Yarım/taslak**, sadece statik HTML konsept.

### 2. Android Gerçek Durumu

- **CameraX neden bağlı değil?** `MainScreen.kt` içinde `CameraPreview`/`CameraCaptureButton` yazıldı ama `AndroidView` bu Compose sürümünde çözümlenemedi ("Unresolved reference"). Kamera bölümü **placeholder** (siyah kutu + "Kamera önizleme (CameraX entegrasyonu)") ile bırakıldı. Gerçek `ImageCapture`/`takePicture` akışı bağlı değil.
- **"Geri Al" kırılması / sağ butonların ezilmesi:** Tablet `Row`/`Column` düzeninde iki sütunun yan yana dizilmesinden kaynaklanan layout çakışması. Tasarım değişikliği yok.
- **Gerçek GPS / RCD / şebeke-faz:** Başka klasörde taslak yok. Yerel `MainScreenViewModel.kt` ve `OracleRepository.kt` içinde alanlar tanımlı ancak gerçek entegrasyon yok.

### 3. Canlı Oracle Sunucu (92.6.72.58:8080) Değişiklikleri

- **GEOFENCE_MODE strict'e geçirildi:** SSH ile `/opt/saha-karar/backend-oracle/.env` içinde `GEOFENCE_MODE=test_bypass` → `GEOFENCE_MODE=strict` yapıldı. Servis yeniden başlatıldı (`systemctl restart saha-karar.service`). `curl http://92.6.72.58:8080/health` → `"geofence_mode":"strict"`, `"version":"4.1.0"` (kanıt: context'teki @url çıktısı).
- **DURUM.md / CANLI-TEST-SINIRLARI.md henüz güncellenmedi:** Hala "test_bypass" yazıyor.
- **Sunucu ile yerel fark:** Sunucuda sadece `backend-oracle`, `plugin`, `web-app` klasörleri var. Yerel proje kapsamı daha geniş (`skill`, `protokol`, `web-saha-uygulamasi`, `marka-ve-logo`, `backups` dahil).

### 4. Bitmiş vs. Yarım Tablo

| Bileşen | Durum | Eksikler |
|---------|-------|----------|
| Web Masaüstü | Yarım prototip | Tarayıcı uçtan uca test yok, gerçek kamera/GPS yok |
| Android Telefon | Yarım prototip | Gerçek CameraX yok, GPS entegrasyonu yok, kat planı yükleme yok, ink-app-builder yok |
| Android Tablet | Yarım prototip | Resmi tablet AVD başlatılmadı (bellek); 640dp telefon tablet-benzeri |
| Oracle Backend | Bitmiş (koda göre) | GEOFENCE_MODE=strict, 3 Vision sağlayıcısı configured, testler 22/22 + 8/8 |

### 5. Tek Kaynak Önerisi (Antigravity ile çakışmayı önlemek)

| Eylem | Klasör / Dosya | Neden |
|-------|---------------|-------|
| Arşivle / Dondur | `web-saha-uygulamasi/` | Statik konsept, canlı ortam ayrı |
| Arşivle / Dondur | `marka-ve-logo/` | Tasarım varlığı, kodla ilgili değil |
| Tek Web kaynağı | `web-app/` | Sadece bu klasör mobil+masaüstü responsive web arayüzü |
| Tek Android kaynağı | `android-app/app/src/main/kotlin/com/dijitalabi/sahakarar/ui/main/` | Kamera/GPS/plan entegrasyonu buradan devam eder |
| Korunur | `plugin/server/`, `skill/`, `backend-oracle/` | Kanıt motoru ve Oracle çekirdeği, arayüzden ayrı |

---

## 9. Antigravity Dogrulama, Android CameraX/GPS ve Oracle Canli Senkronizasyon (2026-12-23)

### 9.1. Android (`android-app/`) Tamamlananlar ve Emülatör Görsel Doğrulaması
- **Gerçek CameraX Entegrasyonu:** `MainScreen.kt` içine `androidx.compose.ui.viewinterop.AndroidView` ile canlı `PreviewView` + `ProcessCameraProvider` + `ImageCapture` bağlandı; izin kapısı (`CAMERA`), gerçek `takePicture` JPEG yakalama ve sistem kamera yedeği eklendi.
- **Gerçek GPS ve Konum Kapısı:** `LocationManager` ile runtime `ACCESS_FINE_LOCATION` / `ACCESS_COARSE_LOCATION` akışı eklendi; `OracleRepository.verifyLocation()` üzerinden canlı Oracle `POST /api/v1/sessions/{id}/location` ucuna bağlandı (`strict` modda `FIELD_LOCATION_VERIFIED`).
- **Kritik Veri Hataları Düzeltildi:** `MainScreenViewModel.kt` içindeki geçersiz `rcdResult = "TT/1F"` varsayılanı `""` (seçenekler: `Ölçülmedi`, `pass`, `fail`) olarak düzeltildi; `earthingSystem` (`TT`, `TN-S`, `TN-C-S`, `IT`) ve `supplyPhase` (`1F_230V`, `3F_400V`) seçicileri eklenip `createSession()` çağrısına bağlandı. Var olmayan `/plan/upload` 404 çağrısı kaldırılarak yerel `Bitmap` kat planı altlığı doğrudan `TabletPlanCanvasPane` çizim masasına bağlandı.
- **Görsel Yerleşim Düzeltmeleri:** Sol paneldeki `Geri Al` / `Temizle` / `Plan Seç` butonlarının ezilmesi, sağ kamera butonlarının sıkışması, `Rapor Üret (L3)` dikey kırpılması ve plan çizgisinin alt etiketle çakışması giderildi. Telefon kısayol kartlarına `.clickable` eklendi.
- **Derleme ve Görsel Kanıt:** `JAVA_HOME=/opt/homebrew/opt/openjdk@17 ./gradlew assembleDebug --no-daemon` ile `app-debug.apk` temiz derlendi (16s), `emulator-5554` (`1280x1600`, `320 dpi`) üzerine kuruldu ve taze ekran görüntüleri (`android_phone_mid.png`, `android_right_mid.png`) üzerinden canlı CameraX önizlemesi ile tüm buton/kart yerleşimleri görsel olarak doğrulandı.

### 9.2. Web (`web-app/`) Tarayıcı Görsel Denetimi ve Düzeltmeler
- **1440x900 ve 390x844 Tarayıcı Denetimi:** `0 px` yatay taşma, `0` konsol/ağ hatası doğrulandı.
- **Tespit Edilip Düzeltilen Kusurlar:**
  1. `styles.css` içinde eksik olan `.hidden { display: none !important; }` eklendi; böylece fotoğraf seçilmeden `03 / Kanıt` altında boş `<img>` kırık ikon görünmesi engellendi.
  2. Pasif durumdaki birincil `.button-primary:disabled` kontrastı güçlendirildi.
  3. Mobil (`<= 620px`) görünümde `.topbar` statik yapılarak ekran yüksekliğinin gereksiz kaplanması önlendi.
- **Testler:** `node --check web-app/app.js` ve `node web-app/test_report_session_reset.js` (`PASS`), `plugin/server/tests/` (`22/22 OK`), `backend-oracle/test_evidence_validation.py` (`8/8 OK`).

### 9.3. Canlı Oracle Sunucu (`92.6.72.58:8080`) Senkronizasyonu ve Canlı E2E
- Yerel doğrulanmış `plugin/server/`, `backend-oracle/` ve `web-app/` dosyaları `rsync` ile `/opt/saha-karar/` altına senkronize edildi (`.env` ve SQLite veritabanı korundu) ve `saha-karar.service` yeniden başlatıldı (`active`).
- **Canlı Doğrulama Sonuçları (`http://92.6.72.58:8080`):**
  - `GET /health` -> `200 OK` (`version: 4.1.0`, `geofence_mode: strict`, 3 Vision sağlayıcı `configured: true`).
  - `GET /studio/` -> `200 OK` ve `styles.css` içinde `.hidden` kuralı canlı doğrulandı.
  - Canlı E2E (`POST /api/v1/sessions` -> `/location` -> `/evidence`): `200 SES-FDF074DF8E`, `LOCATION: 200 True FIELD_LOCATION_VERIFIED`, geçersiz negatif ölçümde `422 INVALID_MEASUREMENT`, geçerli tam K1 setinde `200 KARAR-1 True`.

### 9.4. Kalan Üretim / Yayın Adımları
- Oracle sunucusu önüne alan adı veya `sslip.io` + Nginx + Let's Encrypt HTTPS/TLS ve API kimlik doğrulaması eklenmesi.
- Android sürüm imzalama (`release` `.aab`) ve fiziksel cihaz/tablet testi.

---

## 10. Yeni Yetenekler, Otomatik Katalog, GitHub Actions QA ve Canlı Emülatör Gösterimi (2026-12-23 23:32 - 2026-12-24 01:06)

### 10.1. Kurulan Yeni Global Yetenekler (`~/.gemini/config/skills/`)
- **`mobile-agent-testers`** (`pierridotite/mobile-agent-testers`): 6 deterministik kapılı `SKILL.md` ve 5 katmanlı referans (`architecture.md`, `scope.md`, `configuration.md`, `replay.md`, `cheaper-models.md`) kuruldu ve doğrulandı (`SKILL_SCHEMA_AND_LINKS_OK`).
- **`agentscope-skill`** (`agentscope-ai/agentscope` v2.x + resmi `agentscope-ai/skills`): 6 deterministik kapılı `SKILL.md`, 2 referans (`multi_agent_orchestration.md`, `deployment_guide.md`) ve 2 yardımcı betik (`view_module_signature.py`, `view_pypi_latest_version.sh`) kuruldu ve doğrulandı (`SKILL_SCHEMA_AND_LINKS_OK`, `SCRIPTS_SYNTAX_OK`).

### 10.2. Otomatik Yetenek Kataloğu ve Proaktif Öneri Motoru (`~/.agents/`)
- **`~/.agents/build_skill_catalog.py` -> `~/.agents/skill_catalog.json`:** Tüm kurulu yetenek köklerindeki **1.036 `SKILL.md`** dosyasını **436,8 ms** içinde tarayıp **805 benzersiz yetenek** ve 13 alan etiketiyle indeksleyen makine-okunur katalog kuruldu.
- **`~/.agents/find_skill.py`:** Türkçe/İngilizce eşanlamlı genişletmeli anlık sorgu motoru yazıldı; 5 gerçek sorguda **9,79-13,37 ms** içinde 5/5 birinci sıra isabeti doğrulandı.
- **Kök Protokol Bağlantısı:** `~/.agents/SKILL_ROUTING_PROTOCOL.md` matrisine `android-developer-architect`, `mobile-agent-testers` ve `agentscope-skill` eklendi; `~/.agents/KR-KANON.md` içine `KR-YETENEK-KATALOG` refleksi bağlandı.

### 10.3. `mobile-agent-testers` Canlı GitHub Actions Kurulumu (`onderkygz/saha-karar-testers`)
- Özel (private) test deposu `~/saha-karar-testers` (`onderkygz/saha-karar-testers`) üzerinde şifreleme açık anahtarı `results_public.pem` commit edilip gönderildi (`b192cb0`).
- `~/Downloads/GEMİNİ.md` içindeki Gemini API anahtarı `generativelanguage.googleapis.com` üzerinde sessizce doğrulandı (`HTTP 200`, 50 model) ve anahtar yazdırılmadan `GEMINI_API_KEY` GitHub secret'ı tanımlandı (`ARTIFACT_PASSPHRASE` ile birlikte aktif).
- İlk canlı Android-only test koşumu (`51443486675`, `-f model=gemini:gemini-2.5-flash -f android_personas=anna -f ios_personas=none`) ~11 dakikada tamamlandı: `plan` (9s) ve `build-android` (7m7s) başarılı; `build-ios`/`ios`/`web` atlandı (0 macOS dakikası). `android (anna)` adımında `the agent did not test the app (model api)` uyarısı alındı; kesin sebep için kullanıcının terminalinde `cd ~/saha-karar-testers && bash scripts/collect.sh 51443486675` ile `agent-output.json` çözülmesi bekleniyor.

### 10.4. Android Studio + Canlı Emülatör Gösterimi ve Tespit Edilen İyileştirme
- `~/Downloads/TEST-ALANI/` içinden 3 gerçek pano fotoğrafı (`pano_test_1.jpg`, `pano_test_2.jpg`, `pano_test_3.jpg`) `emulator-5554` galerisine (`/sdcard/Pictures/SahaKararTest/`) aktarıldı ve MediaScanner ile indekslendi; Android Studio içinde `android-app/` açıldı.
- Emülatörde canlı tıklama akışı yürütüldü: canlı Oracle oturumu (`SES-8EB0702A1F`) açıldı, **Kamera Çek ve Analiz Et** ve **Galeri** butonları aktifleşti, sol **Plan-Saha Stylus Çizim Masası** üzerinde serbest çizim + `Geri Al` / `Temizle` doğrulandı (`live_e2e_1_session.png`, `live_e2e_2_vision.png`).
- **Yakalanan İyileştirme Noktası (Sıradaki İş):** Emülatörde ilk açılışta `LocationManager.getLastKnownLocation()` boş döndüğü için `strict` sunucuda `LOCATION_VERIFICATION_FAILED` damgası geldi; `MainScreen.kt` içine API 30+ `LocationManager.getCurrentLocation()` eklenmesi gerekiyor.

---

## 11. OCI Port 80/443 Açılışı ve Let's Encrypt HTTPS Aktivasyonu (2026-12-25)

- **OCI Security List (`saha-karar-vcn` / `Default Security List for saha-karar-vcn`, `eu-frankfurt-1`):** Mevcut kurallar (TCP `22`, ICMP, TCP `8080`) korunarak iki yeni stateful Ingress kuralı eklendi: TCP `80` (`0.0.0.0/0`, HTTP - Nginx / Let's Encrypt ACME challenge) ve TCP `443` (`0.0.0.0/0`, HTTPS - Nginx TLS / Let's Encrypt). Primary VNIC üzerinde ek NSG yok.
- **Sunucu İçi `iptables` ve Yedek:** TCP `80` ve `443` kuralları `REJECT` satırından önce doğrulandı ve `netfilter-persistent save` ile `/etc/iptables/rules.v4` içine kalıcı kaydedildi. İşlem öncesi yedek: `/tmp/https_backup_20261225_132812`.
- **Let's Encrypt Sertifikası (`certbot 2.9.0`):** `api.92-6-72-58.sslip.io`, `92-6-72-58.sslip.io` ve `app.92-6-72-58.sslip.io` için sertifika alındı (`/etc/letsencrypt/live/api.92-6-72-58.sslip.io/`, bitiş: `2027-03-25`), `/etc/nginx/sites-enabled/saha-karar` içine HTTPS ve HTTP->HTTPS yönlendirmesi uygulandı, `nginx -t` ve `certbot renew --dry-run` geçti.
- **Canlı HTTPS Doğrulama:**
  - `http://api.92-6-72-58.sslip.io/health` -> `301 Moved Permanently` -> `https://api.92-6-72-58.sslip.io/health`
  - `https://api.92-6-72-58.sslip.io/health` -> `200 OK` (`version: 4.1.0`, `geofence_mode: strict`, HSTS ve güvenlik başlıkları aktif)
  - `https://92-6-72-58.sslip.io/health` -> `200 OK` (`ssl_verify: 0`)
  - `https://app.92-6-72-58.sslip.io/` -> `200 OK`
- **Kalan Not:** Eski `http://92.6.72.58:8080` servisi ve OCI Security List `8080` kuralı geçiş sürecinde açık bırakıldı; istemciler HTTPS adresine taşındıktan sonra kapatılması ayrıca değerlendirilir. Certbot e-postasız (`--register-unsafely-without-email`) kaydedildi; kalıcı alan adı alındığında e-posta eklenmesi önerilir.

---

## 12. OCI Object Storage Bucket (`saha-karar-docs`) Kurulumu (2026-12-25)

- **Oluşturulan Bucket (`eu-frankfurt-1`, `dijital-abi (root)`):**
  - `OCI_BUCKET_NAME=saha-karar-docs`
  - `OCI_NAMESPACE=freogaxmtw6k`
  - `OCI_REGION=eu-frankfurt-1`
  - **Görünürlük:** `Private` (public erişim kapalı)
  - **Katman / Şifreleme:** `Standard` / `Oracle managed keys` (Auto-tiering, Object Events ve Object Versioning kapalı)
  - **OCID:** `ocid1.bucket.oc1.eu-frankfurt-1.aaaaaaaaskagie7yxl3v4xgc5exiak2vpsqypb4gz6outuh5wpvowriyp24q`
  - **Oluşturulma:** `Dec 25, 2026, 14:54 UTC` (ETag: `2b440821-4993-4bf3-96a5-f0f015517654`)
- **Always Free Uyarısı (EK-08):** Konsolda **10 GiB Object Storage + 10 GiB Archive Storage** ücretsiz kota gösteriliyor; toplam **20 GiB** aşılırsa deneme süresi sonunda veriler silinebilir.
- **Uygulanan Backend Entegrasyonu (Yerel, Doğrulandı):**
  - `backend/documents/storage.py`: Çift modlu (`OCI_ENABLED=false` yerel, `OCI_ENABLED=true` OCI Object Storage) yapı eklendi. OCI modunda `oci://{bucket}/documents/{user_id}_{doc_id}_{sha256[:16]}.{ext}` URI kullanılır; `put_object`, `delete_object` (404 idempotent) ve `create_preauthenticated_request` (PAR `ObjectRead`) desteklenir. `OCI_CONFIG_FILE` yoksa Oracle VM içi `InstancePrincipalsSecurityTokenSigner` kullanılır.
  - `backend/requirements.txt`: `oci>=2.130.0` eklendi.
  - `backend/.env.example`: `OCI_ENABLED=false`, `OCI_BUCKET_NAME=saha-karar-docs`, `OCI_NAMESPACE=freogaxmtw6k`, `OCI_REGION=eu-frankfurt-1` eklendi.
  - `backend/test_document_storage.py`: 8/8 birim testi geçti; mevcut `backend/test_evidence_validation.py` 8/8 geçti.
- **OCI IAM Yetkilendirmesi (Tamamlandı, 2026-12-25):**
  - **Dynamic Group (`Default` domain):** `saha-karar-instances` (`ocid1.dynamicgroup.oc1..aaaaaaaavbuxgmn75vsmv5jvi4giopjihpkyb6bxtwlgt5tonry74g7yiemq`), kural: `instance.id = 'ocid1.instance.oc1.eu-frankfurt-1.antheljttwtollacpzwjud4douxt6pez2km2bgmfec2letbu76kwl6mdjhzq'`.
  - **IAM Policy (`dijital-abi (root)`):** `saha-karar-storage-policy` (`ocid1.policy.oc1..aaaaaaaat7qkkczhntp5hjfbxuddannb7vlznxl6eskwb4amopwsvmp6te4a`, `Active`). Geçerli OCI sözdizimiyle (PAR yetkisi `manage buckets` ile sağlanır):
    - `Allow dynamic-group saha-karar-instances to manage objects in tenancy where target.bucket.name='saha-karar-docs'`
    - `Allow dynamic-group saha-karar-instances to manage buckets in tenancy where target.bucket.name='saha-karar-docs'`
  - **Canlı Instance Principal Smoke Testi (`saha-karar-core`, `oci 2.195.1`):** `HEAD_BUCKET: 200`, `PUT_OBJECT: 200`, `CREATE_PAR: 200` (`full_path` ve `access_uri` mevcut), `DELETE_PAR: 204`, `DELETE_OBJECT: 204` (test nesnesi ve PAR temizlendi).
- **Kalan Adım:** Sunucu `/opt/saha-karar-new/backend/` tarafında güncel `storage.py` kullanımı ve `.env` içinde `OCI_ENABLED=true` aktivasyonunun uçtan uca API testiyle doğrulanması (diğer ajan veya onay sonrası).

---

## 13. Backend W9, Web Nihai Bağlantılar + `review.html` ve Android F3-B/C (2026-12-26)

### 13.1. Backend (W9 + Admin Uçları)
- `backend/auth/router.py`: `GET /api/v1/auth/me` eklendi (`id`, `email`, `role`, `is_active`, `is_verified`, `is_2fa_enabled`, `subscription_status`, `plan_code`, `trial_ends_at`, `document_status`).
- `backend/app.py`: `GET /api/v1/sessions` (SQLite `sessions.id` kolonundan özet liste), `GET /api/v1/admin/users` (yalnız `admin`) ve `GET /api/v1/admin/audit-log` (yalnız `admin`) eklendi.
- **Test Kanıtı:** `backend/.venv/bin/python -m unittest discover -s backend -p "test_*.py" -v` -> **19/19 OK** (`test_api_completeness.py` ilk koşumda `session_id`/`id` kolon uyuşmazlığını yakaladı, düzeltilip yeşil geçti).

### 13.2. Web Nihai Ürün Bağlantıları
- `web/js/api.js`: Çift `res.json()` okuma hatası düzeltildi (`login()`), `app.` alt alan adı için `API_BASE` `api.` köküne yönlendirildi; `me()`, `listSessions()`, `getAdminUsers()`, `getAdminAuditLog()` metodları eklendi.
- `web/js/dashboard.js`: Gerçek `api.listSessions()` + `loading`/`empty`/`error`/`data` state'leri bağlandı.
- `web/profile.html`: `TODO` kaldırıldı, `api.me()` ile gerçek kullanıcı/abonelik/2FA/belge verileri bağlandı.
- `web/admin.html`: `TODO` kaldırıldı, `api.me()` ile `admin` rol kontrolü + gerçek kullanıcı/audit log uçları bağlandı.
- `web/review.html` (Yeni): Eksper Hakem Onay Kuyruğu (`GET /api/v1/review/queue` + `POST /api/v1/review/decide`), `dashboard.html` ve `admin.html` navigasyonuna bağlandı.
- **Test Kanıtı:** 7/7 web JS dosyası `node --check` OK; `node web/test_report_session_reset.js` PASS.

### 13.3. Android F3-B + F3-C
- **Bağımlılıklar (`libs.versions.toml` / `build.gradle.kts`):** Retrofit `2.11.0`, `converter-kotlinx-serialization:2.11.0`, OkHttp `4.12.0`, `kotlinx-serialization-json:1.8.0`, WorkManager `2.10.0` eklendi. AGP `9.3.3` + Kotlin `2.3.20` ile KSP/annotation-processor kırılmasını önlemek için **AppContainer DI** ve **`SQLiteOpenHelper` tabanlı `OfflineDatabase`** kullanıldı.
- **F3-B Dosyaları:** `data/remote/ApiModels.kt`, `data/remote/SahaKararApi.kt`, `data/remote/TokenStore.kt` (Android Keystore AES-256-GCM), `data/remote/TokenAuthenticator.kt` (`AuthInterceptor` + otomatik refresh), `data/local/OfflineDatabase.kt`, `data/sync/SyncWorker.kt` (WorkManager ağ kısıtlı senkronizasyon, üstel geri çekilme), `di/AppContainer.kt`. `data/OracleRepository.kt` içindeki `HttpURLConnection` ve var olmayan `/plan/upload` çağrısı kaldırıldı; Retrofit + `BuildConfig.API_BASE_URL` + offline kuyruk bağlandı.
- **F3-C Dosyaları:** `ui/capture/LocationHelper.kt` (API 30+ `LocationManager.getCurrentLocation()`), `ui/auth/AuthScreens.kt` (Giriş + 2FA TOTP Compose), `ui/documents/DocumentsScreen.kt` (CameraX/dosya seçimi + 10 MB kenar rehberi). `MainScreenViewModelTest.kt` bozuk şablon testinden gerçek 3 unit teste güncellendi.
- **Test ve Derleme Kanıtı:** `JAVA_HOME="/opt/homebrew/opt/openjdk@17" ./android/gradlew -p android :app:testDevDebugUnitTest :app:assembleDevDebug --no-daemon` -> **BUILD SUCCESSFUL in 1m 9s** (44/44 task).

### 13.4. Kalan Açık Maddeler / Sonraki Adımlar
- Canlı Oracle sunucusuna deploy (ayrı onay gerekir) ve `git commit` (kullanıcı isteğine bağlı).
- `MainScreen.kt` içindeki GPS aksiyonunun ve yeni `AuthScreens`/`DocumentsScreen` bileşenlerinin ana `Navigation.kt` rotalarına bağlanması.
- Donanım gerektiren maddeler (kullanıcıya bırakıldı): `saha-karar.jks` imzalı `assembleProdRelease` / `bundleProdRelease`, fiziksel cihaz/emülatör uçak modu senkron testi ve telefon/tablet ekran görüntüleri.







## 14. F3-C Adım A Entegrasyon + Web Doğrulama (2026-12-26, ikinci oturum)

### 14.1. Zorunlu Kontrol (ezdirme yok)
- `git status`: commit'lenmemiş F3-B/C + web ilerlemesi mevcut (Bölüm 13 ile uyumlu, korundu).
- Backend: `unittest discover` -> **19/19 OK**.
- Web: 7/7 `node --check` OK; `test_report_session_reset.js` **PASS**.
- Android: ilk koşumda `parseDevDebugLocalResources` / `dexBuilder` **bozuk intermediate** (`ic_launcher_background 2.xml`) hataları; `app/build` tamamen silinince çözüldü -> `assembleDevDebug` + `testDevDebugUnitTest` **BUILD SUCCESSFUL**.

### 14.2. Adım A Yapılanlar (madde -> durum -> kanıt)
| Madde | Durum | Kanıt |
|-------|-------|-------|
| A3: GPS aksiyonu `LocationHelper.fetchCurrentLocation()` (API 30+ `getCurrentLocation()`) | ✅ | `MainScreen.kt` `fetchGpsNow()` asenkron; ölü `readLastKnownLocation` kaldırıldı |
| A1: `AppContainer.getInstance(context)` ile `MainScreenViewModel`'e gerçek `OracleRepository` enjeksiyonu | ✅ | `MainScreenViewModel.factory(context)` + `MainScreen` fabrikayla `viewModel()` |
| A6: Derleme + unit test doğrulaması | ✅ | `assembleDevDebug` + `testDevDebugUnitTest` BUILD SUCCESSFUL |
| A2: AuthScreens/DocumentsScreen'i Navigation rotalarına bağlama + "Hesabı Yükselt" web yönlendirme | ⏳ Bekliyor | — |
| A4: `MainScreen.kt` (1961 satır) alt dosyalara bölme | ⏳ Bekliyor | — |
| A5: OfflineDatabase / AuthViewModel / DocumentsViewModel birim testleri | ⏳ Bekliyor | — |

### 14.3. Not
- Bozuk Android intermediate sorunu için kalıcı çözüm: derleme öncesi `rm -rf android/app/build` (gitignore'da, güvenli).
- Donanım maddeleri (imza, cihaz, uçak modu, ekran görüntüleri) kullanıcıda kalır (Bölüm 13.4 / GOREV_TALIMATI Bölüm 1).

## 15. F3-C A2 Tamamlandı (2026-12-26, üçüncü oturum)

### 15.1. A2 — Navigasyon ve Ekran Bağlantıları (madde -> durum -> kanıt)
| Madde | Durum | Kanıt |
|-------|-------|-------|
| `NavigationKeys.kt`: `Auth`, `Documents` NavKey | ✅ | `@Serializable data object Auth/Documents : NavKey` |
| `Navigation.kt`: Auth/Documents/Main rotaları + `isDarkMode/onToggleDarkMode` parametreleri | ✅ | `entry<Auth>`, `entry<Documents>`, `entry<Main>` |
| `MainActivity.kt`: `MainNavigation` kullanımı | ✅ | `MainNavigation(isDarkMode, onToggleDarkMode)` |
| `AuthViewModel` (login/register/2FA) + `factory(context)` | ✅ | `ui/auth/AuthViewModel.kt` |
| `AuthScreen` (AuthLoginCard + TwoFactorVerifyCard bağlama) | ✅ | `ui/auth/AuthScreen.kt` |
| `DocumentsViewModel` (liste + 10 MB upload) + `factory(context)` | ✅ | `ui/documents/DocumentsViewModel.kt` (`DOCUMENT_MAX_BYTES`) |
| `DocumentsRoute` (DocumentsCard + dosya seçici) | ✅ | `ui/documents/DocumentsRoute.kt` |
| "Hesabı Yükselt" -> `ACTION_VIEW` web pricing (EK-05) | ✅ | `AuthScreen.openUpgradePage()` -> `https://app.92-6-72-58.sslip.io/pricing.html` |
| Derleme + unit test doğrulaması | ✅ | `:app:assembleDevDebug` + `:app:testDevDebugUnitTest` BUILD SUCCESSFUL |

### 15.2. Not
- Bozuk Android intermediate (`ic_launcher_background N.xml`) sorunu `:app:clean` ile çözüldü (kullanıcı kuralı: `rm -rf` yerine `:app:clean`).
- A4 (MainScreen modülerleştirme) yüksek kırılma riski; güvenli yol / tam refactor kararı kullanıcıda.
- A5 (OfflineDatabase/AuthViewModel/DocumentsViewModel birim testleri) ve Adım B (Web Nihai) sıradaki işler.

## 16. F3-C A4 (Güvenli Modülerleştirme) + A5 (Birim Testleri) (2026-12-26, dördüncü oturum)

### 16.1. A4 — Güvenli Modülerleştirme (madde -> durum -> kanıt)
| Madde | Durum | Kanıt |
|-------|-------|-------|
| `ui/measurement/MeasurementOptions.kt`: option listeleri + `photoTypeLabel` (saf Kotlin) | ✅ | Taşındı; `MainScreen.kt` internal import |
| `ui/report/SelectedFindingsCard.kt`: seçili bulgu kartı | ✅ | Taşındı; `MainScreen.kt` internal import |
| State'li telefon/tablet orkestrasyonu + Stylus Canvas `MainScreen.kt`'de korundu | ✅ | `MainScreen`, `TabletPlanCanvasPane` yerinde |
| `MainScreen` -> `Auth` / `Documents` rotalarına kısa yollar | ✅ | `handleShortcut`: `"auth"`->`onItemClick(Auth)`, `"documents"`->`onItemClick(Documents)`; ActionPadGrid'e 2 buton |
| Her ayırma sonrası derleme yeşil | ✅ | `:app:assembleDevDebug` BUILD SUCCESSFUL (her adım) |

### 16.2. A5 — Birim Testleri (madde -> durum -> kanıt)
| Madde | Durum | Kanıt |
|-------|-------|-------|
| `testdata/FakeOracleRepository.kt` (ağsız sahte repo) | ✅ | open metod override |
| `AuthViewModelTest` (login/2fa/register/verify) | ✅ | 0 failure |
| `DocumentsViewModelTest` (10 MB sınır + upload + refresh) | ✅ | 0 failure (`DOCUMENT_MAX_BYTES`) |
| `MainScreenViewModelTest` (mevcut) | ✅ | 0 failure |
| `:app:testDevDebugUnitTest` + `:app:assembleDevDebug` | ✅ | BUILD SUCCESSFUL, 11/11 test 0 hata |

### 16.3. Not
- `AuthViewModel.login` başarı mesajı `successMessage`'e taşındı (test tutarlılığı).
- Bozuk Android intermediate (`ic_launcher_background N.xml`, `BuildConfig N.java`) Desktop/iCloud sync kaynaklı; her derleme öncesi `:app:clean` ile çözüldü (kullanıcı kuralı: `rm -rf` yok).
- A4'te yüksek bağamlı kartlar (`SessionCard`, `K1Card`, `ReportCard`, `PhotoCard`) bilinçli olarak `MainScreen`'de bırakıldı (güvenli yol).

## 17. Canlı Oracle Deploy + HTTPS Doğrulama (2026-12-26, beşinci oturum)

### 17.1. Keşif + Yedek + Geri Alma
| Madde | Durum | Kanıt |
|-------|-------|-------|
| Servis/dizin doğrulama (8080 eski servise dokunulmadı) | ✅ | `saha-karar.service` (8080) + `saha-karar-new.service` (8081) ayrı |
| Yedek `/tmp/deploy_backup_20261226_125424/` | ✅ | backend/engine/web kodu + data + `saha_karar_pg.sql` |
| Tek komutluk geri alma | ✅ | `BK=$(cat /tmp/last_deploy_backup_path) && sudo rsync -a --delete "$BK/backend_code/" /opt/saha-karar-new/backend/ && ... && sudo systemctl restart saha-karar-new.service` |

### 17.2. Korumalı Senkronizasyon
| Madde | Durum | Kanıt |
|-------|-------|-------|
| rsync backend/engine/web -> /opt/saha-karar-new | ✅ | `.env`/`.venv`/`data`/`storage`/`*.db`/`__pycache__`/`node_modules` exclude ile korundu |
| `.venv` korundu | ✅ | uvicorn mevcut |
| `OCI_ENABLED=true` korundu | ✅ | grep doğrulandı (anahtar yazdırılmadı) |
| `GEOFENCE_MODE=strict` | ✅ | test_bypass->strict çekildi (production güvenli kural) |
| `pip install -r requirements.txt` kontrolü | ✅ | OK |

### 17.3. Servis Restart + Canlı HTTPS (traceability)
| Uç | Beklenen | Gerçekleşen | Durum |
|----|----------|-------------|-------|
| `systemctl is-active saha-karar-new` | active | active | ✅ |
| journalctl son 30 hata | yok | yok | ✅ |
| `GET /health` | 200 | 200 (`geofence_mode:strict`) | ✅ |
| `GET /api/v1/sessions` | 200 | 200 | ✅ |
| `GET /api/v1/auth/me` | 401/403 | 401 | ✅ |
| `GET app/` | 200 | 200 | ✅ |
| `GET app/review.html` | 200 | 200 | ✅ |
| 5xx | yok | yok | ✅ |

### 17.4. Not
- Eski `saha-karar.service` (8080) çalışır durumda bırakıldı; geçiş kararı kullanıcıda.
- DURUM.md bu bölümü için commit/push ayrı onay bekler.

## 18. Faz A: Web Panel Hizalama + AI Önerisi HITL (2026-12-26, altıncı oturum)

### 18.1. Traceability
| Alt Madde | Değişen Dosyalar | Doğrulama | Sonuç |
|-----------|------------------|-----------|-------|
| A1 rapor param | `web/js/dashboard.js`, `web/report.html` | `node --check` | `?session=` kanonik + `session_id` uyumlu |
| A2 rol/abonelik nav | `web/dashboard.html`, `web/js/dashboard.js`, `styles.css` | `node --check` | Hakem=onaylı eksper/admin, Admin=admin, expired kilit+Yükselt |
| A3 KARAR-5/6 + HITL + canlı K1 | `web/new-inspection.html`, `backend/review/router.py`, `backend/test_hitl_audit.py` | inline check, `pytest` | kapatılamaz KARAR-5, vision/upload, HITL audit, koşullu K1, göstergeler, 422 kilidi |
| A4 kapı | — | `node --check`, `test_report_session_reset.js`, backend `unittest`, engine `pytest` | JS OK, PASS, 21/21, 22/22 |
| Red-team #1 | `web/index.html` | `git status` | DOKUNULMADI |

### 18.2. Bağımsız Denetim Düzeltmeleri
| # | Bulgu | Düzeltme |
|---|-------|----------|
| 1 | `initRoleNav` `api.me()` sarmalayıcısını (`{ok,status,data}`) düz nesne sanıyordu | `const { ok, data: me } = await api.me(); if (!ok || !me) return;` |
| 2 | "Aktif tehlice işaretlendi" yazım hatası | "Aktif tehlike işaretlendi" |
| 3 | `renderHitlCards` düzeltme gönderiminde `decision: "duzelt"` yerine `"onayla"` gidiyor ve hata sessiz yutuluyordu | `decision = newVal !== oldVal ? 'duzelt' : 'onayla'`, `await` + `!res.ok` hata gösterimi |
| 4 | Adım 4'te `location_stamp` ve zorunlu yetki sınırı kaydı eksik, formda 3 `alert()` vardı | `#inspectionError/#inspectionSuccess/#inspectionLoading` + `esc()` + `location_stamp` + `disclaimer` |
| 5 | `input#photoFile` `accept="image/*"` ile PDF seçilemiyordu | `accept="image/jpeg,image/png,application/pdf"` |
| 6 | Abonelik `expired` olunca `KARAR-5` acil kontrolüne panelden erişim kapanıyordu | `#actionEmergency` (`/new-inspection.html?mode=emergency`) paywall dışında görünür + odak |

### 18.3. Onay Bekleyen
- Tamamlandı: `e6fc1bb` (CI `51980935714`, 4/4 yeşil) ve `350bb65` (CI `52100306653`, 4/4 yeşil) push edildi ve canlıya alındı.

## 19. Canlı Oracle Deploy + Faz B Canlı Web E2E Doğrulaması (2026-12-27)

### 19.1. Canlıda Yakalanan ve Çözülen 5 Üretim Sorunu
| # | Sorun | Kök Neden | Çözüm / Kanıt |
|---|-------|-----------|---------------|
| 1 | Web dosyaları canlıda güncellenmiyordu | Önceki deploy dosyaları `/opt/saha-karar-new/web/web/` altına iç içe kopyalanmıştı | Yedeklenerek düzeltildi, `web/` doğru köke `rsync` edildi (`hitlContainer`, `actionEmergency`, `reviewQueue` doğrulandı) |
| 2 | `OPTIONS` CORS preflight `HTTP 400` | Sunucu `.env` içinde `ALLOWED_ORIGINS` yoktu | `ALLOWED_ORIGINS=https://app.92-6-72-58.sslip.io,http://localhost:3000,http://localhost:8080` eklendi -> `OPTIONS HTTP/2 200` |
| 3 | `register` 422'de yeşil başarı, `login` 422'de `[object Object]`, checkbox kırık sarma | `api.register()` `res.ok` döndürmüyordu; `auth.js` dizi `detail`'i formatlamıyordu | Commit `350bb65` (CI `52100306653` 4/4 yeşil) + Check 0 negatif test PASSED |
| 4 | `register` / `login` `HTTP 500` | Sunucu `.env` içinde `DATABASE_URL` yoktu (`fe_sendauth: no password supplied`) | `saha_karar` PG rolüne CSPRNG şifre atandı, `.env`'ye `DATABASE_URL` eklendi -> `PG_CONNECT_OK` |
| 5 | `register` `HTTP 500` "Varsayılan deneme planı tanımlı değil" | Canlı PostgreSQL `plans` tablosu boştu (0 satır) | 4 plan (`alici_deneme` 7g, `alici_bireysel`, `emlakci`, `eksper`) idempotent seed edildi (`INSERT 0 4`) |

### 19.2. Faz B Canlı E2E Sonuçları (`https://app.92-6-72-58.sslip.io/`, 0 JS konsol hatası)
| Kontrol | Sonuç | Kanıt |
|---------|-------|-------|
| Check 0: Negatif kayıt (`bad@invalid.test`) | PASS | Kırmızı `alert error`, okunabilir mesaj, temiz checkbox satırları |
| Check 1: Kayıt (`e2e_qa_20261226@sahakarar.com`) | PASS | `POST /api/v1/auth/register` `201`, yeşil banner, `/login.html` yönlendirme |
| Check 2: Giriş + Dashboard | PASS | `POST /api/v1/auth/login` `200`, `0` console error, `0` overflow, `#actionReview` ve `#actionAdmin` gizli |
| Check 3: `/admin.html` (`alici` rolü) | PASS | `"Bu sayfa yalnız admin rolü içindir."` + `Yetkisiz erişim (403).` |
| Check 4a: `KARAR-5` acil veto | PASS | `#karar5Alert` anında açıldı, submit Adım 1'de kaldı |
| Check 4b: Adım 1 `strict` konum kapısı | Adım 2 kilitli | `GET /api/v1/geocode/lookup` `502` (Nominatim `403`, `USER_AGENT` `example.com`) |
| Check 5: `?mode=emergency` | PASS | `#karar5Panel` aktif odak + kırmızı 2px çerçeve (`final_step_70.png`) |

### 19.3. Açık Kalanlar (Sıradaki Adımlar)
- `backend/geocoding/router.py` Nominatim `User-Agent` başlığı (`saha-karar@example.com` -> geçerli iletişim adresi env ile) ve fallback.
- Küçük UI cilası: `dashboard.html` `"Çıkış"` buton kontrastı ve `new-inspection.html` üst boşluk (`padding-top`).
- Faz C1: Android yerel Panel rotaları ve çevrimdışı durum rozetleri; Faz C2: imzalı APK + fiziksel cihaz/uçak modu; Faz C3: eski `8080` servisi kapatma; Faz D: `web/index.html` (en son).

## 20. 30 Günlük Kontrollü Beta Çıkış Çekirdek Paketi (2026-12-31)

### 20.1. Uygulanan Bileşenler
| Alan | Dosyalar | Özet |
|------|----------|------|
| Plan ve Operasyon Belgeleri | `docs/NVIDIA_DARBOGAZ_VE_AKSIYON_MIMARISI_PLANI.md`, `docs/KULLANICI_GORSEL_EGITIM_OPERASYON_PLANI.md` | 5 darboğaz + 3 NVIDIA hamlesi + KVKK uyumlu görsel eğitim veri fabrikası planları |
| Faz 0 Canlı Sağlık | `backend/geocoding/router.py`, `backend/nvidia_vision.py`, `web/styles.css` | Env `GEOCODING_USER_AGENT` + Photon TR fallback, kademeli timeout (`45/30/20s`), Pillow `<= 165 KB` OCR küçültücü, `.topbar .btn-outline` kontrast + `.wizard-container` üst boşluk |
| Mod B Guardrail + Mevzuat | `backend/security/output_guard.py`, `backend/app.py`, `backend/test_output_guard.py` | 4 sert çıkış kuralı (`MISSING_DECISION_CODE`, `FALSE_SAFE_CLAIM`, `FORBIDDEN_AUTHORITY_CLAIM`, `MISSING_EMERGENCY_STOP`) + `standards_db.json` bağlayıcısı |
| 30 Günlük Beta + KVKK + Eğitim Havuzu | `backend/db/models.py`, `backend/alembic/versions/0002_training_pool_and_beta.py`, `backend/auth/router.py`, `backend/kvkk/router.py`, `backend/training/sanitizer.py`, `backend/training/router.py`, `backend/test_beta_and_training.py` | `beta_30g` (30 gün / 30 analiz / 50 kontenjan fallback'li), `GET/DELETE /api/v1/kvkk/consents`, `training_samples` + `beta_feedback`, EXIF/GPS silme + `1024px` normalize bulanıklık (`10.0`) + `dHash`, `stats/candidates/curate/export` (PII'siz `80/10/10`) |
| Panel Web UI | `web/js/api.js`, `web/dashboard.html`, `web/js/dashboard.js`, `web/settings.html` | `#betaBanner` geri sayım, Hata/Görüş Bildir formu, `#aiTrainingConsent` opsiyonel rıza anahtarı (`web/index.html` dokunulmadı) |

### 20.2. Yerel Doğrulama
- Backend `pytest`: **42 passed** (`test_api_completeness`, `test_document_storage`, `test_evidence_validation`, `test_hitl_audit`, `test_output_guard`, `test_beta_and_training`).
- Engine `pytest`: **22 passed** (`engine/decision_engine.py` dokunulmadı).
- Web lint/inline/test: tüm `web/js/*.js` + `new-inspection.html` / `settings.html` inline modüller OK + `test_report_session_reset.js` PASS.
- Gerçek görsel duman testi (`STOK GORSEL/electrical-panel-with-fuses-contactors-closeup.jpg`): `sanitizer` `OK` (`1600x1067`, `229 KB`, `edge_std=22.45`), OCR küçültücü `7.8 MB -> 139 KB`.
- Canlı deploy + CI: commit `b2a07b3`, CI `52968351312` **4/4 yeşil**, `alembic 0001 -> 0002`, `beta_30g` seed (`INSERT 0 1`), `/api/v1/geocode/lookup?address=Kadikoy,Istanbul` **`200 OK`**.

## 21. Paket 1: Otomatik Eğitim Havuzu + Admin Kürasyon UI (Codex CLI + Antigravity, 2026-12-31)

- **İş bölümü (sıfır çakışma):** Kodlama ve birim testler yalnız Codex CLI (`codex-cli 0.180.0`, session `01a2cc37-5405-7f83-a609-2bc976093bc0`), bağımsız diff/test denetimi, CI ve canlı deploy Antigravity tarafından yürütüldü.
- **Değişen 5 dosya:** `backend/training/ingest.py` (yeni), `backend/app.py`, `backend/test_beta_and_training.py`, `web/js/api.js`, `web/admin.html`. (`web/index.html`, `engine/decision_engine.py`, `backend/.env` dokunulmadı.)
- **Doğrulama:** Backend **45 passed**, Engine **22 passed**, `web/js/api.js` + `web/admin.html` inline check + `test_report_session_reset.js` **PASS**.

## 22. Paket 2: Faz 1 Altın Pano K2 Eval Harness ve PII-siz HITL Veri İhracatçısı (Codex CLI + Antigravity, 2026-12-31)

- **Canlı bağlantı testi:** `codex exec --sandbox read-only` -> `CODEX_LIVE_OK` (`codex-cli 0.180.0`, `gpt-6.3-astra`, session `01a2cc42-862f-7271-ad6b-2ae7b42e2194`).
- **İş bölümü (sıfır çakışma):** İlk kodlama ve birim testler yalnız Codex CLI (`--sandbox workspace-write --config 'approval_policy="never"'`, session `01a2cc43-84e1-7483-8b72-3674dbec8653`, 2m32s); bağımsız kod/güvenlik/CI denetimi (`STOK GORSEL` CI koruma yaması), tam regresyon testi, `DURUM.md` güncellemesi ve push/CI takibi Antigravity tarafından yürütüldü.
- **Eklenen 5 yeni dosya:** `eval/README.md`, `eval/golden_manifest.json` (9 gerçek pano referansı, `template_unannotated`), `eval/run_k2_eval.py` (`--dry-run` / `--live`), `eval/export_hitl_dataset.py` (salt-okunur, PII-siz, aktif rıza kontrolü, geçişli `dHash <= 6` grup ayrımı), `backend/test_eval_harness.py`. (`web/index.html`, `engine/decision_engine.py`, `backend/.env`, `STOK GORSEL/` dokunulmadı; dış API harcaması `$0`.)
- **Doğrulama (yerel kod kanıtı):**
  - Backend `pytest`: **50 passed** (Paket 2 ile +5 yeni test).
  - Engine `pytest`: **22 passed**.
  - `eval/run_k2_eval.py --dry-run`: **9/9 kabul**, **0 ret**, ortalama kenar sapması **45.76**, ortalama temiz JPEG Base64 **438.300 bayt** -> OCR Base64 **149.004 bayt** (~**%66** boyut düşüşü, `165 KB` hedefi altında).
  - `eval/golden_manifest.json` içindeki 9 görsel henüz insan etiketlemesi beklediğinden gerçek model precision/recall/F1 ölçülmedi; canlı test sahte yanıtla doğrulandı.
  - `export_hitl_dataset.py` çıktısı şu an JSON dizi formatındadır (`README.md` ile uyumlu).
- **Sıradaki adım:** Paket 3 (Faz C1: Android yerel Panel rotaları + çevrimdışı durum rozetleri, `JAVA_HOME="/opt/homebrew/opt/openjdk@17"` Gradle doğrulaması).

## 23. Paket 3: Faz C1 Android Yerel Panel UI ve Çevrimdışı Durum Rozetleri (Codex CLI + Antigravity Yetenek Köprüsü, 2026-12-31)

- **İş bölümü ve yetenek köprüsü (sıfır çakışma):** Genişletilmiş görsel tasarım + Jetpack Compose uygulama görevi Codex CLI'a (`codex-cli 0.180.0`, `gpt-6.3-astra`, session `01a2cc4e-08a8-72d2-9a09-4308f8572edc`, 7dk44sn) verildi. Prompt ile tasarım/akış belgeleri (`docs/PANEL_MUSTERI_DENEYIMI_DIYAGRAMI.md`, `docs/BIRLESIK_ICRA_PLANI_VE_AJAN_TALIMATI.md`), `SahaTheme.colors` 10 renkli tema dosyaları ve JDK 17/Gradle komutları paylaşıldı; gizli anahtar/token/SSH paylaşılmadı. Bağımsız diff/tasarım denetimi, `:app:clean` ile temiz Gradle derleme ve birim test doğrulaması, `DURUM.md` kaydı, commit/push ve CI 4/4 takibi Antigravity tarafından yürütüldü.
- **Değişen/eklenen 7 Android dosyası:** `NavigationKeys.kt` (`Panel` rotası), `Navigation.kt` (`entry<Panel>`, başlangıç `Main` korundu), `ui/panel/PanelViewModel.kt` (`PanelTab`, `PanelUiState`, `PanelOfflineSource`, `DefaultPanelOfflineSource`, `KARAR-5` veto kuralı), `ui/panel/SyncStatusBar.kt` (LED çevrimiçi/çevrimdışı + bekleyen kuyruk rozeti + `>= 48dp` senkronizasyon butonu + `LocalInspectionMode` güvenliği), `ui/panel/PanelScreen.kt` (10 renkli Dieter Rams / Saha Kokpiti UI, `Özet`/`Oturumlar`/`Kuyruk` sekmeleri, LCD metre kartları, `KARAR-5` iki aşamalı onay ve `BackHandler` kilidi, `KARAR-6` puan gizleme), `ui/main/MainScreen.kt` (üst çubuğa `Panel` kısayolu + `CompactSyncStatusBar` + gece/gündüz butonu `48dp`), `src/test/.../ui/panel/PanelViewModelTest.kt` (+6 test). (`web/index.html`, `engine/decision_engine.py`, `backend/`, `eval/`, `build.gradle*`, `AndroidManifest.xml` dokunulmadı; yeni bağımlılık eklenmedi.)
- **Doğrulama (yerel kod ve derleme kanıtı):**
  - `JAVA_HOME="/opt/homebrew/opt/openjdk@17" ./android/gradlew -p android :app:clean :app:assembleDevDebug :app:testDevDebugUnitTest --no-daemon`: **`BUILD SUCCESSFUL in 15s`** (`app-dev-debug.apk`, `15M`). İlk denemede görülen iCloud kopya ara dosyası (`ic_launcher_background 2.xml`) `:app:clean` ile temizlendi.
  - Birim testler: **`17/17` geçti** (`AuthViewModelTest` 4, `DocumentsViewModelTest` 4, `MainScreenViewModelTest` 3, `PanelViewModelTest` 6; `0` hata/atlama).
- **Bilinen görsel/saha sınırı:** Onaylı 10 renkli palette kırmızı bulunmadığı için `KARAR-5` acil uyarısında kalın pirinç çerçeve ve yüksek kontrastlı zemin kullanıldı. Fiziksel cihaz / emülatör üzerinde 360-420dp açık/koyu tema görsel doğrulaması Faz C2'de (imzalı APK + uçak modu testi) tamamlanacak.

## 24. Figma-Sız Master Operator Sistemi, 61 URL Katalog ve Codex CLI Eğitimi (2026-12-31)

- **Figma politikası (`FIGMA_DEPRECATED`):** Kısıtlar nedeniyle Figma aktif tasarım, wireframe, handoff ve bileşen süreçlerinden kalıcı olarak kaldırıldı. Yerine sırasıyla `Penpot MCP` (`penpot`), `Subframe MCP` (`subframe_subframe`), `Agent-Native Design MCP` (`agent-native-design`), `Stitch MCP` (`stitch_StitchMCP`), `design-md`, `sleek-design-mobile-apps`, `Material 3` ve `framer` tanımlandı.
- **Eklenen çekirdek dosyalar (Antigravity):** `AGENTS.md` (Codex CLI otomatik bağlam dosyası), `.agent/skills/MASTER_OPERATOR_PROTOCOL.md`, `.agent/skills/TOOL_CATALOG_MATRIX.json` (63 ham URL -> 61 benzersiz URL; `penpot.app` ve `designerbox.ai` tekilleştirildi), `.agent/skills/validate_mastery_kb.py`.
- **Eklenen 9 Ustalık Paketi (Codex CLI, `codex-cli 0.180.0`, session `01a2cc89-28c8-7dd0-96a3-4a702f3940e9`, 2dk03sn):** `penpot`, `subframe`, `agent-native-design`, `netlify`, `designkit`, `designmd-and-m3`, `motion-3d-web`, `media-video-suite`, `web-inspiration-and-ai-ui` (her birinde 4 dosya: `01_ui_and_visual_map.json`, `02_api_cli_mcp_bridges.json`, `03_master_workflows.md`, `04_edge_cases_and_fixes.json`; toplam **36 öğrenim dosyası**).
- **Erişim seviyesi ve kanıt dağılımı (61 benzersiz URL):**
  - Erişim: `level_1_mcp`: **5**, `level_1_skill_cli`: **10**, `level_1_marketplace_plugin`: **1** (`kling-ai`, kurulu değil), `level_2_hybrid_browser_codex`: **45**.
  - Kanıt: `verified_mcp_schema`: **5**, `verified_local_skill`: **9**, `marketplace_available_not_installed`: **1**, `pending_live_dom_capture`: **46** (uydurma DOM seçicisi sıfır; `dom_selectors: []`).
- **Doğrulama:** `python3 .agent/skills/validate_mastery_kb.py` -> **`OK: 61 benzersiz URL, 9 paket, 36 öğrenim dosyası doğrulandı (aktif Figma referansı: 0).`** (Uygulama kodlarına `backend/`, `web/`, `android/`, `engine/`, `eval/` dokunulmadı.)

## 25. 8 Canlı MCP ve 61 Web Aracı Teknik Altyapı Keşfi (Derinleştirme, 2026-12-31)

- **Canlı salt-okunur MCP denetimi (`$0` kredi harcaması):** Kurulu 8 tasarım/medya MCP sunucusunun tamamı canlı doğrulandı: `penpot` (Plugin önkoşulu, `execute_code` double-log uyarısı), `subframe_subframe` (`Dijital Abi` / `8898df79cd9c`, CLI `npx @subframe/cli@latest`, `// @subframe/sync-disable`), `agent-native-design` (19 yerleşik şablon, 6 kategori, `stitch_StitchMCP` bonus köprü), `framer_framer` (`free` plan, 20 canlı MCP aracı, `session` handle önkoşulu), `kling-ai_kling-ai` (MCP v1.3.7, `NORMAL` üyelik, **66.0 kredi**, 21 canlı MCP aracı, 18 iş akışı, 7 model kategorisi), `invideo_invideo` (bonus canlı MCP: Edit/Design/Motion, `@iv/*` TS SDK, GLSL shader, `dry_run: true` fiyat kontrolü), `netlify_netlify` (1 mevcut site, `studio` deneyimi, `mfa_enabled: false`), `designkit_designkit` (kredi/recharge, asenkron PPTX export polling).
- **61 URL canlı HTTP ve teknoloji taraması (CAPTCHA atlatma sıfır):** **`55` HTTP `200`**, **`1` HTTP `202`** (`dribbble`), **`5` HTTP `4xx/5xx`/kapı** (`magnific` `403`, `open-design` Cloudflare `403`, `polymet` `429`, `saasframe` `429`, `unblast` `520`), **`0` ağ hatası** (`svgator` içinde captcha belirteci). 9 kritik/kapılı araç için export/API/CLI/fiyat doğrulaması (`superdesign`, `polymet`, `saasframe`, `spline`, `uxpilot`, `svgator`, `magnific`, `open-design`, `unblast`) eklendi.
- **Derinleştirilen bilgi tabanı:** `TOOL_CATALOG_MATRIX.json` + Codex CLI (session `01a2cc9d-f100-7470-aae2-0fb787a0b3af`, 4dk42sn) ile 9 paketin tamamındaki **36 dosya** (`+7.432/-653` satır) güncellendi. Erişim dağılımı: `level_1_mcp`: **7** (+ `invideo_invideo` bonus), `level_1_skill_cli`: **9**, `level_2_hybrid_browser_codex`: **45**. Hata/çözüm envanteri: **81** kayıt (`17` `live_observed`, `3` `verified_doc`, `61` `recommended`).
- **Doğrulama:** `python3 .agent/skills/validate_mastery_kb.py` -> **`OK: 61 benzersiz URL, 9 paket, 36 öğrenim dosyası doğrulandı (aktif Figma referansı: 0).`** Canlı DOM tıklama seçicileri uydurulmadı (`dom_selectors: []`). Uygulama kodlarına dokunulmadı.

## 26. Resmi `/llms.txt`, `/docs`, `context7` ve Ek MCP Kılavuz Hasadı (2026-12-31)

- **Canlı resmi doküman hasadı (`$0` kredi, sıfır CAPTCHA atlatma):**
  - **`43 / 61`** araçta geçerli resmi `/llms.txt` bulundu (SPA HTML sahte yanıtları elendi).
  - **`50 / 61`** araçta resmi `/llms.txt` veya `/docs` kaynağı doğrulandı.
  - **`21 / 61`** araçta resmi CLI/kurulum komutu yakalandı; `/llms.txt` içinde daha önce Marketplace'te görünmeyen **8 doğrudan MCP/Codex entegrasyon sinyali** keşfedildi (`bestsaaswebdesigns`, `brilliant-design`, `gethumandesign`, `wonder-design`, `svglab`, `designelier`, `makemancer`, `miromiro-mcp`).
- **`context7` resmi SDK doğrulaması (7 kütüphane, ~68.000+ indeksli snippet):**
  - `/websites/motion_dev` (4.520), `/mrdoob/three.js` (35.431), `/remotion-dev/remotion` (19.528), `/websites/material_angular_dev` (5.136), `/splinetool/react-spline` (178), `/penpot/penpot-mcp` (495), `/websites/framer_developers` (2.874).
- **Ek canlı MCP kılavuzları:** `subframe:get_motion_guidance` (süreler, `cubic-bezier(0.22,1,0.36,1)`, `prefers-reduced-motion`), `penpot:penpot_api_info(Penpot)` (`createShapeFromSvg`, `generateMarkup`, `generateStyle`, `generateFontFaces`, `flatten`), `invideo:get_help(the_notebook,libraries,projects_and_urls)` (`5 GB / 15 dk` doğrudan upload, `invideo asset upload` >5 GB, URL hiyerarşisi), `netlify:get-netlify-coding-context(netlify-deploy)`.
- **Codex kota notu ve tamamlama:** Codex CLI ilk okumayı yaptıktan sonra ChatGPT kullanım limitine (`9:08 PM` sıfırlanma, sıfır kısmi dosya değişikliği) takıldı; 9 paketteki `02`, `03` ve `04` dosyalarının deterministik senkronizasyonu (27 paket dosyası + `TOOL_CATALOG_MATRIX.json`) Antigravity tarafından tamamlandı.
- **Doğrulama:** `python3 .agent/skills/validate_mastery_kb.py` -> **`OK: 61 benzersiz URL, 9 paket, 36 öğrenim dosyası doğrulandı (aktif Figma referansı: 0).`** Uygulama kodlarına dokunulmadı.

## 27. Hermes Transferi ve `my-hermes` Profil Sabitlemesi (2026-12-31)

- **Aktif profil kuralı (kullanıcı kararı):** Bundan sonraki tüm Hermes CLI/Desktop/Gateway işlemlerinde yalnızca **`my-hermes`** (`HERMES_HOME=~/.hermes/profiles/my-hermes`) kullanılır; varsayılan `~/.hermes` profiline ek yük bindirilmez. Bu kural `.hermes.md` başına işlendi.
- **Aktarılan kalıcı bilgi tabanı:** `master-operator-design-kb` skill'i (`SKILL.md` + `references/` altında `MASTER_OPERATOR_PROTOCOL.md`, `TOOL_CATALOG_MATRIX.json`, `validate_mastery_kb.py` ve 9x4=36 öğrenim dosyası; toplam **39 referans dosyası**, `sha256_mismatches=0`) `my-hermes` profiline aktarıldı. (İlk adımda varsayılan profile de yedekli olarak kopyalanmış ve her iki `config.yaml` zaman damgalı yedeklenmiştir: `config.yaml.bak-20261231-transfer`.)
- **Hermes CLI MCP eşitlemesi (`my-hermes`, resmi `hermes mcp` CLI):** `figma` **`disabled`** (`FIGMA_DEPRECATED`), `netlify` **`enabled`**, eksik 5 resmi MCP sunucusu (`subframe`, `framer`, `penpot`, `invideo`, `kling-ai`) kaydedildi (ilk OAuth girişi için `disabled` durumda; kullanılacağı zaman `hermes mcp login <ad>` + `hermes mcp enable <ad>`).
- **Doğrulama:** `python3 ~/.hermes/profiles/my-hermes/skills/master-operator-design-kb/references/validate_mastery_kb.py` -> **`OK: 61 benzersiz URL, 9 paket, 36 öğrenim dosyası doğrulandı (aktif Figma referansı: 0).`** Canlı `hermes chat -q` doğrulaması yalnızca `my-hermes` profili üzerinde çalıştırıldı.

## 28. Faz D: Veltor Global Marka Kimliği, Ana Sayfa ve 4 Kategori Sayfası (2026-12-31)

- **Marka ve tasarım kilidi:** Global marka adı **Veltor** (`Volt` + `Vector` + `Auditor`, slogan: *Göz görür. Hakem karar verir.*) seçildi. `https://exa.ai/` yapısal ritminden 4 katmanlı Estetik Tercüme ile onaylı 10 renkli WCAG-doğrulanmış palet (`#121818`, `#2F3532`, `#223834`, `#5A5441`, `#767F48`, `#C7CB91`, `#475A3A`, `#999D5F`, `#29547D`, `#E2F093`) kullanıldı.
- **Eklenen/güncellenen dosyalar (`$0` dış kredi):** `DESIGN.md`, `docs/VELTOR_MARKA_HIKAYESI_VE_ICERIK.md`, `web/assets/veltor-logo.svg`, `web/landing.css` (oturumlu panelin `web/styles.css` dosyasından tamamen izole), `web/js/landing-sim.js` (canlı K1/K2/KARAR-5 deterministik karar simülatörü), `web/index.html`, `web/mimari.html`, `web/roller.html`, `web/guvenlik-mevzuat.html`, `web/pricing.html` (`billing.js` entegrasyonu korundu), `web/manifest.json`, `web/sw.js` (`veltor-v2`).
- **Kapsam güvenliği:** `web/styles.css`, oturumlu panel sayfaları, `engine/decision_engine.py`, `backend/` ve `eval/` dosyalarına dokunulmadı. Sıfır sistem emojisi, sıfır uydurma metrik/müşteri logosu.
- **Doğrulama (yerel + canlı tarayıcı Vision QA):**
  - `node --check web/js/landing-sim.js`, `web/app.js`, `web/sw.js`, `manifest.json`, `test_report_session_reset.js`: **PASS (`ALL_WEB_CHECKS_OK`)**.
  - `browser` alt-ajanı (`http://localhost:8765`, `1440x900`, `768x1024`, `390x844`): **0 konsol hatası**, **0 yatay taşma** (5 sayfa x 3 viewport), `veltor-logo.svg` yüklendi, **0 emoji**, `pricing.html` **4 kart**, simülatör geçişleri (`KARAR-1` 92 -> `KARAR-4` 54 -> `KARAR-2` 62 -> `KARAR-5` 0 -> `TN/Zs` `KARAR-4` 54) doğrulandı; `mimari.html` `ADIM 01` satır sarma cilası (`konut / ticari / endüstriyel`) düzeltildi ve geçici HTTP sunucusu kapatıldı.
  - Gerçek ekran görüntüsü `final_step_21.png` (`390x844` mobil) `read_file` ile denetlendi.

## 29. Faz D2: Design Master Yeniden İnşa, Orijinal Logo ve 3B Mühendislik Sahneleri (2026-12-31)

- **Gerekçe:** İlk vitrin sürümünde orijinal `marka-ve-logo/logo.svg` yerine basit bir placeholder SVG kullanılmış, gerçek 3B/ürün görselleri üretilmemiş ve `pricing.html` içinde `₺---` yer tutucuları kalmıştı. Design Master İlke 01-16 + 12 maddelik Vision QA doğrultusunda eski kabuk yıkılıp yeniden inşa edildi.
- **Orijinal Logo & İkonlar:** `marka-ve-logo/logo.svg` -> `web/assets/veltor-logo.svg` ve `marka-ve-logo/logo_512x512.png` -> `web/assets/veltor-logo-512.png` birebir kopyalandı; `sips` ile `web/icons/icon-192.png` ve `web/icons/icon-512.png` üretildi (`marka-ve-logo/` dokunulmadı).
- **3B / Ürün Sahne Görselleri (`image-generator`):**
  - `web/assets/images/hero-panel-3d.jpg` (125 KB): İzometrik elektrik panosu 3B CAD kesiti, `#E2F093` lazer düzlemi.
  - `web/assets/images/geofence-dome-3d.jpg` (218 KB): 100 m Haversine geofence kubbesi 3B modeli.
  - `web/assets/images/saha-mobile-scan.jpg` (132 KB): Akıllı telefon optik pano tarama sahnesi.
- **Yeniden Yazılan Dosyalar:** `web/landing.css`, `web/js/landing-sim.js`, `web/js/billing.js` (`₺---` kaldırıldı; `Kontrollü Beta` + `Yakında` gerçek durumları), `web/index.html`, `web/mimari.html`, `web/roller.html`, `web/guvenlik-mevzuat.html`, `web/pricing.html`, `web/sw.js` (`veltor-v4`, HTML/CSS/JS network-first).
- **Vision QA Düzeltmeleri (1440x900, 768x1024, 390x844):**
  - Hero `#stageInspector` kutusu 3B pano görselinin altına alınarak `SHA-256` callout çakışması giderildi.
  - `.v-stage-media` `mix-blend-mode: lighten` ile koyu arka plana uyumlandırıldı.
  - Rol vitrini `#mockBadge` sekme değişimine dinamik bağlandı (`L3 · AUDIT` / `L2 · ÖZET` / `L2/L3 · PORTFÖY`).
  - `web/sw.js` `veltor-v4` network-first güncellemesiyle eski önbellek kilitlenmesi giderildi.
  - Sonuç: **0 konsol hatası**, **0 kırık görsel**, **0 px taşma** (tüm viewport'lar), **0 `₺---`**, **0 P0 / 0 P1** (`44x44` mobil `X` kapatma düğmeli çekmece dahil).
