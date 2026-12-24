# Elektrik Ekspertiz AI Projesi: Teknik Mimari ve Geliştirme Safhaları Dokümanı (v4.0)

**Tarih:** 22 Aralık 2026  
**Proje Kapsamı:** Türkiye ve dünya standartlarına göre **Ev (Konut), Ticari İş Yeri ve Endüstriyel** elektrik tesisatları için konum kilitli (Geofence Gate), görsel tarama (Vision) destekli, araç-güdümlü dinamik talimatlı ve deterministik bilirkişi karar motoru.  
**Canlı Saha Uygulaması (Spacefast Private):** `https://konut-elektrik-ekspertiz.space.fast/` (`Dijital-Abi` takımı, `spc_9dfd56d623e34fe5ab1177dac2dfdc8c`)  
**Marka Kimliği:** Ana Vurgu & Arka Plan `#DDFE52` (`rgb(221, 254, 82)`), Gövde & Kontrast `#161D21` (`rgb(22, 29, 33)`), Özel Pergel-Gönye-Göz-Yıldırım Vektör Logo.

---

## 1. Proje Klasör Yapısı ve Bileşen Envanteri

Bu klasör projenin **tam, taşınabilir ve bağımsız çalışan** kopyasıdır (aktif Antigravity plugin ve skill kurulumları bozulmadan korunmuştur):

```text
Desktop/Elektrik-Ekspertiz-AI-Projesi/
├── PROJE_TEKNIK_DOKUMANI_VE_GELISTIRME_SAFHALARI.md   # Bu ana teknik doküman
├── marka-ve-logo/
│   ├── logo.svg                                       # Sonsuz çözünürlüklü vektör logo (#DDFE52 / #161D21)
│   └── logo_512x512.png                               # 512x512 yüksek çözünürlüklü PNG logo
├── plugin/                                            # Bağımsız AI Plugin + Sıfır Bağımlılıklı MCP Sunucusu (v4.0)
│   ├── plugin.json                                    # Antigravity plugin manifesti (v4.0.0)
│   ├── mcp_config.json                                # MCP sunucu ayarı (GEOFENCE_MODE: test_bypass / strict)
│   ├── README.md                                      # Kurulum ve kullanım özeti
│   ├── assets/logo.svg                                # Plugin ikonu
│   ├── rules/AGENTS.md                                # Zorunlu güvenlik, K1-K4 kanıt ve yetki sınırı kuralları
│   ├── skills/elektrik-ekspertiz-vision-plugin/       # 5+1 araçlı MCP görsel akış yeteneği
│   └── server/
│       ├── server.py                                  # JSON-RPC 2.0 stdio MCP sunucusu (6 araç, yalnız Python stdlib)
│       ├── cli.py                                     # MCP istemcisi olmadan terminalden bağımsız çalışma aracı
│       ├── geofence.py                                # Haversine mesafe + 30 dk HMAC-SHA256 check-in bileti
│       ├── directive_builder.py                       # Araç-güdümlü dinamik görsel inceleme talimatı üreticisi
│       ├── standards_db.json                          # 360° Ev / Ticari / Endüstriyel TR ve Dünya standart veritabanı
│       ├── vision_schema.py                           # Yapılandırılmış K2 görsel şema doğrulama + SHA-256 + kör noktalar
│       ├── decision_engine.py                         # Deterministik 0-100 puanlama, 7 negatif kural, KARAR-1..6
│       ├── report_builder.py                          # L2 hızlı karar özeti ve L3 7 bölümlü Bilirkişi Ön Raporu
│       └── tests/test_engine.py                       # 11 maddelik birim, Geofence, Red-Team ve MCP JSON-RPC testi
├── skill/                                             # Kalıcı Antigravity Bilgi ve Bilirkişi Yeteneği (v3.1)
│   ├── SKILL.md                                       # Ana bilirkişi karar motoru yönergesi
│   └── references/
│       ├── mevzuat-ve-standartlar.md                  # Doğrulanmış TR yönetmelik ve TS/IEC eşikleri
│       ├── karar-motoru-ve-puanlama.md                # K1-K4 kanıt hiyerarşisi, KARAR-1..6, 12'li Red-Team matrisi
│       ├── bilirkisi-rapor-sablonu.md                 # HMK m. 266-287 / TBK / TKHK uyumlu 7 bölümlü rapor şablonu
│       ├── illiyet-bagi-ve-360-kapsam.md              # 8 MECE kullanım alanı ve doğrulanmış çapraz yetenek ağı
│       ├── expert-config.json                         # Makine okunur bilirkişi ayarları ve sevk matrisi
│       └── applicability-map.json                     # Makine okunur uygulama haritası ve koşullu illiyet kuralları
├── protokol/
│   └── KONUT_ELEKTRIK_EKSPERTIZ_TRIGGER_PROTOCOL.md   # KEE-ITP v1.0 otonom L0-L3 tetikleme ve SMART protokolü
└── web-saha-uygulamasi/                               # Spacefast Canlı Saha Uygulaması (TR v3.2)
    ├── saha-ekspertiz-kontrol-listesi.html            # Çevrimdışı HTML, Geofence Check-In, SHA-256, A4 PDF, Plugin JSON
    ├── logo.svg                                       # Uygulama logosu ve favicon
    └── .spacefast/space.json                          # Spacefast Space bağlantı ve sürüm kaydı
```

---

## 2. Sistem Mimarisi: Araç-Güdümlü İki Katmanlı Çalışma Prensibi

Sistem, yapay zekanın görsel anlama yeteneğini (Göz) Python tabanlı deterministik bir kural ve kilit motorundan (Hakem) kesin olarak ayırır:

```mermaid
flowchart LR
    U["1. Saha Fotoğrafı + Adres / GPS"] --> G["2. Konum Kilidi (geofence.py)<br>strict: 100m Haversine + 30dk HMAC Bilet<br>test_bypass: TEST_MODE Damgası"]
    G -- "Geçti" --> D["3. Dinamik Talimat (directive_builder.py)<br>Tesis Sınıfı (Konut/Ticari/Endüstriyel)<br>+ Fotoğraf Türüne Özel Sıfır Gürültülü Şablon"]
    D --> AI["4. Görsel AI Model (Göz)<br>Fotoğrafa bakar, yalnız görülen<br>K2 alanlarını doldurur (gerisi unreadable)"]
    AI --> E["5. Karar Motoru (decision_engine.py)<br>SHA-256 + 7 Negatif Kural + 0-100 Skor<br>KARAR-1..6 + Zorunlu K1 Kör Noktalar"]
    E --> R["6. Çıktı (report_builder.py)<br>L2 Özet veya L3 7 Bölümlü Bilirkişi Ön Raporu"]
```

### Çekirdek 6 MCP Aracı (`plugin/server/server.py`)
1. **`start_inspection_session`**: Adres, `facility_class` (`konut | ticari | endustriyel`), şebeke topolojisi (`TT | TN-S | TN-C-S | IT`), tesis statüsü (`yeni_tesis | buyuk_tadilat | mevcut_degismeyen | onarim | gecici_santiye`) ve faz (`1F_230V | 3F_400V`) ile oturum açar.
2. **`verify_location_gate`**: Adres koordinatı ile cihaz GPS'ini Haversine ile kıyaslar (varsayılan `100 m`). `strict` modda mesafe aşılırsa `LOCATION_MISMATCH` ile görsel taramayı kilitler; geçerse bodrum/kat holü çekimleri için **30 dakikalık imzalı HMAC-SHA256 bilet** üretir.
3. **`get_vision_scan_contract`**: Konum biletini doğrular ve `facility_class` + `photo_type` (`pano`, `priz`, `sayac_kofre`, `banyo_islak_hacim`, `asma_tavan_buat`, `endustriyel_pano_kompanzasyon`) kombinasyonuna göre AI modele eksiksiz görsel tarama talimatı ve JSON şablonu verir.
4. **`submit_visual_and_measurement_evidence`**: Fotoğrafın gerçek `SHA-256` özetini hesaplar, `K2` görsel JSON'unu şemaya göre doğrular ve varsa `K1` cihaz ölçümlerini (Ohm, $Z_s$, Meger MΩ, RCD test sonucu) kaydeder.
5. **`evaluate_and_generate_report`**: Deterministik karar motorunu çalıştırıp `0-100` skor, `KARAR-1..6` ve L2/L3 Markdown raporunu üretir.
6. **`get_standards_reference`**: `standards_db.json` içindeki tüm TR ve dünya pano, priz, renk kodu ve kesit-sigorta tablolarını döndürür.

---

## 3. Geliştirme Safhaları (Faz 0'dan Faz 5'e Tam Yol Haritası)

| Safha | Durum | Gerçekleştirilen Teknik İşler ve Doğrulama Kanıtları |
| :--- | :--- | :--- |
| **Faz 0: Mevzuat Doğrulama & Bilgi Çekirdeği** | **Tamamlandı** | İlk bilgi tabanı canlı resmî kaynaklarla doğrulandı: **Elektrik İç Tesisleri Yönetmeliği (md. 18 kofre/300 mA/30 mA/tek sayaç istisnası)**, **Topraklamalar Yönetmeliği** ($R_A \times I_{\Delta n} \le 50\text{V}$, ıslak mahal $25\text{V}$), **TS HD 60364-4-41 / 6 / 7-701** (Banyo Zon 0/1/2 60 cm yasağı, 500V DC `>= 1 MΩ`), **TS EN 61008-1** (A Tipi vs AC Tipi RCD, `<300ms / <40ms`), **TS HD 308 S2** renk kodları. **Kritik düzeltme:** `TS 13912` standardının genel konut periyodik kontrolü değil, **EV Şarj İstasyonu (Wallbox)** standardı olduğu doğrulandı ve ayrıştırıldı. |
| **Faz 1: Kalıcı Bilirkişi Yeteneği (v3.1) & İlliyet Ağı** | **Tamamlandı** | `konut-elektrik-ekspertiz` kalıcı yeteneği, `KEE-ITP v1.0` otonom L0-L3 protokolü, 8 MECE kullanım alanı, yerel ekosistem illiyet bağı domino zinciri (OCR -> Ekspertiz -> Tüketici/UYAP/PDF/Spacefast), `K1-K4` kanıt hiyerarşisi, 7 negatif kural, 12'li Red-Team matrisi ve `expert-config.json` / `applicability-map.json` oluşturuldu. |
| **Faz 2: Marka Kimliği & Spacefast Saha Uygulaması (TR v3.2)** | **Tamamlandı** | Pergel-Gönye-Göz-Yıldırım vektör logosu (`#DDFE52` + `#161D21`) tasarlanıp görsel denetimle onaylandı. Çevrimdışı çalışan, canlı eşik uyarılı, GPS Geofence Check-In'li, tarayıcı içi **SHA-256** fotoğraf hash hesaplayıcılı, WhatsApp 5 soru kopyalamalı, A4 PDF yazdırılabilir ve **"Plugin JSON Kopyala"** destekli web uygulaması `Dijital-Abi` altında gizli (`private`) olarak `https://konut-elektrik-ekspertiz.space.fast/` adresinde yayınlandı ve canlı ekran görüntüsüyle doğrulandı. |
| **Faz 3: Bağımsız AI Plugin & 360° v4.0 Mimarisi** | **Tamamlandı** | Sıfır harici bağımlılıklı (Python 3 stdlib) JSON-RPC 2.0 stdio MCP sunucusu + bağımsız `cli.py` kuruldu. Kapsam **Ev (Konut) + Ticari İş Yeri (BYKHY, İş Ekipmanları, SPD) + Endüstriyel (TS EN 61439, TS EN 60204-1, IEC 60309 CEE, Kompanzasyon, LOTO)** olarak 360 dereceye çıkarıldı ve araç-güdümlü dinamik talimat üreticisi (`directive_builder.py`) eklendi. |
| **Faz 4: Gerçek Saha Fotoğraflarıyla Canlı Stres Testi** | **Tamamlandı** | 2 açık lisanslı pano + `Downloads/TEST-ALANI` klasöründeki **9 gerçek pano/priz/şema görseli** canlı testten geçirildi. İlk testte yakalanan `has_k1=False` + `Kat B=1` karar kapısı hatası düzeltildi; priz/pano için 9 yeni gerçek saha kusur dedektörü eklendi. Sonuç: **11/11 otomatik birim/Red-Team/MCP testi yeşil (`0.029s`)**. |
| **Faz 5: Üretim Geçişi & Tam Otonom Mobil Uygulama** | **Planlı (Sonraki Adım)** | (1) `mcp_config.json` içinde `GEOFENCE_MODE="strict"` aktivasyonu, (2) Adres -> Koordinat otomatik çözümleme (OSM/Google Maps/UAVT), (3) Spacefast panelinin **SpacePress + Gemini Vision API** ile doğrudan tarayıcı içinden fotoğraf tarayan tam entegre web/mobil uygulamaya dönüştürülmesi, (4) EMO/SMM yetkili mühendis saha ölçüm kaydı ve e-imza/karekod doğrulama akışı. |

---

## 4. Kurulum, Çalıştırma ve Test Komutları

### Otomatik Test Paketi (11/11 Birim + Geofence + Red-Team + MCP JSON-RPC)
```bash
python3 ~/Desktop/Elektrik-Ekspertiz-AI-Projesi/plugin/server/tests/test_engine.py
```

### Bağımsız CLI Çalıştırma (MCP İstemcisi Olmadan)
```bash
# Test modu (konum esnek, TEST_MODE_LOCATION_UNVERIFIED damgalı)
python3 ~/Desktop/Elektrik-Ekspertiz-AI-Projesi/plugin/server/cli.py --input vaka.json --level L2 --mode test_bypass

# Üretim modu (100m konum eşleşmesi zorunlu, eşleşmezse LOCATION_MISMATCH)
python3 ~/Desktop/Elektrik-Ekspertiz-AI-Projesi/plugin/server/cli.py --input vaka.json --level L3 --mode strict
```

### Üretimde Konum Kilidini Açma
`plugin/mcp_config.json` (ve aktif kurulum `~/.gemini/config/plugins/elektrik-ekspertiz-plugin/mcp_config.json`) içindeki `"GEOFENCE_MODE"` değerini `"test_bypass"` yerine `"strict"` yapın.

---

> **Yetki Sınırı Kaydı:** Bu sistemin ürettiği tüm çıktılar Türkiye ve uluslararası elektrik standartlarına göre hazırlanmış **belgesel/teknik uzman görüşüdür**; resmi mahkeme bilirkişi raporu, uygunluk sertifikası, tasarım onayı, hukuki/sigorta görüşü veya canlı çalışma yetkisi yerine geçmez.
