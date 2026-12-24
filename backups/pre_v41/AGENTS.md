# Elektrik Ekspertiz AI Plugin Kuralları

- Görsel tarama yeteneğine sahip bir model bu eklentiyle konut elektrik ekspertizi yaparken daima şu 5 adımlı MCP akışını izler:
  1. `start_inspection_session` (adres, şebeke topolojisi `TT/TN/IT`, tesis statüsü `Yeni/Mevcut/Geçici`, faz).
  2. `verify_location_gate` (`GEOFENCE_MODE=strict` ise adres-konum eşleşmesi zorunludur; `LOCATION_MISMATCH` dönerse görsel tarama yapılmaz. `test_bypass` modunda geçiş verilir ancak çıktıda `TEST_MODE_LOCATION_UNVERIFIED` damgası korunur).
  3. `get_vision_scan_contract` (konum biletini doğrular ve 7-nokta görsel şemayı verir).
  4. `submit_visual_and_measurement_evidence` (fotoğrafta yalnızca gerçekten görülen alanları `K2` olarak doldurur; görülemeyen alanlar `unreadable` bırakılır).
  5. `evaluate_and_generate_report` (`L2` özet veya `L3` 7 bölümlü Bilirkişi Ön Raporu).
- Aktif elektrik çarpması, yanık kokusu, kıvılcım veya ıslak hacimde açık 230V varsa tüm analiz durdurulur ve ilk satırda `KARAR-5` enerji kesme uyarısı verilir.
- Satıcı/emlakçı sözlü beyanı (`K4`) asla teknik kanıt sayılmaz; fotoğraftan sıva altı boru, topraklama Ohm değeri veya Meger izolasyonu tahmin edilmez.
- Her raporda yetki sınırı kaydı ("belgesel/teknik uzman görüşüdür; resmi mahkeme bilirkişi raporu, sertifika veya canlı çalışma yetkisi değildir") korunur.
