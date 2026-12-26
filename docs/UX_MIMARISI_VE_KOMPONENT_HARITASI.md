# Saha Karar: Bütüncül Kullanıcı Deneyimi (UX) Mimarisi, Subframe Komponent Eşlemesi ve Web Wireframe Sözleşmesi

**Versiyon:** 2.0 (Ürün Mimarisi Tam Kapsam)
**Tarih:** 25.12.2026
**Kaynaklar:** `web/` (8 HTML + 6 JS modülü), `backend/` (34 API ucu), Subframe (`projectId: 8898df79cd9c`, `Dijital Abi`, 47 komponent), `URUN_TAMAMLAMA_PROMPTU.md` (v2).
**Tasarım Köprüsü:** Subframe Komponent Kütüphanesi -> Figma Wireframe Dosyası -> `web/` Kod Katmanı.

---

## 1. Yetenek ve Araç Mimarisi

| Katman | Araç / Konum | Rolü |
| :--- | :--- | :--- |
| **Komponent Kaynağı** | Subframe (`8898df79cd9c`, `Dijital Abi`) | 47 üretim hazır UI komponenti (`Button`, `Text Field`, `Select`, `Alert`, `Badge`, `Table`, `Stepper`, `Drawer`, `Dialog`, `Skeleton Text`, `Loader`, `Tabs`, `Accordion`, `Default Page Layout`, vb.) |
| **UX & Wireframe** | Figma (`create_new_file` + 5 sayfa) | Akış diyagramları, state matrisi, 16 masaüstü (1440px) + 3 mobil (390px) wireframe |
| **Marka Tokenları** | `web/styles.css` + `marka-ve-logo/` | `#F4F1EA` kağıt, `#FFFDF8` yüzey, `#161D21` mürekkep, `#DDFE52` asit vurgu + 5 semantik KARAR paleti |
| **Uygulama Katmanı** | `web/` (PWA, ES modüller) + `backend/` (FastAPI, PostgreSQL, OCI Object Storage `saha-karar-docs`) | Gerçek API bağlantısı, JWT + 2FA, Geofence, Vision HITL, K1 doğrulama, PDF + QR |

---

## 2. Marka ve Renk Tokenları

| Token | Hex | Kullanım Alanı | Kontrast / Not |
| :--- | :--- | :--- | :--- |
| `--paper` | `#F4F1EA` | Sayfa ana arka planı | Sıcak editoryal zemin |
| `--surface` | `#FFFDF8` | Kart, form, tablo ve modal yüzeyi | `--ink` ile 12.6:1+ |
| `--ink` | `#161D21` | Ana metin, koyu başlık ve primary buton zemini | Yüksek kontrast (WCAG AAA) |
| `--muted` | `#5C676D` | Yardımcı açıklama, meta bilgi, placeholder | WCAG AA uyumlu |
| `--acid` | `#DDFE52` | Marka vurgusu, koyu buton üstü metin, aktif rozet | Yalnız `#161D21` metin/zemin ile eşleşir |
| `--ok-ink` / `--ok-bg` | `#176B3E` / `#E6F4EC` | `KARAR-1`, onaylandı, başarılı bildirim | Güvenli durumlar |
| `--warn-ink` / `--warn-bg` | `#7A4D00` / `#FFF4DC` | `KARAR-2`, beklemede, deneme uyarısı | Revizyon ve uyarı |
| `--danger-ink` / `--danger-bg` | `#9B241C` / `#FDECEB` | `KARAR-3`, `KARAR-5` (kalın çerçeve), reddedildi, hata | Kritik tehlike ve engeller |
| `--info-ink` / `--info-bg` | `#174F85` / `#E8F1FA` | `KARAR-6`, bilgi kutusu, AI önerisi | Bilgilendirme ve sevk |
| `--neutral-bg` | `#ECEAE3` | `KARAR-4`, disabled yüzey, pasif alan | Veri yetersiz / kilitli |

---

## 3. Uçtan Uca Kullanıcı Yolculuğu ve Dallanma Kuralları

```mermaid
flowchart LR
    A["1. Ziyaretçi<br>index / pricing"] --> B{"Paket Seçimi"}
    B -- "Alıcı Deneme (7 gün)" --> C["register.html<br>E-posta + Şifre + KVKK"]
    C --> D["E-posta Doğrulama<br>ve 2FA Kurulumu"]
    D --> E["dashboard.html<br>Deneme Aktif"]
    B -- "Alıcı Bireysel / Emlakçı / Eksper" --> P["checkout.html<br>Ödeme (Sandbox)"]
    P -- "Webhook doğrulandı" --> Q{"Tamamlama"}
    Q -- "Aynı oturum / E-posta link" --> C
    E --> R{"Meslek Paketi mi?"}
    R -- "Evet (Emlakçı/Eksper)" --> DOC["documents.html<br>10 MB JPEG/PNG/PDF + Önizleme"]
    DOC --> ADM["admin.html<br>Admin İnceleme Kuyruğu"]
    ADM -- "Onay" --> CORE["new-inspection.html<br>4 Adımlı Ekspertiz"]
    ADM -- "Red + Gerekçe" --> DOC
    R -- "Hayır" --> CORE
    CORE --> REP["report.html + /verify/{no}<br>PDF + QR + Yetki Sınırı"]
    CORE -. "Eksper Rolü" .-> REV["review.html<br>Hakem Onay Kuyruğu"]
```

### Kritik İş ve Güvenlik Kuralları (Tüm Ekranlarda Geçerli)
1. **KARAR-5 Acil Veto:** Aktif elektrik çarpması, yanık kokusu, kıvılcım veya ıslak hacimde açık 230V beyanında tüm akış durur. Kırmızı, kalın çerçeveli ve **kapatılamaz** acil enerji kesme banner'ı gösterilir. Deneme süresi dolmuş hesaplarda dahi asla paywall arkasına konmaz.
2. **K1 Kilidi:** Topraklama Ohm, Meger MΩ ve RCD testi girilmeden asla `KARAR-1 (GÜVENLİ)` üretilmez; karar `KARAR-4 (VERİ YETERSİZ · K1 ölçüm şart)` olarak kilitlenir.
3. **HITL 5 Kuralı (Göz ve Hakem Ayrımı):**
   - AI çıktısı arayüzde `AI Önerisi` rozetiyle gösterilir.
   - Gerekçe tek tıkla açılır (Accordion/Drawer).
   - İnsan onayı olmadan kesinleşmez.
   - Düzenleme yapılırsa eski ve yeni değer yan yana izlenir.
   - Her AI çıktısı, düzenleme ve onay `audit_log` tablosuna yazılır.
4. **Mesleki Yetki Kapısı:** `eksper` ve `emlakci` rol yetkileri (L3 rapor, `review.html`, çoklu portföy) belge admin tarafından onaylanmadan açılmaz (`403`).
5. **Yetki Sınırı Kaydı:** Her raporda ve PDF çıktısında "belgesel/teknik uzman görüşüdür; resmi mahkeme bilirkişi raporu, sertifika veya canlı çalışma yetkisi değildir" ibaresi korunur.

---

## 4. Rol x Yetki Matrisi

| Ekran / Özellik | Ziyaretçi | Alıcı Deneme (7g) | Alıcı Bireysel | Emlakçı (Belge Onaylı) | Eksper (Belge Onaylı) | Admin |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Landing / Paketler / QR Doğrulama | Evet | Evet | Evet | Evet | Evet | Evet |
| Yeni Ekspertiz (L2 Rapor) | Hayır | Kotalı | Evet | Evet | Evet | Evet |
| L3 Bilirkişi Ön Raporu | Hayır | Hayır | Hayır | Paket bazlı | Evet | Evet |
| Çoklu Portföy / Müşteri Paylaşımı | Hayır | Hayır | Hayır | Evet | Evet | Evet |
| Mesleki Belge Yükleme (`documents.html`) | Hayır | Yükseltmede | Yükseltmede | Zorunlu | Zorunlu | Hayır |
| Eksper Hakem Kuyruğu (`review.html`) | Hayır | Hayır | Hayır | Hayır | Evet | Evet |
| Admin Belge / Paket / Audit (`admin.html`) | Hayır | Hayır | Hayır | Hayır | Hayır | Evet |
| KARAR-5 Acil Güvenlik Uyarısı | Evet | Evet | Evet | Evet | Evet | Evet |

---

## 5. Tasarımcı İçin 5 Kritik Kuralın Teknik Sözleşmesi

| # | Kural | Zorunlu Komponent / ID | Subframe Karşılığı | Görsel State'ler |
| :- | :--- | :--- | :--- | :--- |
| 1 | **Her Form** | `#authError`, `#authSuccess`, `#authLoading` (form kapsamına göre `#docError`, `#docSuccess` vb.) | `Alert` (error/success) + `Loader` | `hidden` / `error` (role="alert") / `success` (role="status") / `loading` |
| 2 | **Her Liste** | `#sessionHistory`, `#myDocuments`, `#reviewQueue`, `#adminQueue` | `Skeleton Text` + `Alert` + `Icon with background` | `loading` (iskelet satır) / `empty` (ikon + açıklama + CTA) / `error` (hata + Tekrar Dene) / `data` |
| 3 | **Her Buton** | `.btn-primary`, `.btn-outline`, `.btn-danger`, `.btn-sm`, `.btn-block` | `Button` | `default` / `hover` / `focus-visible` / `loading` / **`disabled`** (opaklık düşümü + `cursor: not-allowed`) |
| 4 | **KARAR Kartları** | `.decision-card.decision-KARAR-1..6` | `Alert` + `Badge` + `Progress` | KARAR-1 Yeşil, KARAR-2 Sarı, KARAR-3 Kırmızı, KARAR-4 Gri, KARAR-5 Kırmızı kalın border + kapatılamaz, KARAR-6 Mavi |
| 5 | **Dosya Yükleme** | `#documentFile` / `#photoFile` + `#documentPreview` | `Button` + `Badge` + `Alert` | `empty` (sürükle/seç) / `selected` (`img` veya PDF ikon+ad+boyut) / `invalid` (>10 MB veya yanlış MIME) / `uploading` / `uploaded` (SHA-256) |

---

## 6. Subframe Komponent Eşleme Tablosu (`projectId: 8898df79cd9c`)

| Subframe Komponent | Subframe ID | Saha Karar Kullanımı | URL |
| :--- | :--- | :--- | :--- |
| `Default Page Layout` | `a57b1c43-310a-493f-b807-8cc88e2452cf` | Tüm web sayfalarının ana kabuğu | https://app.subframe.com/8898df79cd9c/design/a57b1c43-310a-493f-b807-8cc88e2452cf/edit |
| `Sidebar with sections` | `f4047c8b-cfb4-4761-b9cf-fbcae8a9b9b5` | Admin ve Eksper masaüstü kenar menüsü | https://app.subframe.com/8898df79cd9c/design/f4047c8b-cfb4-4761-b9cf-fbcae8a9b9b5/edit |
| `Button` | `3b777358-b86b-40af-9327-891efc6826fe` | Tüm aksiyon butonları (disabled/loading dahil) | https://app.subframe.com/8898df79cd9c/design/3b777358-b86b-40af-9327-891efc6826fe/edit |
| `Text Field` | `be48ca43-f8e7-4c0e-8870-d219ea11abfe` | E-posta, şifre, adres, K1 sayısal girişleri | https://app.subframe.com/8898df79cd9c/design/be48ca43-f8e7-4c0e-8870-d219ea11abfe/edit |
| `Text Area` | `4ec05ee8-8f1c-46b2-b863-5419aa7f5cce` | Red/onay gerekçesi, eksper notu | https://app.subframe.com/8898df79cd9c/design/4ec05ee8-8f1c-46b2-b863-5419aa7f5cce/edit |
| `Select` | `bb88f90b-8c43-4b73-9c2f-3558ce7838f3` | Belge türü, tesis sınıfı, şebeke, faz, RCD, dil | https://app.subframe.com/8898df79cd9c/design/bb88f90b-8c43-4b73-9c2f-3558ce7838f3/edit |
| `Checkbox` | `3816e3b5-c48c-499b-b45e-0777c6972523` | Kullanım koşulları, KVKK onayı, acil belirti beyanı | https://app.subframe.com/8898df79cd9c/design/3816e3b5-c48c-499b-b45e-0777c6972523/edit |
| `Radio Card Group` | `6d5193b8-6043-4dc1-aad5-7f902ef872df` | Paket seçimi, fotoğraf türü seçimi | https://app.subframe.com/8898df79cd9c/design/6d5193b8-6043-4dc1-aad5-7f902ef872df/edit |
| `Alert` | `3a65613d-d546-467c-80f4-aaba6a7edcd5` | `#authError`, `#authSuccess`, `#offlineBanner`, `KARAR-1..6`, hata state | https://app.subframe.com/8898df79cd9c/design/3a65613d-d546-467c-80f4-aaba6a7edcd5/edit |
| `Badge` | `97bdb082-1124-4dd7-a335-b14b822d0157` | Belge durumları (`beklemede/onaylandi/reddedildi`), `AI Önerisi`, trial counter | https://app.subframe.com/8898df79cd9c/design/97bdb082-1124-4dd7-a335-b14b822d0157/edit |
| `Loader` | `f2e570c8-e463-45c2-aae9-a960146bc5d5` | `#authLoading` ve buton içi bekleme | https://app.subframe.com/8898df79cd9c/design/f2e570c8-e463-45c2-aae9-a960146bc5d5/edit |
| `Skeleton Text` | `a9aae3f0-955e-4607-a272-374f1dc18f4b` | Liste `loading` state (`#sessionHistory`, `#myDocuments`, kuyruklar) | https://app.subframe.com/8898df79cd9c/design/a9aae3f0-955e-4607-a272-374f1dc18f4b/edit |
| `Stepper` | `3c5d47dc-1b1a-45d9-b244-18422d7bfb56` | `new-inspection.html` 4 adımlı sihirbaz | https://app.subframe.com/8898df79cd9c/design/3c5d47dc-1b1a-45d9-b244-18422d7bfb56/edit |
| `Progress` | `60964db0-a1bf-428b-b9d5-f34cdf58ea77` | 0-100 ekspertiz skoru ve dosya yükleme çubuğu | https://app.subframe.com/8898df79cd9c/design/60964db0-a1bf-428b-b9d5-f34cdf58ea77/edit |
| `Table` | `142dfde7-d0cc-48a1-a04c-a08ab2252633` | `#sessionHistory`, `review.html`, `admin.html`, audit log | https://app.subframe.com/8898df79cd9c/design/142dfde7-d0cc-48a1-a04c-a08ab2252633/edit |
| `Drawer` | `1e71b2cb-8d72-4e67-b368-8805179e9444` | Eksper hakem inceleme ve admin belge önizleme çekmecesi | https://app.subframe.com/8898df79cd9c/design/1e71b2cb-8d72-4e67-b368-8805179e9444/edit |
| `Dialog` | `ca59db17-43fb-4247-8094-3c55162e902d` | Hesap silme (KVKK), belge red gerekçesi onayı | https://app.subframe.com/8898df79cd9c/design/ca59db17-43fb-4247-8094-3c55162e902d/edit |
| `Tabs` | `e1ad5091-8ad8-4319-b1f7-3e47f0256c20` | Admin (Belgeler/Paketler/Kullanıcılar/Audit), Ayarlar (Profil/2FA/KVKK) | https://app.subframe.com/8898df79cd9c/design/e1ad5091-8ad8-4319-b1f7-3e47f0256c20/edit |
| `Accordion` | `d2e81e20-863a-4027-826a-991d8910efd9` | Pricing SSS ve HITL "Neden?" gerekçe açılımı | https://app.subframe.com/8898df79cd9c/design/d2e81e20-863a-4027-826a-991d8910efd9/edit |
| `Copy to clipboard button` | `e8c76626-6462-4f2f-b595-38d530d427e8` | 2FA yedek kodlar, SHA-256 hash, rapor doğrulama linki | https://app.subframe.com/8898df79cd9c/design/e8c76626-6462-4f2f-b595-38d530d427e8/edit |
| `Toast` | `2c7966c2-a95d-468a-83fe-bf196b95be7a` | Kopyalandı, çevrimdışı kuyruğa alındı bildirimleri | https://app.subframe.com/8898df79cd9c/design/2c7966c2-a95d-468a-83fe-bf196b95be7a/edit |
| `Switch` | `7a464794-9ea9-4040-b1de-5bfb2ce599d9` | 2FA, e-posta hatırlatma tercihleri | https://app.subframe.com/8898df79cd9c/design/7a464794-9ea9-4040-b1de-5bfb2ce599d9/edit |
| `Breadcrumbs` | `8898334b-a66f-4ee8-8bd1-afcfa8e37cc0` | Alt sayfa ve rapor navigasyonu | https://app.subframe.com/8898df79cd9c/design/8898334b-a66f-4ee8-8bd1-afcfa8e37cc0/edit |
| `Icon with background` | `c5d68c0e-4c0c-4cff-8d8c-6ff334859b3a` | Hızlı aksiyon kartları ve empty state ikonları | https://app.subframe.com/8898df79cd9c/design/c5d68c0e-4c0c-4cff-8d8c-6ff334859b3a/edit |

---

## 7. Eksiksiz 16 Ekran + 3 Mobil Ekran Haritası (Kodda Var + Eksik Ürün Ekranları)

### 7.1. Kamu ve Üyelik Akışı (Figma Sayfa 02)

| # | Ekran | Kod Durumu | API Uçları | Kritik Komponentler ve Aksiyonlar |
| :- | :--- | :--- | :--- | :--- |
| 01 | `index.html` (Landing) | Mevcut | `navigator.onLine` | `#offlineBanner`, `.topbar`, Hero + statik `KARAR-1` mockup, 4 özellik kartı, 3 adım, CTA (`→ /pricing.html`, `→ /register.html`), Footer + yasal linkler |
| 02 | `pricing.html` (Paketler) | Mevcut | `GET /api/v1/plans` (hedef) | 4 paket kartı (`Alıcı Deneme 7g`, `Alıcı Bireysel`, `Emlakçı [vurgulu]`, `Eksper`), CTA dallanması (`deneme → /register.html`, `diğer → /checkout.html?plan=`), SSS `Accordion` |
| 03 | `checkout.html` (Ödeme + Güvenli Link) | **Eksik (Eklendi)** | `POST /api/v1/checkout`, `POST /api/v1/payments/webhook`, `POST /api/v1/registration/complete` | Sandbox notu (`EK-03`), paket özeti, ödeme formu (barındırılan), `#authError/#authSuccess/#authLoading`, aynı oturumda yönlendirme veya e-posta ile tek kullanımlık link (24s) |
| 04 | `register.html` (Kayıt) | Mevcut | `POST /api/v1/auth/register` | `#authError/#authSuccess/#authLoading`, `#registerEmail`, `#registerPassword` (min 8), `#registerConfirmPassword`, `#agreeTerms`, `#agreeKVKK`, `Submit` (disabled + loading) |
| 05 | `login.html` (Giriş) | Mevcut | `POST /api/v1/auth/login` | `#authError/#authSuccess/#authLoading`, `#loginEmail`, `#loginPassword`, `Submit`, `requires_2fa=true → /2fa-login.html`, `false → /dashboard.html`, Şifremi Unuttum + Kayıt linkleri |
| 06 | `2fa.html` / `2fa-login.html` / `password-reset.html` | **Eksik (Eklendi)** | `POST /api/v1/auth/2fa/setup`, `/verify`, `/disable`, `/password-reset/request`, `/confirm` | TOTP QR kod, 10 yedek kod + `Copy to clipboard`, 6 haneli doğrulama, e-posta OTP alternatifi, şifre sıfırlama (`#authError/#authSuccess/#authLoading` zorunlu) |

### 7.2. Çekirdek Ekspertiz Akışı (Figma Sayfa 03)

| # | Ekran | Kod Durumu | API Uçları | Kritik Komponentler ve Aksiyonlar |
| :- | :--- | :--- | :--- | :--- |
| 07 | `dashboard.html` (Panel) | Mevcut | `GET /api/v1/auth/me`, `POST /api/v1/auth/logout`, `GET /api/v1/sessions` (hedef) | `.topbar`, `#trialCounter` (aktif / `.expired`), rol & belge durum bandı, 4 Hızlı Aksiyon kartı, `#sessionHistory` (`loading` / `empty` / `error` / `list` + filtre/arama) |
| 08 | `new-inspection.html` Adım 1 (Adres & Geofence) | Mevcut | `GET /api/v1/geocoding/lookup`, `POST /api/v1/sessions`, `POST /api/v1/sessions/{id}/location` | `Stepper` (1/4), **KARAR-5 acil belirti kontrolü** (işaretlenirse akış durur!), adres + geocoding, `facility_class`, `earthing_system`, `installation_status`, `supply_phase`, GPS check-in + 30 dk bilet rozeti |
| 09 | `new-inspection.html` Adım 2 (Fotoğraf & HITL) | Mevcut (HITL genişletildi) | `POST /api/v1/sessions/{id}/vision/upload` | `photo_type` seçici, **10 MB JPEG/PNG/PDF** yükleme + önizleme + SHA-256, `AI Önerisi` K2 kartları, tek tıkla gerekçe `Accordion`, eski->yeni düzenleme izi, Onayla / Düzelt butonları |
| 10 | `new-inspection.html` Adım 3 (K1 Ölçümleri) | Mevcut | `POST /api/v1/sessions/{id}/evidence` | `earth_resistance_ohm`, `meger_insulation_mohm`, `rcd_test_result`, 422 aralık doğrulama, **K1 eksikse GÜVENLİ kilitli** uyarı kutusu, `Sonucu Hesapla → Adım 4` |
| 11 | `report.html` & Adım 4 (Karar & Rapor) | Mevcut | `GET /api/v1/sessions/{id}/report`, `POST /api/v1/reporting/generate/{id}`, `GET /api/v1/reporting/download/{no}` | `KARAR-1..6` kartı, 0-100 `Progress` skor, konum damgası, 7 bölümlü rapor gövdesi, QR kod, `#downloadPdf`, `#shareReport`, zorunlu yetki sınırı kaydı |
| 12 | `/verify/{report_number}` (QR Doğrulama) | Backend hazır, UI ekranı | `GET /api/v1/reporting/verify/{report_number}` | Girişsiz kamusal doğrulama kartı: rapor numarası, tarih, KARAR kodu, SHA-256 bütünlük, "Orijinal / Geçersiz" rozeti, yetki sınırı notu |

### 7.3. Belge, Hakem, Admin, KVKK ve Mobil 390px (Figma Sayfa 04)

| # | Ekran | Kod Durumu | API Uçları | Kritik Komponentler ve Aksiyonlar |
| :- | :--- | :--- | :--- | :--- |
| 13 | `documents.html` (Belgelerim) | Mevcut | `POST /api/v1/documents/upload`, `GET /api/v1/documents/me/documents`, `DELETE /api/v1/documents/me/documents/{id}` | `#docError/#docSuccess`, `#documentType` (4 tür), `#documentFile` (10 MB JPEG/PNG/PDF, mobil `capture="environment"`), `#documentPreview`, `#documentSubmitBtn` (disabled), `#myDocuments` (`loading/empty/error/list`), durum rozeti, red gerekçesi + `.btn-reupload` |
| 14 | `review.html` (Eksper Hakem Kuyruğu) | **Eksik (Eklendi)** | `GET /api/v1/review/queue`, `POST /api/v1/review/decide` | Yalnız belge onaylı `eksper`: `Table` kuyruğu + `Drawer` inceleme paneli (fotoğraf + AI K2 + K1 + gerekçe), Onayla / Düzelt / Reddet + `audit_log` izi |
| 15 | `admin.html` (Admin Paneli) | **Eksik (Eklendi)** | `GET /api/v1/documents/admin/queue`, `GET /api/v1/documents/admin/documents/{id}`, `POST /api/v1/documents/admin/documents/{id}/decision` | `Tabs` (Belge Kuyruğu / Paketler / Kullanıcılar / Audit Log), OCI PAR kısa ömürlü belge önizleme, Onayla / Reddet + zorunlu red gerekçesi |
| 16 | `settings.html` (Profil, 2FA, KVKK) | **Eksik (Eklendi)** | `GET /api/v1/auth/me`, `POST /api/v1/kvkk/consents`, `GET /api/v1/kvkk/me/export`, `DELETE /api/v1/kvkk/me` | Abonelik & "Hesabı Yükselt" (`→ /pricing.html`), 2FA `Switch`, rıza kayıtları, Veri İndir (JSON), Hesabı Sil (`Dialog` çift onay) |
| 17-19 | Mobil 390px Wireframes | Tasarım hedefi | Aynı API uçları | Dashboard 390px, Yeni Ekspertiz Fotoğraf/K1 390px, Belgelerim Kamera 390px (yapışkan alt CTA, tek sütun, dokunmatik 44px+ hedefler) |

---

## 8. Erişilebilirlik (WCAG 2.2 AA) ve Duyarlı Kurallar

- **Skip Link:** Tüm sayfalarda `#main-content` atlama bağlantısı.
- **Formlar:** Her input bağlı `<label>` taşır; hata/başarı alanları `role="alert"` / `role="status"` ile anons edilir.
- **Klavye & Odak:** Görünür `:focus-visible` halkası; `Dialog` ve `Drawer` içinde focus trap + `Esc` ile kapanma.
- **Breakpoint'ler:** Mobil `< 768px` (390px kanıt), Tablet `768px - 1024px` (2 sütun grid), Masaüstü `> 1024px` (1440px kanıt, 3-4 sütun).
- **Kodu Yazılmamış API Notu:** Mevcut `web/` dokümanındaki `GET /api/v1/sessions` liste ucu ve `GET /api/v1/plans` ucu backend'de henüz eklenmediyse `dashboard.html` ve `pricing.html` açıkça `empty` / `statik yer tutucu` durumuyla çalışır ve gerçek uç eklendiğinde bağlanır.
