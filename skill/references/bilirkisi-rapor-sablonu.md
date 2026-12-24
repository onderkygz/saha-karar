# Bilirkişi Seviyesi Teknik Ekspertiz ve Ön Mütalaa Rapor Şablonu (L3, v4.0.1)

Bu şablon; **gizli ayıp tespiti (TBK m. 219-231 / TKHK m. 8-12)**, **delil tespiti başvurusu (HMK m. 400)**, **müteahhit/satıcı noter ihtarı**, **tadilat kabul uyuşmazlığı** veya **satın alma komitesi** için bilirkişi metodolojisiyle (HMK m. 266-287 teknik inceleme disiplini) hazırlanan L3 düzeyindeki kapsamlı rapor formatıdır.

> **Bilirkişilik Sınırı ve Dürüstlük Notu:** Bu formatta üretilen belge, Türkiye elektrik mevzuatına ve standartlarına tam uyumlu bir **Teknik Uzman Görüşü / Bilirkişi Ön Raporu Taslağıdır**. Mahkemede doğrudan resmi bilirkişi raporu veya EMO/TMMOB periyodik kontrol belgesi yerine geçebilmesi için kalibrasyonlu cihazlarla yapılmış saha ölçümleri ve yetkili Elektrik Mühendisi (SMM/EMO) veya mahkemece atanan bilirkişi imzası gereklidir.

---

## Rapor Yapısı (7 Zorunlu Bölüm)

### 1. KÜNYE, GÖREV VE İNCELEME KAPSAMI
* **İncelenen Taşınmaz:** İl/İlçe, Bina Yaşı, Kat/Daire Tipi, Abonelik Türü (Mesken / Şantiye).
* **İnceleme Amacı:** Satın alma öncesi ekspertiz / Tadilat kabulü / Gizli ayıp teknik ön tespiti / Hasar illiyet analizi.
* **İncelenen Kanıtlar ve Kanıt Seviyesi (K1-K4):**
  * **K1 (Ölçüm/Resmi Rapor):** [Varsa cihaz modeli, tarih, ölçüm değerleri]
    * K1 paketi: `Tamam` / `Eksik` — eksik alanlar: [topraklama, Meger, 30 mA RCD açma testi; TN'de Zs; IT'te IMD]
  * **K2 (Görsel):** [Pano, sayaç, buat, banyo, asma tavan fotoğraf/video sayısı]
  * **K3 (İşlevsel/Kullanıcı Gözlemi):** [Yük testi, sigorta atma, karıncalanma bulguları]
  * **K4 (Beyan):** [Satıcı/emlakçı/müteahhit beyanları — kanıt sayılmaz, yalnızca çelişki kontrolü içindir]
* **İnceleme Dışı Kalan / Doğrulanamayan Alanlar:** Sıva altı kapalı hatlar, görülmemiş sayaç/topraklama barası, yapılmamış Meger testi açıkça listelenir.

### 2. DAYANAK MEVZUAT VE TEKNİK STANDARTLAR
* **Elektrik İç Tesisleri Yönetmeliği** (kesit, sorti sınırı, borulama, kolon hattı)
* **Elektrik Tesislerinde Topraklamalar Yönetmeliği** ($R_A \times I_{\Delta n} \le 50\text{V}$ / ıslak mahal $25\text{V}$, TT sistem)
* **TS HD 60364-4-41** (elektrik çarpmasına karşı koruma), **TS HD 60364-6** (doğrulama ve `500V DC` min. `1 MΩ` yalıtım testi), **TS HD 60364-7-701** (banyo/duş Zon 0/1/2 ve eşpotansiyel)
* **TS EN 61008-1 / 61009-1** (`30 mA` / `300 mA` RCD açma süreleri `< 300 ms`, `< 40 ms` ve A Tipi / AC Tipi seçimi)
* **TS HD 308 S2** (iletken renk kodları)

### 3. BULGULAR VE STANDART KARŞILAŞTIRMA MATRİSİ
| # | Kontrol Noktası | Tespit Edilen Durum | Kanıt Seviyesi | Standart / Yönetmelik Eşiği | Uygunluk | Kusur Sınıfı |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | Örnek: Daire 30 mA RCD | Yok / AC Tipi | K2 | Zorunlu, inverter yükte A Tipi (TS EN 61008-1) | Aykırı | Kat B |
| 2 | Örnek: Banyo Prizi | Duş yanına 35 cm (Zon 2) | K2 | Zon 0/1/2 içi 230V priz yasak (TS HD 60364-7-701) | Aykırı | Kat A |

### 4. RİSK PUANLAMASI VE BAĞIMSIZ KARAR HÜKMÜ
* **Hesaplama:** `100 - (Kat A x 35) - (Kat B x 15) - (Kat C x 4)` (Kat A >= 1 ise tavan `45`).
* **Genel Risk Skoru:** `XX / 100`
* **Karar Kodu ve Durum Etiketi:** `KARAR-1..6` (`GÜVENLİ` / `REVİZYON ŞART` / `RİSKLİ - UZAK DURULMALI` / `VERİ YETERSİZ - ASKIDA` / `ACİL MÜDAHALE` / `KAPSAM DIŞI SEVK`).
* **K1 Kanıt Paketi:** `Tamam` / `Eksik` — eksik alanlar listesi temiz vakada `KARAR-4` gerekir; mevcut B bulgusu varsa `KARAR-2` + “K1 eksik” notu.

### 5. İLLİYET BAĞI VE SORUMLULUK AYRIMI (UYUŞMAZLIK / GİZLİ AYIP ANALİZİ)
* **Ayıp Niteliği (Açık Ayıp vs. Gizli Ayıp):**
  * *Açık Ayıp Örnekleri:* Pano kapağı açınca görülen 30 mA RCD eksikliği, etiketleme yokluğu, kapaksız priz.
  * *Gizli Ayıp Örnekleri:* Duvar içi ortak nötr birleştirmesi, priz içi sıfırlama köprüsü, borusuz sıva altı kablolama, CCA sahte kablo, bina temel topraklamasının bağlı olmaması.
* **Teknik Sorumluluk Alanı:** Daire içi bağımsız bölüm tesisatı (malik/satıcı/tadilat yüklenicisi) vs. Bina ana kolon / sayaç panosu / temel topraklaması (müteahhit / apartman yönetimi / ortak yer).

### 6. TEKNİK REHABİLİTASYON KAPSAMI VE İŞ KALEMLERİ
* **Kırım Gerektiren Kalemler (Kat A):** Duvar/şap kırım kapsamı, yeniden borulama, ayrı linye çekimi, topraklama kazığı/barası tesisi.
* **Kırım Gerektirmeyen Kalemler (Kat B/C):** Pano revizyonu (A Tipi 30 mA RCD + B10/B16 şalt), sayaç panosu 300 mA selektif RCD, şafttan 6-10 mm² kolon yenileme, asma tavan buat/Wago toparlama, IP44 priz değişimi.
* **Tahmini Süre ve Bütçe Çerçevesi:** İşçilik + malzeme kalem kırılımı (güncel yerel keşif teyidine tabi olduğu notuyla).

### 7. SONUÇ, KANAAT VE ZORUNLU SON ADIM
* Net 3 maddelik bilirkişi kanaati.
* Karar/imza/dava öncesi yaptırılması zorunlu tek en kritik doğrulama testi.
* İhtiyaç halinde ardıl uzman devri (`tuketici-uyusmazlik-ve-itiraz-uzmani` / `uyap-udf-converter` / `executive-document-engine`).
