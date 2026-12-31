# Faz 1 · Altın pano K2 ve HITL

Komutları proje kökünden çalıştırın. Çıktı için yeni bir dosya adı seçin.

## Görselleri değerlendirme

```sh
./backend/.venv/bin/python eval/run_k2_eval.py --dry-run
./backend/.venv/bin/python eval/run_k2_eval.py --dry-run --manifest eval/golden_manifest.json --images-dir "STOK GORSEL" --output dry.json
```

Varsayılan kip çevrimdışıdır. Manifesti doğrular, görselleri bellekte temizler, ret nedenlerini ve kabul edilenlerin ortalama kenar sapması ile OCR öncesi ve sonrası Base64 boyutunu bayt olarak verir. OCR hazırlığı hedef boyuta inemezse özgün boyut korunabilir.

**Uyarı — `--live` görselleri dış servise gönderir ve API kredisi harcar.**
Önce görünür kişisel bilgileri ve aktarım yetkisini kontrol edin. EXIF temizliği görüntüdeki yazıları silmez. Ortamda `NVIDIA_PRIMARY_API_KEY`, `NVIDIA_API_KEY` veya `NVIDIA_SECONDARY_API_KEY` gerekir. Mevcut istemci yapılandırılmışsa OCR ve yedek sağlayıcı da kullanabilir.

```sh
./backend/.venv/bin/python eval/run_k2_eval.py --live --output live.json
```

JSON geçerlilik oranı kabul edilen görsellerde nesne döndüren çağrıların payıdır. Çağrı hataları da başarısız sayılır. P95 tüm denemelerin en yakın üst sırasından alınır. Geçerli yanıtlarda eksik, boş, `null` veya `unreadable` alanlar okunamamış sayılır.

## İnsan doğrulaması

Dokuz kayıt başlangıçta `template_unannotated` durumundadır. Fotoğraf türü öneridir. `konut` ve `TT` değerlendirme bağlamıdır. Dosya adını dizinsiz tutun. Uzman fotoğraf türünü kontrol edip yalnız doğruladığı alanları `expected_k2` içine girer.

| Alan | Örnek değer veya biçim |
| --- | --- |
| main_breaker | "C40" |
| rcd_present, grounding_bar_visible, burn_or_heat_marks | true veya false |
| rcd_rating_ma | 30 |
| rcd_type | "A" |
| mcb_ratings | ["B10", "C16"] soldan sağa |
| cabling_condition | "good", "fair", "poor" veya "damaged" |

En az bir alan doğrulanınca `status` değerini `annotated`, `annotation_required` değerini `false` yapın. Belirsiz alanları `null` bırakın. Precision, recall ve F1 yalnız doğrulanan alanlarda tam eşleşmeyle hesaplanır. Yanlış değer hem yanlış pozitif hem yanlış negatif, okunamayan tahmin yalnız yanlış negatif sayılır.

## HITL dışa aktarımı ve KVKK

```sh
./backend/.venv/bin/python eval/export_hitl_dataset.py --output hitl.json
./backend/.venv/bin/python eval/export_hitl_dataset.py --database-url "$DATABASE_URL" --output gold.json --dataset-version hitl_v1 --tiers gold --group-by sample_uuid
```

Varsayılan bağlantı `DATABASE_URL` üzerinden alınır. JSON listesine yalnız `approved` durumundaki `gold,silver` örnekleri girer. Kullanıcı bağlantısı varsa geri alınmamış `ai_training_anonymized` rızası aranır. Veritabanına yazılmaz. Kimlik ve iletişim alanları, disk yolları, görseller ve ham denetim içerikleri aktarılmaz. Etiketlerde yalnız desteklenen K2 değerleri korunur. Bilinmeyen denetim eylemleri `other` olur. Örnek UUID'si ve temiz görsel özeti eşleştirmeye izin verdiği için çıktıya erişimi sınırlayın.

Varsayılan `--group-by phash` aynı veya en fazla 6 bit farklı 64 bit dHash değerlerini geçişli olarak gruplar. Özet boşsa örnek UUID'si kullanılır. Grup anahtarı deterministik olarak train/val/test kümelerine yaklaşık %80/%10/%10 oranında atanır. Küçük setlerde oranlar değişebilir. Yeni örnekler grupları birleştirebildiğinden karşılaştırmalarda aynı veri sürümünü kullanın.
