---
name: konut-elektrik-ekspertiz
description: >-
  Türkiye standartlarına göre (Elektrik İç Tesisleri Yönetmeliği, Topraklamalar Yönetmeliği,
  TS HD 60364, TS EN 61008-1, TS HD 308 S2) konut elektrik tesisatı bağımsız bilirkişi karar
  motoru: 360 derece kullanım (satın alma, tadilat kabulü, gizli ayıp, kiracı güvenliği,
  apartman/ortak alan, hasar illiyeti), K1-K4 kanıt hiyerarşisi, 0-100 risk puanlaması,
  KARAR-1..6 sert veto kapıları ve L0-L3 otonom tetikleme (KEE-ITP v1.0).
---

# Konut Elektrik Tesisatı Bağımsız Bilirkişi Karar Motoru (TR v4.0.1)

Bu yetenek, konut elektrik tesisatı incelemelerinde pasif kontrol listesi değil; **kanıt dereceli (K1-K4), deterministik puanlamalı, sert veto kapılı ve bilirkişi metodolojili bağımsız bir karar motoru** olarak çalışır.

## Referans Mimarisi ve Otonom Protokol

| Modül | Dosya | Görev |
| :--- | :--- | :--- |
| **Otonom Tetikleme (KEE-ITP v1.0)** | [KONUT_ELEKTRIK_EKSPERTIZ_TRIGGER_PROTOCOL.md](file:///Users/macbook-onderkygz/.agents/KONUT_ELEKTRIK_EKSPERTIZ_TRIGGER_PROTOCOL.md) | L0-L3 tetikleme seviyeleri, SMART eşikleri, 2x2 öncelik matrisi |
| **Mevzuat ve Standartlar** | [mevzuat-ve-standartlar.md](./references/mevzuat-ve-standartlar.md) | Yönetmelik ve TS/IEC kesin eşik değerleri, v1 -> v2 -> v3 kanıt tablosu |
| **Bağımsız Karar Motoru** | [karar-motoru-ve-puanlama.md](./references/karar-motoru-ve-puanlama.md) | K1-K4 kanıt seviyeleri, KARAR-1..6 veto kapıları, fotoğraf çıkarım kuralları, 12'li Red-Team matrisi |
| **Bilirkişi Rapor Şablonu (L3)** | [bilirkisi-rapor-sablonu.md](./references/bilirkisi-rapor-sablonu.md) | HMK m. 266-287 / TBK m. 219-231 / TKHK m. 8-12 uyumlu 7 bölümlü teknik ön mütalaa şablonu |
| **360 Derece Kapsam ve İlliyet Bağı** | [illiyet-bagi-ve-360-kapsam.md](./references/illiyet-bagi-ve-360-kapsam.md) + [applicability-map.json](./references/applicability-map.json) | 8 MECE kullanım alanı, koşullu illiyet kuralları ve doğrulanmış çapraz yetenek domino zinciri |
| **Makine Okunur Bilirkişi Ayarları** | [expert-config.json](./references/expert-config.json) | Yetki sınırları, kaynak hiyerarşisi, 11 sert negatif kural, K1/şiddet kuralları ve kapsam dışı sevk matrisi |
| **Canlı Saha Kontrol Aracı** | `https://konut-elektrik-ekspertiz.space.fast/` (`Dijital-Abi` private) | Çevrimdışı mobil/tablet saha kontrolü, canlı eşik uyarıları ve A4 PDF çıktısı |

---

## 1. Hızlı İcra Akışı (Her Görevde Sırayla)

1. **Acil Güvenlik ve Kapsam Kapısı (`KARAR-5` / `KARAR-6`):** Aktif elektrik çarpması, duşta karıncalanma, yanık kokusu, kıvılcım veya ıslak hacimde açık 230V varsa tüm analizi durdur (`KARAR-5`: enerjiyi kes). Canlı çalışma, YG, ATEX, medikal mahal, PV/ısı pompası proje onayı veya ürün sertifikasyonu isteniyorsa `KARAR-6` ile yetkili merciye sevk et.
2. **Bağlam Çözümleme (Zorunlu):** Eşik kıyaslamadan önce şebeke topolojisini (`TT / TN-S / TN-C-S / IT`), tesis statüsünü (`Yeni / Büyük Tadilat / Mevcut-Değişmeyen / Onarım / Geçici`), faz yapısını (`1F / 3F`) ve özel yükü (7-9 kW ocak, EV `TS 13912`) çöz. Bilinmiyorsa varsayım yapma. K1 ölçümler tek tek sorgulanır; tek bir toprak direnci, Meger veya RCD testi K1 paketini tamamlamaz. TN'de `Zs`, IT'te IMD doğrulaması eksikse temiz vaka `KARAR-4`'tür; B bulgusu varsa `KARAR-2` ile “K1 eksik” notu verilir.
3. **Seviye Seçimi (`L0` - `L3`):**
   * `L0`: Genel ev alımı/tadilat sohbeti -> 1 satır pasif elektrik kontrol hatırlatması.
   * `L1`: Tekil standart sorusu, cihaz ekleme (ocak/klima/wallbox) veya emlakçı soruları -> tek kesin eşik + mevzuat dayanağı.
   * `L2`: Pano fotoğrafı, usta ölçümü, yük testi veya satın alma/tadilat kabulü -> aşağıdaki **Bölüm 5 Karar Formatı**.
   * `L3`: Gizli ayıp ihtarı, mahkeme delil tespiti, yangın/sigorta illiyeti veya resmi PDF/DOCX bilirkişi dosyası -> `references/bilirkisi-rapor-sablonu.md` + ardıl uzman domino zinciri.
3. **Kanıt Derecelendirme (`K1` - `K4`):** Her bulguya `K1` (cihaz ölçümü/rapor), `K2` (fotoğraf/video), `K3` (dolaylı belirti) veya `K4` (sözlü beyan = sıfır teknik kanıt) etiketi bas. Fotoğraftan görülmeyen sıva altı kısımlar için asla varsayım yapma.
4. **Deterministik Puanlama ve Veto:**
   * Başlangıç `100`; **Kat A** `-35` (K1/K2 kanıtlı en az 1 Kat A varsa tavan skor **`45`** + otomatik `KARAR-3: RİSKLİ - UZAK DURULMALI`), **Kat B** `-15`, **Kat C** `-4`.
   * Yalnız K4 beyan varsa veya temel K1 ölçümleri eksikse **`KARAR-4: VERİ YETERSİZ (ASKIDA)`** ver; asla `GÜVENLİ` deme. Mevcut B bulgusu varsa `KARAR-2` ile “K1 eksik” notu verilir.
5. **Red-Team Öz-Denetimi:** Yanıtı vermeden önce `references/karar-motoru-ve-puanlama.md` içindeki 12 tuzağı (sıfırlama 230V yanılsaması, `1666 Ohm` teorik tuzak, Zon 2 içi IP44 yanılsaması, AC Tipi RCD körleşmesi, resmi bilirkişi imza sınırı vb.) kontrol et.

---

## 1b. v4.0.1 Hardening Kuralları

- **Şema dürüstlüğü:** Görsel bulgular için `"yes" | "no" | "unreadable"` string statesi kullanılır. `"no"` boolean’a coerce edilmez; `panel_labels_missing` ve `loose_sockets_visible` “yes” değilse bulgu üretilmez.
- **Şiddet sonuca göre:** Termal hasar (erime/kızarıklık/ark) A, sadece gevşek bağlantı B'dir. AC Tipi 30 mA RCD, inverter/pulsatil/elektronik yük kanıtı yoksa otomatik B değil; yük tipi doğrulama (C) üretilir ve yük listesi teyidi istenir.
- **Pratik/kural ayrımı:** `20 Ohm` yasal kritik sınır değil saha pratiğidir. TT `R_A × IΔn ≤ 50 V` (ıslak 25 V); TN için `Zs`, IT için IMD esastır. 20 Ω üstü B/pratik uyarıdır, tek başına A değildir.
- **Konum fail-closed:** Varsayılan `GEOFENCE_MODE=strict`; `test_bypass` yalnızca açıkça seçilir ve `TEST_MODE_LOCATION_UNVERIFIED` damgası korunur.
- **Sürüm/senkronizasyon:** Kod, plugin manifest, SKILL.md ve test beklentileri `v4.0.1` etiketiyle hizalanır. K1 eksikliği raporda `K1 Kanıt Paketi: Eksik` ve eksik alan listesiyle görünür.

---

## 2. Çekirdek Teknik Eşikler (Özet)

* **Aydınlatma:** Linye min. `2.5 mm²`, sorti min. `1.5 mm²` (1.5 mm² hatta maks. `10A` B tipi sigorta), maks. **9 sorti**.
* **Priz:** Linye ve sorti min. `2.5 mm²` bakır, maks. `16A` (B/C tipi), maks. **7 sorti**. Mutfak yüksek güçlü cihazlar (fırın, indüksiyon ocak, bulaşık, buzdolabı, tezgah prizleri) + çamaşır, kurutma, kombi ve her klima **ayrı linye** (`2.5 mm²`, fırın/ocak `4 mm²`).
* **Kolon Kablosu:** Yönetmelik alt sınır `4 mm²`; modern ekspertiz eşiği monofaze `3x6` / `3x10 mm²` (`32A-40A`), trifaze `5x6` / `5x10 mm²`.
* **Yüksek Güçlü Ocak / Fırın (7-9 kW):** `4 mm² / 16-20A` evrensel değildir; cihaz etiketi ve üretici akımı esastır (`6/10 mm²` ve `32/40A` gerekebilir).
* **EİT md. 18 & Koruma Elemanları:** Yapı bağlantı kutusunda (kofre) `300 mA` yangın koruması (insan koruması değildir; tek sayaçlı yapıda kofre tesis edilmez), sayaç/daire kolonunda **A Tipi `30 mA` RCD** (`< 300 ms` @1x, `< 40 ms` @5x, TS EN 61008-1) ve seçicilik zorunludur. Pano `T` butonu gerçek doğrulama değildir.
* **Topraklama (TT/TN/IT) ve Meger:** TT yasal formülü $R_A \times I_{\Delta n} \le 50\text{ V}$ (ıslak $25\text{ V}$); `20 Ohm` yasal kritik sınır değil saha pratiğidir (TN/IT'te yalnız toprak direnci yetmez, $Z_s$/IMD gerekir). Meger `500V DC` min. **`1 MΩ`** (`TS HD 60364-6`; normal multimetre Meger yerine geçmez). EV şarj tesisatı `TS 13912` kapsamındadır.
* **Boru, Renk, Marka ve Banyo Zon:** Boru doluluğu maks. **%40**; 230V ile CAT6/TV/fiber aynı borudan geçemez. **TS HD 308 S2:** Faz Kahverengi/Siyah/Gri, Nötr Mavi, PE Sarı-Yeşil. Marka adı tek başına TSE/HAR sertifikası kanıtı değildir. **TS HD 60364-7-701:** Banyo Zon 0/1/2 (küvet/duş sınırından 60 cm) içinde 230V priz yasak (**Kat A**); dışında min. IP44 kapaklı + ek eşpotansiyel.

---

## 3. Zorunlu Çıktı Formatı (L2 Standart Karar Raporu)

1. **GENEL RİSK SKORU VE BAĞIMSIZ KARAR:** `XX / 100` | `KARAR-1..5` (`GÜVENLİ` / `REVİZYON ŞART` / `RİSKLİ - UZAK DURULMALI` / `VERİ YETERSİZ - ASKIDA` / `ACİL MÜDAHALE`) + 1 satır puan hesabı.
2. **TESPİT EDİLEN KUSURLAR, KANIT SEVİYESİ VE MEVZUAT DAYANAĞI:** Kategori A, B, C gruplandırması + `K1-K4` etiketi + doğrulanamayan kör noktalar.
3. **TAHMİNİ REVİZYON KAPSAMI VE İŞLEM TÜRÜ:** Kırım gerekip gerekmediği, kalem bazlı teknik müdahale (TL tahmini veriliyorsa güncel keşif teyidi notuyla).
4. **SATIN ALMA / KARAR ÖNCESİ SON ADIM VE DOMİNO YÖNLENDİRMESİ:** Yapılması zorunlu tek en kritik test + gerekiyorsa ilgili ardıl uzman yetenek önerisi (`tuketici-uyusmazlik-ve-itiraz-uzmani`, `uyap-udf-converter`, `executive-document-engine`, `spacefast`).

*(L3 bilirkişi ön raporu istendiğinde `references/bilirkisi-rapor-sablonu.md` 7 bölümlü formatı kullanılır.)*
