# Saha Karar: Panel Ekranı Deterministik Müşteri Deneyimi Diyagramı (Web + Android)

**Sonuç:** Web ana sayfası (`index.html`) kapsam dışı tutularak, Saha Karar uygulamasının **Panel ekranındaki tüm çalışma mantığı** (kimlik doğrulama, rol/abonelik kapıları, 4 adımlı ekspertiz, `KARAR-1..6` deterministik motoru, belge/hakem/admin kuyrukları, profil/KVKK ve Android çevrimdışı senkronizasyon) 6 deterministik Mermaid diyagramı ve durum sözleşmesiyle aşağıda kilitlenmiştir.

**Versiyon:** 1.0
**Tarih:** 26.12.2026
**Kaynaklar:** `engine/decision_engine.py`, `backend/app.py`, `web/dashboard.html`, `web/js/dashboard.js`, `web/new-inspection.html`, `web/documents.html`, `web/review.html`, `web/admin.html`, `web/profile.html`, `web/settings.html`, `web/report.html`, `android/app/src/main/kotlin/com/dijitalabi/sahakarar/Navigation.kt`, `docs/UX_MIMARISI_VE_KOMPONENT_HARITASI.md`.

---

## 1. Kapsam ve Tasarım İlkeleri

- **Kapsam Dışı:** Web ana sayfası (`index.html`) bu dokümanın dışındadır. Müşteri deneyimi doğrudan kimlik doğrulama ve **Panel kabuğundan** başlar.
- **Tek Durum Makinesi, İki Yerel Sunum:** Web Panel (`web/dashboard.html` ve bağlı panel sayfaları) ile Android Panel (`Navigation.kt` üzerinden Jetpack Compose) birebir aynı deterministik durum makinesini ve API sözleşmesini kullanır. Android yalnızca yerel sunum katmanını (Bottom Navigation / `NavDisplay`, yerel kamera, GPS `getCurrentLocation()`, `OfflineDatabase` + `SyncWorker`, harici tarayıcı `ACTION_VIEW` ile paket yükseltme) özelleştirir.
- **Değişmez Güvenlik ve İş Kuralları:**
  1. `KARAR-5` acil can güvenliği uyarısı kapatılamaz, atlanamaz ve hiçbir abonelik/deneme kilidi (paywall) arkasına konmaz.
  2. K1 fiziksel ölçümü tamamlanmadan asla `KARAR-1 (GÜVENLİ)` üretilmez; sonuç `KARAR-4` olarak kilitlenir.
  3. HITL 5 kuralı gereği AI K2 çıktısı daima `AI Önerisi` rozetiyle gelir, gerekçe tek tıkla açılır, insan onayı olmadan kesinleşmez, düzenleme eski-yeni farkını tutar ve her işlem `audit_log` tablosuna yazılır.
  4. `emlakci` ve `eksper` rollerinin mesleki yetkileri (L3 rapor, Hakem Kuyruğu, çoklu portföy) belge admin tarafından onaylanmadan açılmaz (`403`).
  5. Her raporda ve PDF çıktısında zorunlu yetki sınırı kaydı ("belgesel/teknik uzman görüşüdür; resmi mahkeme bilirkişi raporu, sertifika veya canlı çalışma yetkisi değildir") korunur.

---

## 2. Diyagram 1: Panel Giriş, Auth, 2FA, Abonelik ve Rol Kapısı

```mermaid
flowchart TD
    START["Panel Açılışı (Web / Android)"] --> JWT{"JWT Token Var mı? (localStorage / TokenStore)"}
    JWT -- "Hayır" --> AUTH_ENTRY["Giriş / Kayıt Seçimi"]
    AUTH_ENTRY --> LOGIN["Giriş Ekranı (login.html / AuthScreen)"]
    AUTH_ENTRY --> REG["Kayıt: 7 Günlük Alıcı Deneme (register.html)"]
    AUTH_ENTRY --> PAYLINK["Ödeme Sonrası Tek Kullanımlık Güvenli Link"]
    REG --> ME_CALL
    PAYLINK --> ME_CALL
    LOGIN --> LOGIN_POST["POST /api/v1/auth/login"]
    LOGIN_POST -- "Hata (401/429)" --> LOGIN_ERR["authError Göster ve Formda Kal"]
    LOGIN_ERR --> LOGIN
    LOGIN_POST -- "requires_2fa == true" --> TOTP["2FA Doğrulama (TOTP 6 Hane)"]
    TOTP -- "Geçersiz Kod" --> TOTP
    TOTP -- "Doğrulandı" --> ME_CALL
    LOGIN_POST -- "requires_2fa == false" --> ME_CALL["GET /api/v1/auth/me"]
    JWT -- "Evet" --> ME_CHECK["GET /api/v1/auth/me (Token Kontrolü)"]
    ME_CHECK -- "401 ve Refresh Başarısız" --> LOGIN
    ME_CHECK -- "401 ve Refresh Başarılı" --> ME_CALL
    ME_CHECK -- "200 OK" --> GATES
    ME_CALL --> GATES["Deterministik Yetki ve Güvenlik Kapıları"]

    GATES --> EMERGENCY["Acil Güvenlik Kapısı (KARAR-5): Her Durumda Erişilebilir (Paywall Dışı)"]
    GATES --> SUB{"subscription_status == expired?"}
    SUB -- "Evet" --> PAYWALL["Yeni Ekspertiz Kilitli (Geçmiş Okuma Açık)"]
    PAYWALL --> UPGRADE["Paket Yükselt (Web: /pricing.html, Android: ACTION_VIEW)"]
    SUB -- "Hayır (active / trial)" --> ROLE{"Kullanıcı Rolü ve Belge Durumu"}

    ROLE -- "emlakci veya eksper, document_status != approved" --> DOC_GATE["Mesleki Yetkiler 403 Kilitli (none / pending / rejected)"]
    DOC_GATE --> DOC_ROUTE["Belgelerim Yönlendirmesi (documents.html / DocumentsRoute)"]
    ROLE -- "admin" --> SHELL_ADMIN["Panel Kabuğu: Tüm Sekmeler + Admin Panel Açık"]
    ROLE -- "eksper, document_status == approved" --> SHELL_EXPERT["Panel Kabuğu: L3 + Hakem Kuyruğu Açık"]
    ROLE -- "emlakci, document_status == approved" --> SHELL_AGENT["Panel Kabuğu: Çoklu Portföy + L2/Paket L3 Açık"]
    ROLE -- "alici (deneme / bireysel)" --> SHELL_BUYER["Panel Kabuğu: L2 Ekspertiz + Yükseltme Açık"]
```

---

## 3. Diyagram 2: Panel Ana Kabuğu ve Rol Bazlı Navigasyon (Web + Android Eşlemesi)

```mermaid
flowchart LR
    SHELL["Panel Kabuğu (Web Topbar / Android BottomNav)"] --> STATUS["Üst Durum Şeridi: Rol ve Belge Rozeti, trialCounter, Çevrimdışı / Senkron Rozeti, Çıkış"]
    SHELL --> HISTORY["Oturum Geçmişi (GET /api/v1/sessions)"]
    HISTORY --> H_LOAD["loading (Skeleton Text)"]
    HISTORY --> H_EMPTY["empty (İkon + Yeni Ekspertiz CTA)"]
    HISTORY --> H_ERR["error (Hata + Tekrar Dene)"]
    HISTORY --> H_DATA["data (Filtre / Arama + Rapor Linki)"]
    H_DATA --> REPORT_VIEW["Rapor Ekranı (report.html / Android Rapor)"]

    SHELL --> ACTIONS["Hızlı İşlemler ve Alt Sekmeler"]
    ACTIONS --> NEW_INSP["Yeni Ekspertiz (new-inspection.html / Android MainScreen)"]
    ACTIONS --> DOCS["Belgelerim (documents.html / Android DocumentsRoute)"]
    ACTIONS --> REVIEW["Hakem Kuyruğu (review.html - Yalnız Onaylı Eksper ve Admin)"]
    ACTIONS --> ADMIN["Admin Panel (admin.html - Yalnız Admin)"]
    ACTIONS --> PROFILE["Profil ve Ayarlar (profile.html, settings.html, 2fa.html / Android Profil)"]
```

| İşlev | Web Panel Karşılığı | Android Panel Karşılığı (Tasarım Sözleşmesi) | Yetki Kuralı |
| :--- | :--- | :--- | :--- |
| Giriş / 2FA | `login.html`, `2fa-login.html` | `Auth` rotası (`AuthScreen`) | Herkes (girişsiz) |
| Panel / Oturum Geçmişi | `dashboard.html` | Ana sekme: Oturumlarım (çevrimdışı kuyruk dahil) | Giriş yapmış tüm roller |
| Yeni Ekspertiz (4 Adım) | `new-inspection.html` | `Main` rotası (`MainScreen` yerel sihirbaz) | Aktif abonelik (`KARAR-5` hariç) |
| Belgelerim | `documents.html` | `Documents` rotası (`DocumentsRoute` + kamera) | Giriş yapmış tüm roller |
| Hakem Kuyruğu | `review.html` | Eksper sekmesi (onaylı eksperde görünür) | Onaylı `eksper` ve `admin` |
| Admin Panel | `admin.html` | Web odaklı (mobilde yalnız bildirim/ozet veya gizli) | Yalnız `admin` |
| Profil / Güvenlik / KVKK | `profile.html`, `settings.html`, `2fa.html` | Profil sekmesi + `ACTION_VIEW` yükseltme | Giriş yapmış tüm roller |

---

## 4. Diyagram 3: 4 Adımlı Çekirdek Ekspertiz ve Deterministik `KARAR-1..6` Karar Ağacı

```mermaid
flowchart TD
    S1["Adım 1: Ön Kontrol, Adres ve Geofence"] --> EMERG_Q{"Aktif Çarpma, Yanık/Kıvılcım veya Islak Hacimde Açık 230V?"}
    EMERG_Q -- "Evet" --> K5["KARAR-5: Skor 0, Puanlama Durur, Kapatılamaz Enerji Kesme Uyarısı"]
    EMERG_Q -- "Hayır" --> SCOPE_Q{"Kapsam Dışı Talep mi? (OUT_OF_SCOPE_DOMAINS)"}
    SCOPE_Q -- "Evet" --> K6["KARAR-6: Kapsam Dışı / Yetkili Merci Sevki (Skor Yok)"]
    SCOPE_Q -- "Hayır" --> FORM1["Tesis Formu (address, facility_class, earthing_system, installation_status, supply_phase)"]
    FORM1 --> CREATE_S["POST /api/v1/sessions"]
    CREATE_S --> GEO["Geocoding + GPS (POST /api/v1/sessions/{id}/location)"]
    GEO --> GEO_MODE{"GEOFENCE_MODE ve Konum Sonucu"}
    GEO_MODE -- "strict + Eşleşmedi" --> GEO_BLOCK["LOCATION_MISMATCH: Görsel Tarama Bloklu (Adım 2 Kapalı)"]
    GEO_MODE -- "test_bypass" --> GEO_TEST["TEST_MODE_LOCATION_UNVERIFIED Damgası ile Geçiş"]
    GEO_MODE -- "Eşleşti" --> GEO_OK["30 dk Konum Bileti ile Geçiş"]

    GEO_TEST --> S2
    GEO_OK --> S2["Adım 2: Fotoğraf, Vision K2 ve HITL 5 Kuralı"]
    S2 --> FILE_VAL{"Dosya Doğrulama (Maks 10 MB, JPEG/PNG/PDF, Önizleme, SHA-256)"}
    FILE_VAL -- "Geçersiz" --> FILE_ERR["invalid Durumu: Formda Kal ve Hata Göster"]
    FILE_ERR --> S2
    FILE_VAL -- "Geçerli" --> VISION["POST /api/v1/sessions/{id}/vision/upload"]
    VISION --> AI_CARD["AI K2 Bulguları: AI Önerisi Rozeti + Açılır Gerekçe"]
    AI_CARD --> HITL{"HITL İnsan Kararı"}
    HITL -- "Onayla" --> AUDIT_H["audit_log Kaydı (Kesinleşmiş K2)"]
    HITL -- "Düzelt" --> EDIT_H["Eski ve Yeni Değer İzi Tut"] --> AUDIT_H
    HITL -- "Reddet" --> REJ_H["Bulgu Reddedildi + Gerekçe"] --> AUDIT_H

    AUDIT_H --> S3["Adım 3: K1 Fiziksel Ölçümleri"]
    S3 --> MEAS_IN["earth_resistance_ohm, meger_insulation_mohm, rcd_test_result (+ TN: loop_impedance_zs_ohm, IT: imd_verified)"]
    MEAS_IN --> EV_POST["POST /api/v1/sessions/{id}/evidence"]
    EV_POST -- "422 INVALID_MEASUREMENT" --> K4_INV["KARAR-4 (GEÇERSİZ ÖLÇÜM): Formda Kal ve Hatalı Alanları Göster"]
    K4_INV --> S3
    EV_POST -- "200 OK" --> ENGINE["Deterministik Karar Motoru (engine/decision_engine.py v3.2)"]

    ENGINE --> D1{"only_k4? (K1 ve K2 Yok)"}
    D1 -- "Evet" --> K4_SUS["KARAR-4: VERİ YETERSİZ (ASKIDA, Skor Yok)"]
    D1 -- "Hayır" --> D2{"Cat A > 0 veya score < 50? (Cat A Tavan Maks 45)"}
    D2 -- "Evet" --> K3["KARAR-3: RİSKLİ - UZAK DURULMALI"]
    D2 -- "Hayır" --> D3{"rcd_30ma == unreadable ve !k1_complete?"}
    D3 -- "Evet" --> K4_RCD["KARAR-4: VERİ YETERSİZ (PANO KAPAĞI + K1 ŞART)"]
    D3 -- "Hayır" --> D4{"Cat B > 0 veya Cat C > 0 veya score < 80?"}
    D4 -- "Evet" --> K2["KARAR-2: REVİZYON ŞART"]
    D4 -- "Hayır" --> D5{"!k1_complete?"}
    D5 -- "Evet" --> K4_K1["KARAR-4: VERİ YETERSİZ (K1 ÖLÇÜM ŞART)"]
    D5 -- "Hayır" --> D6{"(TN ve Zs Eksik) veya (IT ve IMD Yok)?"}
    D6 -- "Evet" --> K4_SYS["KARAR-4: VERİ YETERSİZ (SİSTEM KORUMA ÖLÇÜMÜ ŞART)"]
    D6 -- "Hayır" --> K1["KARAR-1: GÜVENLİ (Skor 80-100)"]

    K5 --> S4["Adım 4: Rapor, PDF, QR ve Paylaşım"]
    K6 --> S4
    K4_SUS --> S4
    K3 --> S4
    K4_RCD --> S4
    K2 --> S4
    K4_K1 --> S4
    K4_SYS --> S4
    K1 --> S4
    S4 --> REP_GEN["L2 (Alıcı) veya L3 7 Bölümlü (Onaylı Eksper / Paket) + Zorunlu Yetki Sınırı"]
    REP_GEN --> REP_OUT["PDF İndir, Paylaş ve QR Doğrulama (/verify/{report_number})"]
```

---

## 5. Diyagram 4: Mesleki Belge Onayı, Eksper Hakem Kuyruğu ve Admin Akışı

```mermaid
flowchart TD
    subgraph USER_DOC ["Kullanıcı Belge Akışı (documents.html / DocumentsRoute)"]
        U1["Belge Türü Seçimi (4 Tür)"] --> U2["Dosya Seç / Kamera (Maks 10 MB, JPEG/PNG/PDF + Önizleme)"]
        U2 -- "Geçersiz" --> U_ERR["docError Göster (Boyut / MIME)"] --> U2
        U2 -- "Geçerli" --> U3["POST /api/v1/documents/upload"]
        U3 --> OCI["OCI Object Storage (saha-karar-docs) + Durum: beklemede"]
    end

    subgraph ADMIN_FLOW ["Admin İnceleme (admin.html)"]
        A1["GET /api/v1/documents/admin/queue"] --> A2["Kısa Ömürlü PAR ile Belge Önizleme"]
        A2 --> A3{"Admin Kararı"}
        A3 -- "Onayla" --> A_OK["document_status = approved, Rol Yetkileri Açılır + audit_log"]
        A3 -- "Reddet (Gerekçe Zorunlu)" --> A_REJ["document_status = rejected + Red Gerekçesi + audit_log"]
        A_REJ --> U_REUP["Kullanıcıda Gerekçe ve Yeniden Yükle Butonu"] --> U2
    end

    OCI --> A1

    subgraph REVIEW_FLOW ["Eksper Hakem Kuyruğu (review.html)"]
        R1["GET /api/v1/review/queue (Yalnız Onaylı Eksper / Admin)"] --> R2["Oturum Detayı: Fotoğraf + AI K2 + K1 + Gerekçe Alanı"]
        R2 --> R3{"Hakem Kararı (Gerekçe Zorunlu)"}
        R3 -- "Onayla / Düzelt / Reddet" --> R4["POST /api/v1/review/decide + audit_log"]
    end

    A_OK --> R1
```

---

## 6. Diyagram 5: Profil, Abonelik Yükseltme, Güvenlik (2FA) ve KVKK Akışı

```mermaid
flowchart LR
    PROF["Profil ve Ayarlar (GET /api/v1/auth/me)"] --> SUB_TAB["Abonelik"]
    PROF --> SEC_TAB["Güvenlik"]
    PROF --> KVKK_TAB["KVKK ve Veri"]

    SUB_TAB --> UPG["Paketi Yükselt (Web: /pricing.html, Android: ACTION_VIEW)"]
    UPG --> CHK["Ödeme (Sandbox) + Webhook Doğrulama"]
    CHK --> PRO_CHK{"Mesleki Paket mi? (emlakci / eksper)"}
    PRO_CHK -- "Evet" --> DOC_LINK["Belgelerim Kapısına Sevk"]
    PRO_CHK -- "Hayır" --> ACTIVE["Yeni Kota ve Paket Aktif"]

    SEC_TAB --> TOTP_SET["2FA Kurulum (TOTP QR + 10 Yedek Kod)"]
    SEC_TAB --> TOTP_OFF["2FA Kapat"]
    SEC_TAB --> PWD_RST["Şifre Sıfırlama Bağlantısı"]

    KVKK_TAB --> CONS["Rıza Kayıtları"]
    KVKK_TAB --> EXPORT["Veri Dışa Aktar (JSON İndir)"]
    KVKK_TAB --> DEL_REQ["Hesabı Sil (Çift Onay Modal -> 30 Gün Sonra Kalıcı Silme)"]
```

---

## 7. Diyagram 6: Android Panel Çevrimdışı (Offline-First) ve Senkronizasyon Makinesi

```mermaid
stateDiagram-v2
    [*] --> AgKontrol
    AgKontrol --> Cevrimici: Bağlantı Var
    AgKontrol --> Cevrimdisi: Uçak Modu / Şantiye Bodrum

    state Cevrimici {
        [*] --> RetrofitCagrisi
        RetrofitCagrisi --> Basarili: 200 OK
        RetrofitCagrisi --> TokenYenile: 401 Unauthorized
        TokenYenile --> RetrofitCagrisi: Refresh Başarılı
        TokenYenile --> AuthRotasi: Refresh Başarısız
    }

    state Cevrimdisi {
        [*] --> YerelKayit
        YerelKayit --> PENDING_SYNC: Fotoğraf + K1 + Taslak (OfflineDatabase SQLite)
        PENDING_SYNC --> KuyrukRozeti: Kullanıcıya Çevrimdışı Kuyruk Sayısı Göster
    }

    PENDING_SYNC --> SyncCalisiyor: Ağ Geri Geldi (WorkManager SyncWorker)
    SyncCalisiyor --> SYNCED: 200 OK (Sırayla Gönderildi)
    SyncCalisiyor --> SYNC_NEEDS_USER_ACTION: 422 veya 403 (Sessizce Silinmez, Düzenleme Bekler)
    SyncCalisiyor --> RETRY_SCHEDULED: 5xx veya Ağ Kesintisi (Backoff)
    RETRY_SCHEDULED --> SyncCalisiyor: Yeniden Deneme Zamanı
    SYNC_NEEDS_USER_ACTION --> PENDING_SYNC: Kullanıcı Düzeltip Tekrar Kuyruğa Aldı
    SYNCED --> [*]
```

---

## 8. Deterministik UI Durum Sözleşmesi (Web ve Android Ortak)

| # | Alan | Zorunlu Durumlar | Kural |
| :- | :--- | :--- | :--- |
| 1 | Her Form | `hidden`, `loading`, `error` (`role="alert"`), `success` (`role="status"`) | Web'de `#authError/#authSuccess/#authLoading` (kapsama göre `#docError`, `#reviewError`); Android'de ViewModel state alanı |
| 2 | Her Liste | `loading`, `empty` (açıklama + CTA), `error` (Tekrar Dene), `data` | `#sessionHistory`, `#myDocuments`, `#reviewQueue`, `#adminDocumentQueue`, Android `LazyColumn` |
| 3 | Her Buton | `default`, `hover/pressed`, `focus-visible`, `loading`, `disabled` | İstek sürerken veya zorunlu alan eksikken `disabled` zorunlu |
| 4 | KARAR Kartları | `KARAR-1` Yeşil, `KARAR-2` Sarı, `KARAR-3` Kırmızı, `KARAR-4` Gri, `KARAR-5` Kırmızı kalın çerçeve + kapatılamaz, `KARAR-6` Mavi | `KARAR-5` hiçbir koşulda gizlenemez veya kapatılamaz |
| 5 | Dosya Yükleme | `empty`, `selected` (önizleme), `invalid` (>10 MB veya yanlış MIME), `uploading`, `uploaded` (SHA-256) | JPEG, PNG veya PDF; maks. 10 MB; Android'de kamera/galeri, web'de `accept` + önizleme |

---

## 9. Mevcut Kod-Tasarım Hizalama Farkları (Kod Okumasından Kanıtlı)

Aşağıdaki farklar bu görev kapsamında kod düzenlenmeden yalnızca raporlanmıştır:

| # | Dosya / Katman | Mevcut Durum (Kanıt) | Hedef Diyagram Beklentisi |
| :- | :--- | :--- | :--- |
| 1 | `web/js/dashboard.js` vs. `web/report.html` | `dashboard.js` satır 57 `/report.html?session_id=...` üretirken, `report.html` satır 51 `params.get('session')` okuyor (`new-inspection.html` de `?session=` kullanıyor). | Tek sorgu parametresi (`session` veya her ikisini destekleme) ile rapor bağlantısının kırılmaması. |
| 2 | `web/new-inspection.html` | Adım 1'de `KARAR-5` acil belirti kontrol kutuları HTML formunda yer almıyor; Adım 2 submit işleyicisi `vision/upload` çağrısı yapmadan Adım 3'e geçiyor. | Diyagram 3'teki `KARAR-5` ön kontrol kapısı, `vision/upload`, 10 MB/MIME önizleme ve HITL Onayla/Düzelt/Reddet adımının bağlanması. |
| 3 | `web/dashboard.html` | Hızlı İşlemler bölümündeki `Hakem Kuyruğu` (`/review.html`) bağlantısı tüm kullanıcılara görünür durumda; `admin.html` bağlantısı ise panelde yok (API `403` ile koruyor). | `GET /api/v1/auth/me` yanıtındaki `role` ve `document_status` değerlerine göre `Hakem Kuyruğu` (yalnız onaylı `eksper`/`admin`) ve `Admin` (yalnız `admin`) bağlantılarının UI'da koşullu gösterilmesi. |
| 4 | `android/.../Navigation.kt` | Android navigasyonunda şu an 3 rota (`Main`, `Auth`, `Documents`) tanımlı. | Android Panel tasarımında bu dokümandaki 6 diyagramın (Oturumlarım, 4 adımlı yerel ekspertiz, Belgelerim, onaylı eksper için Hakem Kuyruğu, Profil/2FA/KVKK ve `OfflineDatabase`/`SyncWorker` durum rozetleri) alt sekme ve rota sözleşmesi olarak kullanılması. |
