# Saha Karar: Darboğaz Çözümü ve NVIDIA 3 Hamle Aksiyon Mimarisi Planı

**Sonuç (BLUF):** Bu plan, Saha Karar'da kanıtlanan **5 mevcut darboğazı** ve en yüksek getirili **3 NVIDIA hamlesini** (1. Pano Mikro-Etiket OCR & L4 Pilotu, 2. Altın Test Seti & HITL Data Flywheel, 3. Mod B Çıktı Guardrail & TS HD 60364 Mevzuat Bağlayıcısı) tek bir deterministik aksiyon mimarisinde birleştirir. İlk 2 faz (Faz 0 ve Faz 1) **`0 USD`** maliyetle yerel ve Oracle Always Free üzerinde tamamlanır; bulut GPU harcaması yalnız Faz 1 baz raporu kanıtlandıktan sonra **`5 USD` tavanlı** tek seferlik `L4` pilotuyla (Aç -> İşle -> İndir -> Kapat) devreye alınır.

**Tarih:** 31.12.2026
**Versiyon:** 1.0
**Kapsam Dışı:** Bu turda uygulama kodu, canlı sunucu veya Brev kaynağı değiştirilmez (`0 USD` harcama). `web/index.html` ve `engine/decision_engine.py` karar kuralları dokunulmaz kalır.
**İlgili Kaynaklar:** `backend/nvidia_vision.py`, `backend/geocoding/router.py`, `engine/standards_db.json`, `engine/decision_engine.py`, `DURUM.md`, `STOK GORSEL/` (yerel 5.8 MB - 12.6 MB gerçek pano görselleri).

---

## 1. Hedef Aksiyon Mimarisi (Uçtan Uca Boru Hattı)

```mermaid
flowchart TD
    IN["Pano Fotoğrafı (10 MB maks.)"] --> PRE["Görsel Ön-İşleme (Pillow Ölçekleme + Şerit/Tile Kırpma, <= 160 KB OCR Kopyası)"]
    PRE --> OCR["Kanal A: Mikro-Etiket OCR (Faz 2 Pilot: NGC nemoretriever-ocr / nemotron-parse)"]
    PRE --> VLM["Kanal B: VLM K2 JSON Çıkarımı (Nemotron 3.5 Super -> Nano 30B -> Gemini Flash)"]
    OCR --> MERGE["Yapısal K2 JSON Birleştirme (OCR yalnız yardımcı ipucu)"]
    VLM --> MERGE
    MERGE --> HITL["HITL İnsan Kapısı (Onayla / Düzelt / Reddet + audit_log eski -> yeni iz)"]
    HITL --> REF["Deterministik Hakem (engine/decision_engine.py v3.2 - Dokunulmaz)"]
    REF --> NARR["Mod B Rol Anlatımı (Alıcı / Eksper / Emlakçı)"]
    NARR --> GUARD["Deterministik Çıkış Guardrail Rayı (output_guard.py + standards_db.json)"]
    GUARD -- "İhlal Yok" --> OUT["Güvenli Rapor / PDF / QR"]
    GUARD -- "İhlal Yakalandı" --> FALLBACK["Deterministik Ham Rapor Fallback + audit_log Uyarısı"]
    FALLBACK --> OUT

    HITL -. "audit_log hitl_duzelt İhracı (PII Maskeli)" .-> EVAL["Çevrimdışı eval/ Altın Test Seti (baseline_v1.json)"]
    EVAL -. ">= 200 Onaylı Kayıt" .-> LORA["Faz 3: Brev GPU Tek Seferlik LoRA / Flywheel (Kat A Recall = %100 Kapısı)"]
    LORA -. "Kapı Geçerse" .-> VLM
```

---

## 2. 5 Darboğaz x 3 Hamle MECE Kök Neden ve Çözüm Matrisi

| # | Darboğaz / Hamle | Kanıt Katmanı ve Somut Tespit | Aksiyon Çözümü | Beklenen Kazanç |
| :- | :--- | :--- | :--- | :--- |
| 1 | **Darboğaz 1 + Hamle 1:** OCR kapalı ve `175 KB` sınırı | `yerel kod kanıtı`: `backend/nvidia_vision.py` satır 66-71 (`NVIDIA_OCR_ENABLED=false`, `len(b64_part) >= 175_000` atlama). `STOK GORSEL/` içindeki gerçek pano fotoğrafları `3.4 MB - 12.6 MB` (`1.jpg` 9.3 MB, `2.jpg` 12.7 MB, `electrical-panel-with-fuses-contactors-closeup.jpg` 5.9 MB) olduğu için OCR %100 atlanıyor. | Pillow ile OCR'a özel `<= 160 KB` (`quality=90`) ölçeklenmiş tam + şerit/tile kırpılmış kopya üret. Faz 2'de `g2-standard-4:nvidia-l4:1` (`$0.85/hr`, `S`) üzerinde 2-3 saatlik NGC OCR / `nemotron-parse` pilotu koş. | `B16`, `C25`, `30mA`, `Tip A/AC`, `6kA` mikro-etiketlerinde ölçülebilir okuma artışı (`hedef: >= %15 puan` veya `unreadable >= %20 düşüş`). |
| 2 | **Darboğaz 2 + Hamle 2:** K2 doğruluk ölçümü yok + HITL Flywheel | `yerel kod kanıtı`: 3 model fallback zinciri var ama sabit Türk pano test setinde F1, JSON geçerlilik veya `unreadable` oranı ölçülmüyor; `audit_log` HITL düzeltmeleri eğitime akmıyor. | `STOK GORSEL/` içindeki ~12-15 pano görseliyle `eval/golden_panels/` altın test seti, `eval/run_k2_eval.py` kıyaslama betiği ve `eval/export_hitl_dataset.py` (PII maskeli JSONL ihracı) kur. `>= 200` onaylı kayıtta Brev GPU (`A6000` `$0.68/hr` veya `L40S` `$1.74/hr`) LoRA eğit. | Model ve prompt değişikliklerinin kör değil metrikle yönetilmesi; uzun vadede dış API bağımlılığında ve `unreadable` oranında düşüş (`teorik tahmin`). |
| 3 | **Darboğaz 3 + Hamle 3:** Mod B çıktı güvenliği yalnız prompt + mevzuat | `yerel kod kanıtı`: `narrate_report_with_ai` (satır 330-412) yetki sınırı ve K1 kilidini yalnız prompt metniyle istiyor. `engine/standards_db.json` 111 satırlık (8 KB) hazır yapısal mevzuat çekirdeği barındırıyor. | `backend/security/output_guard.py` deterministik çıkış rayı ekle (karar kodu / skor değişimi, K1 eksikliğinde "güvenli/uygun" ifadesi, "resmi bilirkişi sertifikası" vaadi ve zorunlu yetki sınırı kontrolü). İleride 500+ sayfalık PDF mevzuat arşivi eklenirse Katman 3 `NeMo Retriever` + `PGVector`. | `%100` deterministik yetki sınırı ve K1 kilidi koruması (`0 USD` ek maliyet, ~1 ms gecikme, `teorik tahmin`). |
| 4 | **Darboğaz 4:** Dış API `95s` timeout, Nominatim `403` ve UI cilası | `yerel kod kanıtı` + canlı E2E: `backend/geocoding/router.py` satır 14 `saha-karar@example.com` nedeniyle Nominatim `403` / `502` döndü. `nvidia_vision.py` tek çağrıda `95s` timeout kullanıyor. `dashboard.html` `"Çıkış"` kontrastı düşük; `new-inspection.html` üst boşluk dar. | `GEOCODING_USER_AGENT` env değişkeni + ikincil fallback ekle. VLM zincirinde kademeli timeout (primary `45s` -> fallback `30s` -> gemini `20s`, toplam `<= 95s`). `web/styles.css` kontrast ve `padding-top` cilasını uygula. | Canlı E2E 4b adımında `502` kalkar; kullanıcı maksimum bekleme ve fallback süresi öngörülebilir olur. |
| 5 | **Darboğaz 5:** Yerel MacBook M4 16 GB paralel yük tavanı | `yerel kod kanıtı` + `teorik tahmin`: `Apple M4`, `16 GB RAM`, CUDA yok. Normal `pytest` (`1.4s`), `engine` (`0.05s`) ve `node --check` hızlı; yalnız eşzamanlı Gradle + Emulator + Docker + Playwright bellek baskısı yaratır. | Günlük geliştirme/test yerelde + GitHub Actions CI (`0 USD`). Yalnız ağır toplu PDF/Docker/yük testi gerektiğinde geçici durdurulabilir Brev CPU (`n2d-standard-4` `$0.13/hr` veya `n2d-highmem-8` `$0.36/hr`). | Yerelde swap/donma olmadan `0 USD` taban maliyetin korunması. |

---

## 3. 4 Fazlı Deterministik Eylem Planı ve SMART Kabul Eşikleri

### Faz 0: Acil Canlı Sağlık ve Temel Hijyen (`0 USD`, ~2-3 saat)

| İş | Hedef Dosya | Değişiklik Özeti |
| :--- | :--- | :--- |
| 0.1 Geocoding düzeltme | `backend/geocoding/router.py` | `USER_AGENT` env tabanlı (`GEOCODING_USER_AGENT`) yapılır; Nominatim `403/5xx` durumunda `countrycodes=tr` korumalı ikincil fallback (Photon/OpenStreetMap) veya net hata kodu döner. |
| 0.2 Kademeli Vision timeout + OCR ön-ölçekleyici | `backend/nvidia_vision.py` | Primary `45s`, fallback `30s`, Gemini `20s` kademeli timeout; Pillow ile `<= 160 KB` OCR kopyası üreten yardımcı fonksiyon (varsayılan `NVIDIA_OCR_ENABLED=false`, yalnız test/pilotla açılır). |
| 0.3 Küçük Web UI cilası | `web/styles.css` | `dashboard.html` `"Çıkış"` buton metin kontrastını WCAG AA seviyesine çıkar; `new-inspection.html` wizard üst `padding-top` boşluğunu artır (`web/index.html` dokunulmaz). |

- **SMART Kabul Eşiği (Kapı 0):**
  - Canlı `GET /api/v1/geocode/lookup?address=Kadikoy,Istanbul` `HTTP 200` ve geçerli TR koordinatı döner.
  - Backend ve engine `pytest` %100 yeşil, CI `4/4` yeşil.
  - Canlı E2E Adım 4b artık `502` değil gerçek koordinat eşleşmesi / `LOCATION_MISMATCH` döndürür.

### Faz 1: Sıfır Maliyetli AI Kalite ve Güvenlik Katmanı (`0 USD`, ~1 gün)

| İş | Hedef Dosya | Değişiklik Özeti |
| :--- | :--- | :--- |
| 1.1 Mod B deterministik guardrail | `backend/security/output_guard.py`, `backend/test_output_guard.py`, `backend/app.py` | `narrate_report_with_ai` çıktısını şu 5 kurala göre doğrular: (a) karar kodu değişmedi, (b) skor değişmedi, (c) `k1_complete=false` iken "güvenli/uygun" onayı yok, (d) "resmi bilirkişi/sertifika" iddiası yok, (e) zorunlu yetki sınırı kaydı mevcut. İhlalde ham deterministik rapora güvenli fallback + `audit_log` uyarısı. |
| 1.2 Yapısal mevzuat atıf bağlayıcı | `backend/security/output_guard.py` (veya `backend/reporting/`) | `engine/standards_db.json` (111 satır) üzerinden `facility_class` (`konut`/`ticari`/`endustriyel`) ile ilgili geçerli standart adlarını rapora deterministik eşler (`0 USD`). |
| 1.3 Altın pano test seti + Eval Harness | `eval/golden_panels/`, `eval/run_k2_eval.py` | `STOK GORSEL/` içindeki ~12-15 pano görseli anonim kopyalarla etiketlenir (yerelde tutulur, büyük ikililer Git'e eklenmez). 3 model (`nemotron-3.5-super-vl-120b`, `nemotron-3-nano-omni-30b`, `gemini-flash`) için JSON geçerlilik, alan F1, `unreadable` oranı ve P95 gecikme ölçülür -> `eval/reports/baseline_v1.json`. |
| 1.4 HITL veri ihracatçısı | `eval/export_hitl_dataset.py` | Canlı `audit_log` içindeki `hitl_onayla/duzelt/reddet` kayıtlarını PII/adres maskelemeli ve EXIF temizlenmiş OpenAI/VLM JSONL formatına döker. |

- **SMART Kabul Eşiği (Kapı 1):**
  - `test_output_guard.py` en az 10 adversariyal ihlal senaryosunda `%100` yakalama oranıyla yeşil.
  - `eval/reports/baseline_v1.json` diskte üretilmiş ve 3 model için JSON geçerlilik (`hedef >= %98`), `unreadable` oranı, alan F1 ve P95 gecikme sayısal olarak kayıtlı.

### Faz 2: Brev L4 GPU + NGC OCR & Küçük VLM Pilotu (Tavan: `5 USD`, ~3 saat)

- **Ön Koşul Kapısı:** Faz 1 baz raporu (`baseline_v1.json`) hazır olmalı, kullanıcı `5 USD` bütçe tavanı ve `NGC_API_KEY` (veya açık ağırlık Hugging Face + vLLM yedeği) için açık onay vermeli.
- **Hedef Makine (`canlı brev ölçümü`, 31.12.2026):** `g2-standard-4:nvidia-l4:1` (`GCP`, `1x L4 24 GB`, `4 vCPU`, durdurulabilir `SP`, **`$0.85/hr`**).
- **İcra Döngüsü (Aç -> İşle -> İndir -> Kapat):**
  1. `brev create saha-ocr-pilot --type g2-standard-4:nvidia-l4:1` (100 GB disk).
  2. NGC erişimi varsa `nvcr.io/nim/nvidia/nemoretriever-ocr` veya `nemotron-parse` (yoksa açık ağırlık `PaddleOCR` + `Qwen2.5-VL-7B` vLLM) ayağa kaldırılır.
  3. Faz 1'deki aynı 12-15 altın pano fotoğrafı (tam ölçekli + Pillow şerit kırpılmış A/B) koşulur.
  4. JSON sonuçları ve süre ölçümleri `brev copy` ile yerele alınır; hemen `brev delete saha-ocr-pilot` çalıştırılır ve `brev ls` ile `0` makine kaldığı doğrulanır.
- **SMART Geçiş / Durdurma Eşiği (Kapı 2):**
  - Mikro-etiket (`B16/C25/30mA/Tip A/AC/6kA`) okuma doğruluğu **`>= +15 puan`** artar **veya** `unreadable` oranı **`>= %20`** düşerse üretime alma değerlendirilir.
  - Eşik tutmazsa **`$2.55 - $4.25`** maliyetle pilot kapatılır; kalıcı GPU yatırımı yapılmaz.

### Faz 3: HITL Data Flywheel LoRA + Mevzuat RAG + Ölçekleme (Koşullu)

- **Tetikleme Koşulu:** Canlı `audit_log` içinde **`>= 200`** insan onaylı/düzeltilmiş pano kaydı birikmesi **veya** aylık Hosted Vision API maliyetinin kalıcı GPU maliyetini aşması.
- **Eğitim (Tek Seferlik, `canlı brev ölçümü`):**
  - `massedcompute_A6000_plus` (`48 GB`, durdurulamaz, **`$0.68/hr`**, 4 saat = **`$2.72`**) veya `l40s-48gb.1x` (`48 GB`, durdurulabilir `SP`, **`$1.74/hr`**, 4 saat = **`$6.96`**) üzerinde `Qwen2.5-VL-7B` / `Nemotron Nano` LoRA (`NeMo Customizer` veya `Axolotl`).
  - **Zorunlu Kabul Kapısı:** `eval/run_k2_eval.py` üzerinde baz modele göre **`>= +5 puan` F1 artışı** ve **Kat A (hayati tehlike) recall = `%100`**. Tek bir Kat A kaçırmada model reddedilir.
  - Ağırlıklar `brev copy` ile indirilir, makine `brev delete` ile silinir.
- **Mevzuat RAG (Opsiyonel):** İleride 500+ sayfalık TS HD 60364 / EMO PDF arşivi eklendiğinde `n2d-highmem-8` (`8 vCPU`, `64 GB RAM`, `SP`, **`$0.36/hr`**, 2 saat = **`$0.72`**) veya `L4` üzerinde tek seferlik `PGVector` indeksleme.

---

## 4. Faz Kapıları ve Karar Akışı

```mermaid
flowchart LR
    F0["Faz 0: Canlı Sağlık (0 USD)"] --> G0{"Kapı 0: Geocode 200 + CI 4/4?"}
    G0 -- "Hayır" --> F0
    G0 -- "Evet" --> F1["Faz 1: Guardrail + Eval + HITL Export (0 USD)"]
    F1 --> G1{"Kapı 1: baseline_v1.json + Guard %100?"}
    G1 -- "Hayır" --> F1
    G1 -- "Evet" --> F2["Faz 2: Brev L4 OCR Pilot ($2.55-$5.00)"]
    F2 --> G2{"Kapı 2: +15 puan veya -%20 unreadable?"}
    G2 -- "Hayır" --> STOP["Kapat ve API'de Kal ($0/ay)"]
    G2 -- "Evet (ve >=200 HITL)" --> F3["Faz 3: LoRA Flywheel ($2.72-$8.70)"]
    F3 --> G3{"Kapı 3: +5 F1 ve Kat A Recall = %100?"}
    G3 -- "Evet" --> PROD["Üretim Adayı (vLLM / Açık Lisans)"]
    G3 -- "Hayır" --> ROLL["Reddet, Önceki Modelde Kal"]
```

---

## 5. Bütçe, Donanım Zamanlaması ve Harcama Tavanı

| Faz | Makine / Ortam | Kanıt Katmanı | Birim Fiyat | Maks. Süre | Tavan Bütçe | Kapanış Kuralı |
| :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| Faz 0 | Yerel Mac M4 + Oracle Always Free | `yerel kod kanıtı` | `$0.00/hr` | 2-3 saat | **`$0.00`** | Doğrudan mevcut servis |
| Faz 1 | Yerel Mac M4 + Hosted API (eval) | `yerel kod kanıtı` | `$0.00` (mevcut anahtar) | 1 gün | **`$0.00`** | Diskte `baseline_v1.json` |
| Faz 2 | `g2-standard-4:nvidia-l4:1` (`SP`, `24 GB`) | `canlı brev ölçümü` | `$0.85/hr` | 3-5 saat | **`$5.00`** | `brev copy` + `brev delete` |
| Faz 3 (LoRA) | `massedcompute_A6000_plus` (`48 GB`) veya `l40s-48gb.1x` (`SP`) | `canlı brev ölçümü` | `$0.68` / `$1.74/hr` | 4-5 saat | **`$2.72 - $8.70`** | `brev copy` + `brev delete` |
| Faz 3 (RAG, opsiyonel) | `n2d-highmem-8` (`64 GB RAM`, `SP`) | `canlı brev ölçümü` | `$0.36/hr` | 2 saat | **`$0.72`** | `brev copy` + `brev delete` |
| Acil Yedek Build (opsiyonel) | `n2d-standard-4` (`4 vCPU`, `16 GB`, `SP`) | `canlı brev ölçümü` | `$0.13/hr` | 2 saat | **`$0.26`** | İş bitince `brev delete` |

---

## 6. 10 Maddelik Red-Team Stres ve Geri Alma (Rollback) Matrisi

| # | Kırılma / Risk Senaryosu | Önlem ve Geri Alma Kuralı |
| :- | :--- | :--- |
| 1 | Unutulan açık Brev GPU makinesinin bütçe yakması | Açılışta maksimum süre tavanı; veri `brev copy` ile alındıktan sonra zorunlu `brev delete` ve `brev ls` ile `0` makine kanıtı. |
| 2 | `NGC_API_KEY` eksikliği veya NVAIE ticari lisans kilidi | Faz 2 pilotu gerekirse açık ağırlık (`PaddleOCR` + `Qwen2.5-VL-7B` vLLM) ile çalışır; üretimde NVAIE zorunlu tutan self-hosted NIM'e kilitlenilmez. |
| 3 | OCR ön-geçişinin hatalı metin üretip VLM'i yanıltması | OCR çıktısı prompt'ta yalnız "yardımcı ipucu" kalır; altın sette gerileme olursa `NVIDIA_OCR_ENABLED=false` tek env anahtarıyla kapatılır. |
| 4 | `output_guard.py` aşırı katı davranıp geçerli raporu kesmesi | Guardrail asla `HTTP 500` üretmez; ihlalde deterministik ham `report_builder.py` raporuna güvenli fallback + `audit_log` uyarısı. |
| 5 | Pillow küçültmesinin küçük sigorta etiketlerini bulanıklaştırması | Tam fotoğraf küçültme yerine şerit/bölge kırpma (tile) + `quality=90` ile A/B testi yapılır. |
| 6 | AI çıktısının `engine/decision_engine.py` kurallarını delmesi | Deterministik motor dokunulmaz kalır; `22/22` engine `pytest` her commit ve CI'da zorunlu kapıdır. |
| 7 | Nominatim fallback'inin yanlış şehir/ülke koordinatı dönmesi | `countrycodes=tr` + güven/mesafe doğrulaması + `GEOFENCE_MODE=strict` eşik koruması. |
| 8 | HITL veri ihracında PII (isim, telefon, daire no) sızıntısı | `eval/export_hitl_dataset.py` aşamasında otomatik adres/PII maskeleme + EXIF temizleme; büyük görseller Git'e eklenmez. |
| 9 | LoRA fine-tune sonrası modelin Kat A (hayati tehlike) kaçırması | Eval kapısında **Kat A recall = `%100`** zorunlu; tek bir Kat A kaçırmada yeni model reddedilir, önceki model korunur. |
| 10 | Paralel ürün tesliminin (Faz C1 Android Panel, Faz D `index.html`) aksaması | Faz 0 ve Faz 1 ince modüler eklemeler olarak yürütülür; `web/index.html` kesinlikle kapsam dışıdır. |
