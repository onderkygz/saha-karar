# Saha Karar — Arayüz Komponent Haritası (F2)

**Versiyon:** 1.0  
**Tarih:** 25.12.2026  
**Amaç:** Tasarımcıların hangi komponenti nerede kullanacağını, API bağlantılarını ve state yönetimini bilmesini sağlar.

---

## 1. Mimari Genel Bakış

```
web/
├── index.html          → Landing Page (public)
├── login.html          → Giriş (public)
├── register.html       → Kayıt (public)
├── dashboard.html      → Panel (auth required)
├── documents.html      → Belgelerim (auth required)
├── pricing.html        → Paketler (public)
├── new-inspection.html → Yeni Ekspertiz Wizard (auth required)
├── report.html         → Rapor Görüntüleme (auth required)
├── js/
│   ├── api.js          → API istemcisi + token yönetimi
│   ├── auth.js         → Kimlik doğrulama modülü
│   ├── billing.js      → Abonelik/ödeme modülü
│   ├── documents.js    → Mesleki belge modülü
│   ├── dashboard.js    → Panel modülü
│   └── register-sw.js  → Service worker kaydı
└── sw.js               → Service Worker (PWA)
```

---

## 2. Sayfa → Komponent Eşlemesi

### 2.1 Landing Page (`index.html`)

| Komponent | ID/Class | API Bağlantısı | State | Açıklama |
|-----------|----------|----------------|-------|----------|
| Offline Banner | `#offlineBanner` | `navigator.onLine` | `hidden` / visible | Çevrimdışı uyarısı |
| Topbar | `.topbar` | — | — | Logo + nav |
| Hero Section | `.hero` | — | — | Başlık, CTA butonları |
| Feature Grid | `.feature-grid` | — | — | 4 özellik kartı |
| How It Works | `.steps` | — | — | 3 adım + oklar |
| CTA Section | `.cta-section` | — | — | Kayıt çağrısı |
| Footer | `.footer` | — | — | Linkler, telif |

**Tasarım Notu:** Hero'daki mockup ekranı (`hero-mockup`) KARAR-1 örneği gösterir. Gerçek API verisi değil, statik illustrasyondur.

---

### 2.2 Login Page (`login.html`)

| Komponent | ID/Class | API Bağlantısı | State | Açıklama |
|-----------|----------|----------------|-------|----------|
| Auth Card | `.auth-card` | — | — | Form container |
| Error Alert | `#authError` | — | `hidden` / `.error` | Hata mesajı |
| Success Alert | `#authSuccess` | — | `hidden` / `.success` | Başarı mesajı |
| Loading | `#authLoading` | — | `hidden` / visible | "İşleniyor..." |
| Email Input | `#loginEmail` | — | — | `type="email"`, required |
| Password Input | `#loginPassword` | — | — | `type="password"`, required |
| Submit Button | `button[type="submit"]` | `POST /api/v1/auth/login` | — | "Giriş Yap" |
| Forgot Password Link | `a[href="/password-reset.html"]` | — | — | "Şifremi Unuttum" |
| Register Link | `a[href="/register.html"]` | — | — | "Hesap Oluştur" |

**API Akışı:**
```
POST /api/v1/auth/login
Body: { email, password }
Response: { access_token, refresh_token, requires_2fa }
→ requires_2fa=true → /2fa.html
→ requires_2fa=false → /dashboard.html
```

---

### 2.3 Register Page (`register.html`)

| Komponent | ID/Class | API Bağlantısı | State | Açıklama |
|-----------|----------|----------------|-------|----------|
| Auth Card | `.auth-card` | — | — | Form container |
| Error Alert | `#authError` | — | `hidden` / `.error` | Hata mesajı |
| Success Alert | `#authSuccess` | — | `hidden` / `.success` | Başarı mesajı |
| Loading | `#authLoading` | — | `hidden` / visible | "İşleniyor..." |
| Email Input | `#registerEmail` | — | — | `type="email"`, required |
| Password Input | `#registerPassword` | — | — | `minlength="8"` |
| Confirm Password | `#registerConfirmPassword` | — | — | Eşleşme kontrolü |
| Terms Checkbox | `#agreeTerms` | — | required | Kullanım koşulları |
| KVKK Checkbox | `#agreeKVKK` | — | required | Aydınlatma metni |
| Submit Button | `button[type="submit"]` | `POST /api/v1/auth/register` | — | "Ücretsiz Hesap Oluştur" |
| Login Link | `a[href="/login.html"]` | — | — | "Giriş Yapın" |

**API Akışı:**
```
POST /api/v1/auth/register
Body: { email, password }
Response: { message, user_id }
→ Başarılı → /login.html (2sn sonra)
```

---

### 2.4 Dashboard (`dashboard.html`)

| Komponent | ID/Class | API Bağlantısı | State | Açıklama |
|-----------|----------|----------------|-------|----------|
| Topbar | `.topbar` | — | — | Logo + trial counter + logout |
| Trial Counter | `#trialCounter` | `GET /api/v1/auth/me` | `hidden` / visible / `.expired` | "Deneme: X gün kaldı" |
| Logout Button | `#logoutBtn` | `POST /api/v1/auth/logout` | — | "Çıkış" |
| Session History | `#sessionHistory` | `GET /api/v1/sessions` (gelecek) | `empty-state` / list | Oturum kartları |
| Quick Actions Grid | `.action-grid` | — | — | 4 kart: Yeni, Belgeler, Profil, Ayarlar |
| Action Card | `.action-card` | — | — | İkon + etiket |

**Trial Counter Mantığı:**
```javascript
if (subscription_status === 'trial' && trial_ends_at) {
  daysLeft = ceil((trial_ends_at - now) / day)
  if (daysLeft > 0) → "Deneme: X gün kaldı"
  else → "Deneme süresi doldu" + .expired class
}
```

---

### 2.5 Documents Page (`documents.html`)

| Komponent | ID/Class | API Bağlantısı | State | Açıklama |
|-----------|----------|----------------|-------|----------|
| Error Alert | `#docError` | — | `hidden` / `.error` | Hata mesajı |
| Success Alert | `#docSuccess` | — | `hidden` / `.success` | Başarı mesajı |
| Document Type Select | `#documentType` | — | — | 4 seçenek |
| File Input | `#documentFile` | — | — | `accept="image/jpeg,image/png,application/pdf"` |
| File Preview | `#documentPreview` | — | `empty` / `img` / `pdf-text` | Önizleme |
| Submit Button | `#documentSubmitBtn` | `POST /api/v1/documents/upload` | `disabled` / enabled | "Yükle" |
| Documents List | `#myDocuments` | `GET /api/v1/documents/me/documents` | `loading` / `empty` / list | Belge kartları |
| Document Card | `.document-card` | — | — | Tek belge |
| Document Status Badge | `.document-status` | — | `.status-beklemede` / `.status-onaylandi` / `.status-reddedildi` | Durum rozeti |
| Reupload Button | `.btn-reupload` | — | — | Sadece `reddedildi` durumunda |

**Belge Türleri:**
| Değer | Etiket |
|-------|--------|
| `eksper_uyelik` | Eksper Üyelik Belgesi (EMO) |
| `emlakci_sertifika` | Emlakçı Sertifika Belgesi |
| `mesleki_sorumluluk` | Mesleki Sorumluluk Sigortası |
| `diger` | Diğer |

**Dosya Validasyonu:**
```javascript
allowedTypes = ['image/jpeg', 'image/png', 'application/pdf']
maxSize = 10 * 1024 * 1024 // 10 MB
```

---

### 2.6 Pricing Page (`pricing.html`)

| Komponent | ID/Class | API Bağlantısı | State | Açıklama |
|-----------|----------|----------------|-------|----------|
| Pricing Grid | `#pricingCards` | — | JS ile render | 4 paket kartı |
| Pricing Card | `.pricing-card` | — | — | Tek paket |
| Highlighted Card | `.pricing-card.highlighted` | — | — | Emlakçı (önerilen) |
| Price | `.price` | — | — | "Ücretsiz" / "₺---" |
| Features List | `.features` | — | — | `<ul>` liste |
| CTA Button | `.btn-cta` | — | — | Paket seçimi |
| FAQ Item | `.faq-item` | — | `<details>` / `<summary>` | Açılır kapanır |

**Paket Verisi (statik, JS içinde):**
```javascript
plans = [
  { id: 'alici_deneme', name: 'Alıcı Deneme', price: 'Ücretsiz', duration: '7 gün' },
  { id: 'alici_bireysel', name: 'Alıcı (Bireysel)', price: '₺---', duration: 'Aylık' },
  { id: 'emlakci', name: 'Emlakçı', price: '₺---', duration: 'Aylık', highlighted: true },
  { id: 'eksper', name: 'Eksper', price: '₺---', duration: 'Aylık' }
]
```

**CTA Yönlendirme:**
```
alici_deneme → /register.html?plan=alici_deneme
diğerleri → /checkout.html?plan={planId}
```

---

### 2.7 New Inspection Wizard (`new-inspection.html`)

| Komponent | ID/Class | API Bağlantısı | State | Açıklama |
|-----------|----------|----------------|-------|----------|
| Wizard Container | `#inspectionWizard` | — | — | 4 adımlı sihirbaz |
| Wizard Step | `.wizard-step[data-step]` | — | `.active` / hidden | Her adım |
| Step 1: Address Form | `#wizardStep1` | `POST /api/v1/sessions` | — | Adres + tesis bilgileri |
| Step 2: Photo Form | `#wizardStep2` | `POST /api/v1/sessions/{id}/vision/upload` | — | Fotoğraf yükleme |
| Step 3: K1 Form | `#wizardStep3` | `POST /api/v1/sessions/{id}/evidence` | — | Ölçüm girişi |
| Step 4: Report | `#reportResult` | `GET /api/v1/sessions/{id}/report` | `loading` / content | Karar + rapor |
| Back Buttons | `#backToStep1`, `#backToStep2` | — | — | Geri navigasyon |
| Decision Card | `.decision-card` | — | `.decision-KARAR-1` .. `.decision-KARAR-6` | Karar kartı |

**Wizard Adımları:**

| Adım | Başlık | API | Alanlar |
|------|--------|-----|---------|
| 1 | Adres ve Tesis Bilgileri | `POST /api/v1/sessions` | address, facility_class, earthing_system, installation_status, supply_phase |
| 2 | Fotoğraf Çek | `POST .../vision/upload` | photo_type, file |
| 3 | K1 Ölçümleri | `POST .../evidence` | earth_resistance_ohm, meger_insulation_mohm, rcd_test_result |
| 4 | Sonuç ve Rapor | `GET .../report` | — |

**KARAR Kart Renkleri:**
| KARAR | Renk | Anlam |
|-------|------|-------|
| KARAR-1 | Yeşil (`--ok-bg`) | GÜVENLİ |
| KARAR-2 | Sarı (`--warn-bg`) | REVİZYON ŞART |
| KARAR-3 | Kırmızı (`--danger-bg`) | RİSKLİ |
| KARAR-4 | Gri (`--neutral-bg`) | VERİ YETERSİZ |
| KARAR-5 | Kırmızı + border | ACİL MÜDAHALE |
| KARAR-6 | Mavi (`--info-bg`) | KAPSAM DIŞI |

---

### 2.8 Report Page (`report.html`)

| Komponent | ID/Class | API Bağlantısı | State | Açıklama |
|-----------|----------|----------------|-------|----------|
| Report Content | `#reportContent` | `GET /api/v1/sessions/{id}/report` | `loading` / content / `error-state` | Rapor içeriği |
| Report Header | `.report-header` | — | — | KARAR + skor |
| Report Body | `.report-body` | — | — | Markdown → `<pre>` |
| Report QR | `.report-qr` | — | — | QR kod image |
| Download PDF | `#downloadPdf` | `GET /api/v1/report/download/{number}` | — | PDF indirme |
| Share Button | `#shareReport` | `navigator.share` / clipboard | — | Paylaş |
| Back to Dashboard | `a[href="/dashboard.html"]` | — | — | Panele dön |

---

## 3. Ortak Komponentler (Tüm Sayfalarda)

### 3.1 Topbar

```html
<header class="topbar">
  <div class="brand-lockup">
    <div class="brand-mark"><!-- SVG logo --></div>
    <div class="brand-text">
      <strong>Saha Karar</strong>
      <span>{Sayfa Adı}</span>
    </div>
  </div>
  <nav class="topbar-nav">
    <!-- Sayfaya göre değişir -->
  </nav>
</header>
```

**State:** Her sayfada farklı nav linkleri.

### 3.2 Footer

```html
<footer class="footer">
  <div class="footer-content">
    <div class="footer-brand">...</div>
    <nav class="footer-links">...</nav>
  </div>
  <p class="footer-copy">...</p>
</footer>
```

### 3.3 Alert Components

| Component | Class | Varyantlar |
|-----------|-------|------------|
| Alert | `.alert` | `.error`, `.success` |
| Loading | `.loading` | — |
| Hidden | `.hidden` | `display: none` |

### 3.4 Button Components

| Component | Class | Varyantlar |
|-----------|-------|------------|
| Button | `.btn` | `.btn-primary`, `.btn-outline` |
| Size | — | `.btn-lg`, `.btn-sm` |
| Block | `.btn-block` | `width: 100%` |

### 3.5 Form Components

| Component | Class | Açıklama |
|-----------|-------|----------|
| Form Group | `.form-group` | Label + input + small |
| Form Row | `.form-row` | Yan yana 2 input |
| Checkbox Group | `.checkbox-group` | Checkbox + label |
| Select | `select` | Dropdown |

---

## 4. API Endpoint → Komponent Eşlemesi

| Endpoint | Metot | Kullanıldığı Sayfa | Komponent |
|----------|-------|-------------------|-----------|
| `/api/v1/auth/register` | POST | register.html | Submit button |
| `/api/v1/auth/login` | POST | login.html | Submit button |
| `/api/v1/auth/refresh` | POST | (otomatik) | Token yenileme |
| `/api/v1/auth/2fa/setup` | POST | 2fa.html | QR container |
| `/api/v1/auth/2fa/verify` | POST | 2fa.html, 2fa-login | Verify form |
| `/api/v1/sessions` | POST | new-inspection.html | Step 1 form |
| `/api/v1/sessions/{id}` | GET | report.html | Report load |
| `/api/v1/sessions/{id}/vision/upload` | POST | new-inspection.html | Step 2 form |
| `/api/v1/sessions/{id}/evidence` | POST | new-inspection.html | Step 3 form |
| `/api/v1/sessions/{id}/report` | GET | report.html | Report content |
| `/api/v1/documents/upload` | POST | documents.html | Submit button |
| `/api/v1/documents/me/documents` | GET | documents.html | Documents list |
| `/api/v1/kvkk/me/export` | GET | settings.html (gelecek) | Export button |
| `/api/v1/kvkk/me` | DELETE | settings.html (gelecek) | Delete button |
| `/api/v1/review/queue` | GET | admin.html (gelecek) | Queue list |
| `/api/v1/review/decide` | POST | admin.html (gelecek) | Decision buttons |
| `/api/v1/report/download/{number}` | GET | report.html | Download button |

---

## 5. State Yönetimi

### 5.1 Token State (sessionStorage)

| Key | Açıklama |
|-----|----------|
| `sk_access_token` | JWT access token |
| `sk_refresh_token` | JWT refresh token |

### 5.2 Authentication State

```javascript
tokenManager.isAuthenticated() → boolean
tokenManager.getAccessToken() → string | null
tokenManager.clear() → void
```

### 5.3 Page State Pattern

Her sayfa şu state'leri yönetir:

| State | Değerler | Gösterim |
|-------|----------|----------|
| `loading` | boolean | `.loading` visible |
| `error` | string \| null | `.alert.error` visible |
| `success` | string \| null | `.alert.success` visible |
| `data` | array \| object | İçerik render |
| `empty` | boolean | `.empty-state` visible |

---

## 6. Responsive Breakpoint'lar

| Breakpoint | Genişlik | Değişiklikler |
|------------|----------|---------------|
| Mobile | < 768px | Hero tek sütun, steps dikey, footer stacked |
| Tablet | 768px - 1024px | Feature grid 2 sütun |
| Desktop | > 1024px | Tam layout, 4 sütun feature grid |

---

## 7. Erişilebilirlik (WCAG 2.2 AA)

| Komponent | Erişilebilirlik Özelliği |
|-----------|-------------------------|
| Skip Link | `#main-content` href |
| Form Labels | Tüm input'lar `<label>` ile ilişkili |
| Alert Roles | `role="alert"`, `role="status"` |
| Button States | `disabled` attribute |
| Color Contrast | `--ink` on `--paper` = 12.6:1 |
| Focus States | `:focus` outline |
| Image Alt | Tüm `<img>` etiketlerinde `alt` |

---

## 8. Tasarımcı İçin Hızlı Referans

### Yeni Sayfa Eklerken:

1. **Topbar** ekle (logo + nav)
2. **Main content** alanı (`id="main-content"`)
3. **Footer** ekle
4. **Alert** komponentleri (error, success, loading)
5. **Form** komponentleri (gerekliyse)
6. **API** entegrasyonu (`js/api.js` metodları)
7. **Responsive** kontrol (390, 768, 1440)
8. **Erişilebilirlik** kontrol (label, role, alt)

### CSS Değişkenleri:

```css
--paper: #f4f1ea;        /* Arka plan */
--surface: #fffdf8;      /* Kart arka planı */
--ink: #161d21;          /* Ana metin */
--muted: #5c676d;        /* İkincil metin */
--acid: #ddfe52;         /* Vurgu (buton text) */
--ok-ink: #176b3e;       /* Başarı */
--warn-ink: #7a4d00;     /* Uyarı */
--danger-ink: #9b241c;   /* Hata */
--info-ink: #174f85;     /* Bilgi */
```

---

## 9. Gelecek Sayfalar (Planlanan)

| Sayfa | Route | API | Öncelik |
|-------|-------|-----|---------|
| 2FA Setup | `/2fa.html` | `/api/v1/auth/2fa/setup` | Yüksek |
| 2FA Login | `/2fa-login.html` | `/api/v1/auth/2fa/verify` | Yüksek |
| Password Reset | `/password-reset.html` | `/api/v1/auth/password-reset/*` | Orta |
| Profile | `/profile.html` | `/api/v1/auth/me` | Orta |
| Settings | `/settings.html` | `/api/v1/kvkk/*` | Orta |
| Admin Panel | `/admin.html` | `/api/v1/documents/admin/*` | Yüksek |
| Checkout | `/checkout.html` | `/api/v1/checkout` | Düşük (ödeme atlandı) |
| Review Queue | `/review.html` | `/api/v1/review/*` | Orta |

---

**Doküman Sonu**

---

## EK (2026-12-26): F2 Adım B + F3-C A2/A4/A5 Güncellemesi

### E1. new-inspection.html — Sihirbaz güvenlik komponentleri
| Komponent | ID/Class | API | State | Açıklama |
|-----------|----------|-----|-------|----------|
| Konum kapısı notu | `#locationGateNote` `.gate-ok/.gate-danger/.gate-warn` | `api.geocode` + `navigator.geolocation` + `api.verifyLocation` | ok/danger/warn | Adres→koordinat + GPS + strict kapısı |
| KARAR-5 acil uyarı | `.karar5-alert` | evaluation.decision_code==KARAR-5 | kapatılamaz | Kırmızı, role=alert, enerji kesme |
| K1 eksik kilidi | `.k1-missing` | evaluation.k1_complete==false | — | "GÜVENLİ" üretilmez notu |
| K1 422 doğrulama | fetch 422 | `INVALID_MEASUREMENT` | formda kalır | Geçersiz ölçümde alert + geri dön |

### E2. Navigasyon rotaları (F3-C A2)
| Rota | NavKey | Ekran | Erişim |
|------|--------|-------|--------|
| Auth | `Auth` | `AuthScreen` (login/register/2FA) | MainScreen kısayol "auth" |
| Documents | `Documents` | `DocumentsRoute` | MainScreen kısayol "documents" |
| Main | `Main` | `MainScreen` | varsayılan |

"Hesabı Yükselt" → `ACTION_VIEW` → `https://app.92-6-72-58.sslip.io/pricing.html` (EK-05, uygulama içi ödeme YOK).

### E3. Gerçek API bağlantıları (Adım B)
| Dosya | Metod | Uç |
|-------|-------|-----|
| `js/billing.js` | `initTrialCounter` | `api.me()` |
| `js/auth.js` | `initPasswordReset` | `api.passwordResetRequest` |
| `js/api.js` | `geocode`, `verifyLocation`, `passwordResetRequest/Confirm` | `/geocode/lookup`, `/sessions/{id}/location`, `/auth/password-reset/*` |

### E4. Modüler Android paketleri (F3-C A4)
| Paket | İçerik |
|-------|--------|
| `ui/measurement/` | `MeasurementOptions.kt` (option listeleri + photoTypeLabel) |
| `ui/report/` | `SelectedFindingsCard.kt` |
| `ui/auth/` | `AuthViewModel`, `AuthScreen`, `AuthScreens` |
| `ui/documents/` | `DocumentsViewModel`, `DocumentsRoute`, `DocumentsScreen` |
| `ui/capture/` | `LocationHelper` (API 30+ getCurrentLocation) |
