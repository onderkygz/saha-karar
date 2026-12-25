# Tam Kapsamlı Görev Talimatı — F3 Donanım Maddeleri, Kalan Kod İşleri ve Web Nihai Ürün

**Tarih:** 26.12.2026  
**Amaç:** Kullanıcının "donanım gerektiren maddeleri kod+derleme seviyesinde tamamlayıp bana bırak" şartı için hazırlanan talimat.  
**Durum:** F0 ✅ · F1 ✅ · F2 (temel + E2E) ✅ · F3-A (derleme altyapısı) ✅ · F3-B/C (kod) ⏳ · Web nihai ⏳

---

## BÖLÜM 0 — Mevcut Durum Özeti

| Faz | Kapsam | Durum | Kanıt |
|-----|--------|-------|-------|
| F0 | Git, arşiv, klasör yapısı, CI | ✅ | `7bc5da4`..`044797d` |
| F1 | Backend (auth, DB, belge, KVKK, rapor, geocoding, HTTPS, OCI) | ✅ | `8ea2fa5`..`32074d6` |
| F2 | Web sayfaları + 177 Playwright E2E | ✅ | `b409d32`..`34e0525` |
| F3-A | Android derleme altyapısı (flavor, R8, imza, network security) | ✅ | `441b9cb` |
| F3-B/C | Android kod (modülerleştirme, Hilt, Retrofit, Room, WorkManager, kamera, auth) | ⏳ | Bu belge Bölüm 2 |
| Web nihai | Backend özelliklerinin web'e gerçek API bağlanması | ⏳ | Bu belge Bölüm 3 |

---

## BÖLÜM 1 — DONANIM GEREKTİREN F3 MADDELERİ (Kullanıcıya Bırakılır)

Bu maddeler **kod+derleme seviyesinde hazırlandı** ancak fiziksel cihaz/emülatör gerektirir. Aşağıdaki adımları kendi makinenizde yürütün.

### 1.1 İmzalı Release APK Üretimi (F3 madde 11)

**Hazır olan:** `keystore.properties.example`, R8 açık, imzalama iskeleti `build.gradle.kts`'te.

**Sizin yapacaklarınız:**
```bash
cd android/

# 1. Anahtar deposu oluşturun (KAYBETMEYIN — geri dönüşsüz, yedekleyin)
keytool -genkeypair -v -storetype PKCS12 \
  -keystore saha-karar.jks \
  -alias saha-karar \
  -keyalg RSA -keysize 2048 -validity 10000

# 2. keystore.properties oluşturun
cp keystore.properties.example keystore.properties
# Editörle şifreleri girin

# 3. İmzalı release APK
./gradlew :app:assembleProdRelease

# 4. AAB (ileride Play için)
./gradlew :app:bundleProdRelease
```

**Doğrulama:** `app/build/outputs/apk/prod/release/app-prod-release.apk` ve `.../bundle/prod/release/app-prod-release.aab` oluşmalı.

### 1.2 Fiziksel Cihaz / Emülatör Kurulumu ve Test (F3 kabul)

```bash
# APK'yı cihaza kur
adb install -r app/build/outputs/apk/prod/release/app-prod-release.apk

# Veya emulator başlat (AVD Manager'dan veya):
emulator -avd <AVD_ADI>
```

**Test edilecek senaryolar (F3 kabul kriterleri):**
- [ ] Deneme kaydı + 2FA uygulama içinden tamamlanıyor
- [ ] "Hesabı Yükselt" web ödemesine gidiyor, dönüşte rol güncelleniyor
- [ ] Belge kamerayla çekilip yükleniyor; admin onayı sonrası eksper ekranları açılıyor
- [ ] Uçak modunda fotoğraf + K1 girilip bağlantı gelince otomatik senkron oluyor
- [ ] Telefon VE tablet emülatöründe her ekran görüntüsü inceleniyor

### 1.3 Uçak Modu Senkron Kanıtı (F3 madde 6)

```bash
# 1. Uygulamayı aç, çevrimdışı ikonunu gör
# 2. Uçak moduna al: adb shell svc wifi disable && adb shell svc data disable
# 3. Fotoğraf çek + K1 gir (kuyruğa düşer)
# 4. Uçak modunu aç: adb shell svc wifi enable && adb shell svc data enable
# 5. WorkManager tetiklenir, senkron olur
# Kanıt: ekran görüntüsü + logcat
adb logcat -s WorkManager:S SyncWorker:S
```

### 1.4 Ekran Görüntüleri (390/768/1440 + telefon/tablet)

```bash
# Her ekran için:
adb shell screencap -p /sdcard/screen.png && adb pull /sdcard/screen.png
```

**İncelenecek ekranlar:** auth/, home/, newinspection/, capture/, measurement/, report/, review/, settings/, documents/.

---

## BÖLÜM 2 — KALAN F3 KOD İŞLERİ (F3-B / F3-C)

Derleme altyapısı (F3-A) hazır. Şu kod işleri kaldı. Her biri `assembleDevDebug` ile doğrulanmalıdır.

### F3-B: Veri Katmanı

| # | İş | Dosya | Doğrulama |
|---|-----|-------|-----------|
| B1 | Retrofit + OkHttp + kotlinx.serialization API arayüzü | `data/remote/SahaKararApi.kt` | compile |
| B2 | Token Authenticator (refresh) | `data/remote/TokenAuthenticator.kt` | compile |
| B3 | Room veritabanı + DAO (oturum, fotoğraf kuyruğu, K1, rapor önbellek) | `data/local/AppDatabase.kt`, `Dao.kt` | compile + unit test |
| B4 | WorkManager senkron kuyruğu | `data/sync/SyncWorker.kt` | compile |
| B5 | `HttpURLConnection` kodunu kaldır | `data/OracleRepository.kt` | compile |
| B6 | `/plan/upload` çağrısını temizle | `OracleRepository.kt` | compile |

### F3-C: Mimari + Ekranlar

| # | İş | Paket | Doğrulama |
|---|-----|-------|-----------|
| C1 | Hilt DI | `di/` | compile |
| C2 | `MainScreen.kt` (1961 satır) böl: `auth/`, `subscription/`, `documents/`, `home/`, `newinspection/`, `capture/`, `measurement/`, `report/`, `review/`, `settings/` | `ui/` | compile |
| C3 | Auth ekranları (giriş, 2FA TOTP, kayıt) + Keystore token | `ui/auth/` | compile + UI test |
| C4 | CameraX belge çekimi (kenar rehberi, netlik uyarısı) | `ui/documents/` | compile |
| C5 | Konum API 30+ `getCurrentLocation()` | `ui/capture/` | compile |
| C6 | Tablet 600dp+ iki bölmeli | `ui/home/` | compile |
| C7 | ViewModel + Room DAO unit testleri | `test/` | `testDevDebugUnitTest` |
| C8 | Compose UI testleri (giriş+2FA, belge, ekspertiz) | `androidTest/` | `connectedDevDebugAndroidTest` (cihaz) |

---

## BÖLÜM 3 — WEB NİHAİ ÜRÜN (F2 Tamamlama)

F3 bitince web'e gerçek API bağlanması. Mevcut TODO/statik veriler kaldırılacak.

| # | İş | Sayfa/Modül | API |
|---|-----|-------------|-----|
| W1 | Giriş/kayıt/2FA gerçek API | `login.html`, `register.html`, `2fa.html`, `js/auth.js` | `/api/v1/auth/*` |
| W2 | Oturum geçmişi gerçek | `dashboard.html`, `js/dashboard.js` | `GET /api/v1/sessions` (yeni uç) |
| W3 | Ekspertiz wizard gerçek | `new-inspection.html` | `/api/v1/sessions/*` |
| W4 | Rapor gerçek (L2/L3, PDF, QR) | `report.html` | `/api/v1/sessions/{id}/report`, `/report/download` |
| W5 | Belgelerim gerçek | `documents.html`, `js/documents.js` | `/api/v1/documents/*` |
| W6 | Admin belge kuyruğu gerçek | `admin.html` | `/api/v1/documents/admin/*` |
| W7 | KVKK export/sil gerçek | `settings.html` | `/api/v1/kvkk/*` |
| W8 | Deneme sayacı gerçek | `dashboard.html` | `GET /api/v1/auth/me` (yeni uç) |
| W9 | Backend eksik uçları ekle | `backend/` | `GET /api/v1/auth/me`, `GET /api/v1/sessions` (liste) |

---

## BÖLÜM 4 — ARAYÜZ KONUMLANDIRMA + ETKİLEŞMİ MANTIĞI

| # | İş | Dosya |
|---|-----|-------|
| U1 | Navigasyon güncelle (tüm sayfalar erişilebilir) | tüm HTML, `js/` |
| U2 | `UI_COMPONENT_MAP.md` güncelle (yeni konumlar, API eşlemesi) | `docs/UI_COMPONENT_MAP.md` |
| U3 | Etkileşim akışları (giriş→2FA→panel, kayıt→doğrulama, belge→onay) | `docs/UI_COMPONENT_MAP.md` Bölüm 5 |

---

## BÖLÜM 5 — SIRALAMA

1. F3-B (veri katmanı) → derleme doğrula
2. F3-C (mimari+ekranlar) → derleme + unit test doğrula
3. **DONANIM:** Bölüm 1 maddelerini kullanıcı yürütür (imza, cihaz, uçak modu, ekran görüntüleri)
4. Web nihai (Bölüm 3) → Playwright E2E
5. Arayüz konumlandırma (Bölüm 4)
6. F4 (QA/güvenlik/yayın)

---

**Not:** Bu belge kullanıcı şartı gereği yazıldı. Donanım maddeleri (Bölüm 1) kod+derleme seviyesinde hazırlandı; kullanıcıya bırakıldı. Kalan kod işleri (Bölüm 2-4) sırayla yürütülecektir.
