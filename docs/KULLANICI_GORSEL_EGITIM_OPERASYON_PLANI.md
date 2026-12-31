# Saha Karar: Kullanıcı Görsellerinden Eğitim Veri Seti Operasyon Planı

**Sonuç (BLUF):** Kullanıcıların uygulamaya yüklediği gerçek elektrik panosu ve tesisat görselleri; **opsiyonel KVKK açık rızası (`ai_training_anonymized`)**, **otomatik EXIF/PII anonimleştirme**, **3 kademeli etiket kalite kapısı (Altın / Gümüş / Karantina)** ve **oturum bazlı sızıntısız bölümleme (`80/10/10`)** ile hukuken güvenli ve model eğitimine hazır bir veri fabrikasına dönüştürülür. Mevcut `consents`, `photos`, `evidence_k2`, `audit_log` tabloları ve OCI `saha-karar-docs` (10 GiB Always Free) altyapısı bu operasyona doğrudan uygundur.

**Tarih:** 31.12.2026
**Versiyon:** 1.0
**Kapsam Dışı:** Bu turda uygulama kodu, veritabanı, canlı sunucu veya Brev kaynağı değiştirilmez (`0 USD` harcama). `web/index.html` ve `engine/decision_engine.py` karar kuralları dokunulmaz kalır.
**İlgili Kaynaklar:** `backend/kvkk/router.py`, `backend/db/models.py`, `backend/documents/storage.py`, `docs/NVIDIA_DARBOGAZ_VE_AKSIYON_MIMARISI_PLANI.md`.

---

## 1. Uçtan Uca Operasyon Akışı

```mermaid
flowchart TD
    UP["Kullanıcı Görsel Yüklemesi (new-inspection.html / Android)"] --> CONSENT{"KVKK Rıza Kapısı: ai_training_anonymized aktif ve revoked_at IS NULL?"}
    CONSENT -- "Hayır" --> EXP_ONLY["Yalnız Ekspertizde Kullan (Eğitim Havuzuna GİRMEZ)"]
    CONSENT -- "Evet" --> SAN["Otomatik Temizlik (sanitizer.py): EXIF/GPS Sil + >=720px + Bulanıklık + pHash Tekilleştirme"]
    SAN --> PII{"PII / Yüz / Fatura / Daire No Riski?"}
    PII -- "Şüpheli" --> QUAR["Karantina (Eğitim Dışı / İnceleme Bekler)"]
    PII -- "Temiz" --> DEID["Kimlik Bağını Kopar (sample_uuid; user_id / address / GPS YOK)"]
    DEID --> OCI["OCI Object Storage: training_pool/raw_clean/"]
    OCI --> TIER{"Etiket Güvenilirliği ve Kalite Kademesi"}
    TIER -- "Eksper Onaylı + K1 Teyitli" --> GOLD["Altın (Gold) - Ağırlık 1.0x"]
    TIER -- "Kullanıcı HITL Onaylı + Temiz" --> SILVER["Gümüş (Silver) - Ağırlık 0.5x (%20 Eksper Denetimli)"]
    TIER -- "Bulanık / unreadable > %70 / Kopya" --> QUAR
    GOLD --> CUR["Active Learning Kürasyonu (hitl_duzelt ve Nadir Kat A/B Öncelikli)"]
    SILVER --> CUR
    CUR --> SPLIT["Sınıf Dengesi + 80/10/10 Oturum Bazlı Sızıntısız Split (curated_vN)"]
    SPLIT --> BREV["Brev GPU (brev copy -> LoRA Eğitimi -> Ağırlık İndir -> brev delete)"]
    BREV --> GATE{"Sabit Altın Test Kapısı: Kat A Recall = %100 ve >= +5 F1?"}
    GATE -- "Evet" --> PROD["Yeni Model Sürümü Adayı"]
    GATE -- "Hayır" --> REJ["Reddet, Önceki Modelde Kal"]
```

---

## 2. Sütun 1: KVKK (6698 s.K.) Açık Rıza, Geri Alma ve Saklama Yönetişimi

- **Ayrı ve Opsiyonel Açık Rıza (Opt-In):**
  - Mevcut `consents` tablosuna yeni tür eklenir: `consent_type = "ai_training_anonymized"`, `version = "1.0"`.
  - **Varsayılan: İşaretli değil (kapalı).** Hizmetten yararlanmak (ekspertiz ve rapor almak) kesinlikle bu rızaya bağlanmaz.
  - Kayıt sonrasında `settings.html` ve Android Profil ekranında tek dokunuşla açılıp kapatılabilir.
- **Rıza Geri Alma Ucu:** Mevcut `consents.revoked_at` sütunu kullanılarak `DELETE /api/v1/kvkk/consents/{consent_type}` ucu eklenir.
- **Geri Alma ve Hesap Silme (`DELETE /api/v1/kvkk/me`) Etki Matrisi:**

| Veri Katmanı | Rıza Geri Alındığında | Hesap Silindiğinde (`DELETE /me`) | Dayanak |
| :--- | :--- | :--- | :--- |
| Canlı ekspertiz fotoğrafı (`photos`) | Etkilenmez (ekspertiz kaydı sürer) | 30 gün sonra kalıcı silinir | Sözleşme / yasal saklama |
| Henüz eğitime girmemiş aday (`training_samples.status = candidate`) | **Anında havuzdan düşer ve OCI nesnesi silinir** | **Anında havuzdan düşer ve OCI nesnesi silinir** | KVKK m. 7 |
| Geri döndürülemez anonimleştirilmiş ve eğitilmiş model ağırlıkları | Etkilenmez (geri izlenemez) | Etkilenmez (geri izlenemez) | KVKK m. 28/1-b |

---

## 3. Sütun 2: Otomatik Anonimleştirme ve Kalite Filtreleme (`backend/training/sanitizer.py`)

| Adım | İşlem | Eşik / Kural | Başarısız Olursa |
| :--- | :--- | :--- | :--- |
| 1. Meta Veri İmhası | Pillow yeniden kodlama ile tüm EXIF, GPS, kamera seri no ve zaman damgalarının silinmesi | `%100` temizlenmiş yeni JPEG/PNG | Kayıt reddedilir |
| 2. Çözünürlük Kontrolü | Kısa kenar ve dosya bütünlüğü doğrulaması | Min. `720px` kısa kenar, bozuk olmayan dosya | `quarantine` |
| 3. Bulanıklık Tespiti | Laplacian variance veya kenar keskinliği ölçümü | Alt eşik (bulanık / hareket izi) | `quarantine` |
| 4. Tekilleştirme | Algısal özet (`pHash`) karşılaştırması | Hamming mesafesi `<= 6` | `duplicate` (eğitim dışı) |
| 5. PII Görsel Taraması | Yüz, isim/telefon etiketi, elektrik faturası/abone no, daire kapı no kontrolü | Şüpheli metin veya yüz tespiti | Bulanıklaştır veya `quarantine` |
| 6. Kimlik Ayrıştırma | Yeni `sample_uuid` atanır; `email`, `address`, `session_id`, GPS kopyalanmaz | Yalnız izinli teknik alanlar | Kayıt durdurulur |

**Sızıntısız Meta Şema (İzinli Tek Alanlar):** `sample_uuid`, `photo_type`, `facility_class`, `earthing_system`, `clean_sha256`, `ground_truth_json`, `tier`, `dataset_version`.

---

## 4. Sütun 3: 3 Kademeli Etiket Güvenilirliği, Active Learning ve Sınıf Dengesi

| Kademe | Kabul Koşulu | Eğitim Ağırlığı | Doğrulama/Test Kullanımı |
| :--- | :--- | :---: | :--- |
| **Altın (Gold)** | Belge onaylı Eksper onayı + K1 fiziksel ölçüm çapraz teyidi | `1.0x` | Test/doğrulama setine girebilir |
| **Gümüş (Silver)** | Kullanıcı HITL onayı + netlik/dedup geçti + rastgele `%20` eksper örnekleme denetimi | `0.5x` | Yalnız eğitim seti |
| **Karantina / Red** | Bulanık, pano kapağı kapalı (`unreadable > %70`), kopya, PII riskli veya rızasız | `0` | Eğitim dışı |

### Active Learning Öncelik Sırası (En Değerli Veriyi Önce Etiketle)
1. **AI ile insanın ayrıştığı vakalar:** `audit_log` içindeki `hitl_duzelt` ve `hitl_reddet` kayıtları.
2. **Nadir ve hayati Kat A / Kat B kusurları:** 30 mA RCD eksikliği, sıfırlama köprüsü, ortak nötr, yanık/ark izi, ıslak hacimde açık 230V.
3. **Az temsil edilen görsel türleri:** `sayac_kofre`, `banyo_islak_hacim`, `asma_tavan_buat`, `endustriyel_pano_kompanzasyon`, `priz`.

### Sınıf Dengesi ve Sızıntısız Bölümleme Kuralları
- **Sağlam / Kusurlu oranı:** Maksimum `60/40`.
- **Tekil `photo_type` tavanı:** Toplam setin `%45`'ini geçemez.
- **Sızıntısız Split (`80/10/10`):** Aynı tesise / oturuma ait birden fazla fotoğraf (ve `pHash` yakın kopyalar) kesinlikle aynı kümede kalır; aynı pano hem `train` hem `test` kümesine giremez.

---

## 5. Sütun 4: Uygulama İçi Teknik Mimari ve Haftalık Operasyon Ritmi

### Veritabanı Eklentisi (Alembic `0002_training_pool.py`)
Yeni tablo: `training_samples`
- Kimlik ve dosya: `id`, `sample_uuid` (unique), `source_photo_id` (`FK photos.id ON DELETE SET NULL`), `clean_object_key`, `clean_sha256`, `phash`.
- Teknik bağlam: `photo_type`, `facility_class`, `earthing_system`.
- Etiket ve kürasyon: `tier` (`gold` / `silver` / `quarantine`), `ground_truth_json`, `ai_prediction_json`, `hitl_diff_json`, `curator_user_id`, `dataset_version`, `status` (`candidate` / `approved` / `rejected` / `exported` / `revoked`), `created_at`.

### Backend API Uçları (`backend/training/router.py`, yalnız `eksper` onaylı / `admin`)
- `GET /api/v1/training/candidates`: Active Learning öncelik sıralı aday listesi.
- `POST /api/v1/training/curate/{id}`: Eksper onayı / düzeltmesi / karantina kararı + `audit_log`.
- `GET /api/v1/training/stats`: Sınıf dengesi, `tier` sayıları ve eksik `photo_type` raporu.
- `POST /api/v1/training/export`: Onaylı, rızası aktif ve PII temiz kayıtları `curated_vN` JSONL + manifest olarak dışa aktarır.

### Uygulama Arayüzü (Mevcut Panel Kabuğunda; `web/index.html` Dokunulmaz)
- `settings.html` ve Android Profil: Opsiyonel `ai_training_anonymized` rıza anahtarı + açıklama + tek tıkla geri alma.
- `admin.html` / `review.html`: **"Eğitim Havuzu"** kürasyon sekmesi (temizlenmiş fotoğraf önizlemesi, sınıf dağılım kartı, Altın/Gümüş/Karantina aksiyonları).

### Haftalık Operasyon Ritmi
1. **Pazartesi (otomatik):** Aday tarama + `stats` üzerinden eksik sınıf/kusur açığı raporu.
2. **Çarşamba (20 dk eksper kürasyonu):** Haftada 30-50 öncelikli örneğin (`hitl_duzelt` ve nadir Kat A/B) onaylanması.
3. **Eşik dolduğunda:** `curated_vN` sürüm kilitlemesi ve eğitim tetikleme.

---

## 6. Sütun 5: Eğitim Kilometre Taşları ve Depolama / Brev Bütçesi

| Kilometre Taşı | Onaylı Veri Eşiği | Hedef Aksiyon | Makine / Depolama | Tahmini Maliyet |
| :--- | :--- | :--- | :--- | :---: |
| **Eşik 1 (Pilot)** | `30 - 50` Altın | OCR / `nemotron-parse` + VLM kıyas pilotu | Brev `g2-standard-4:nvidia-l4:1` (`$0.85/hr`, `S`) | **`~$2.55`** (3 saat) |
| **Eşik 2 (LoRA v1)** | `200+` onaylı (`>= 40` Kat A/B kusur) | İlk alan uzmanı VLM LoRA eğitimi | `massedcompute_A6000_plus` (`$0.68/hr`) veya `l40s-48gb.1x` (`$1.74/hr`) | **`$2.72 - $6.96`** (4 saat) |
| **Eşik 3 (Flywheel v2+)** | `1.000+` onaylı | Çeyreklik Data Flywheel + yeniden doğrulama | Tek seferlik Brev GPU + zorunlu `brev delete` | **`~$5 - $9` / çeyrek** |
| **OCI Depolama** | `1.000` temizlenmiş JPEG (~500 KB/adet) | `saha-karar-docs/training_pool/` | ~`500 MB` (Always Free 10 GiB limitinin `%5`'i) | **`$0.00/ay`** |

**Zorunlu Model Kabul Kapısı:** Her yeni sürüm sabit Altın Test Seti'nde **Kat A Recall = `%100`** ve önceki sürüme göre **`>= +5 puan` F1** sağlamadıkça üretime alınmaz.

---

## 7. 8 Maddelik Hukuki ve Teknik Red-Team Risk / Geri Alma Matrisi

| # | Risk Senaryosu | Önlem ve Geri Alma Kuralı |
| :- | :--- | :--- |
| 1 | Rızasız kullanıcı görselinin eğitim havuzuna sızması | Çift kontrol: hem `sanitizer.py` girişinde hem `export` anında `consents` tablosunda `revoked_at IS NULL` doğrulaması. |
| 2 | EXIF GPS veya cihaz seri numarası sızıntısı | Orijinal dosya eğitim havuzuna asla kopyalanmaz; Pillow ile yeniden kodlanmış meta-temiz kopya saklanır + otomatik birim testi. |
| 3 | Fotoğraf içi yüz, fatura, telefon veya kapı numarası | Şüpheli kayıt otomatik `quarantine` edilir; kürasyon ekranında eksper son göz kontrolü yapar. |
| 4 | Aynı tesisin hem `train` hem `test` setine girmesi (sahte yüksek skor) | Oturum kimliği ve `pHash` kümesi bazında deterministik `80/10/10` grup split uygulanır. |
| 5 | Yalnız sağlam/temiz pano birikip Kat A kusurunun kaçırılması | `60/40` sağlam/kusurlu tavanı + **Kat A Recall = `%100`** sert kabul kapısı. |
| 6 | Rıza geri alma sonrası staging kalıntısı kalması | `DELETE /api/v1/kvkk/consents/ai_training_anonymized` aynı işlemde `status='revoked'` yapar ve OCI `clean_object_key` nesnesini siler. |
| 7 | OCI 10 GiB Always Free kotasının aşılması | `sanitizer.py` çıktı boyutunu ~`500 KB` JPEG ile sınırlar; `stats` ekranında `%70` (`7 GiB`) kota uyarısı gösterilir. |
| 8 | Brev GPU diskinde eğitim görsellerinin unutulması | Eğitim sonrası ağırlık/rapor `brev copy` ile indirilir, makine `brev delete` ile silinir ve `brev ls` ile `0` makine kanıtlanır. |

---

## 8. Önerilen Uygulama Sırası (4 Küçük Dilim)

1. **Dilim 1 (KVKK + Şema):** `ai_training_anonymized` rıza ucu (`DELETE /consents/{type}`) + Alembic `0002_training_pool.py` + `settings.html` rıza anahtarı.
2. **Dilim 2 (Temizlik Motoru):** `backend/training/sanitizer.py` (EXIF silme, `720px`, bulanıklık, `pHash`, PII kapısı) + birim testler.
3. **Dilim 3 (Kürasyon + Export):** `backend/training/router.py` (4 uç) + `admin.html`/`review.html` Eğitim Havuzu sekmesi + `export` JSONL.
4. **Dilim 4 (Pilot -> Flywheel):** `30-50` Altın dolunca Brev `L4` pilotu; `200+` onaylı dolunca LoRA `v1`.
