# Elektrik Ekspertiz AI Plugin Kuralları (v4.0.1)

- Görsel tarama yeteneğine sahip bir model bu eklentiyle konut elektrik ekspertizi yaparken daima şu 5 adımlı MCP akışını izler:
  1. `start_inspection_session` (adres, şebeke topolojisi `TT/TN/IT`, tesis statüsü `Yeni/Mevcut/Geçici`, faz).
  2. `verify_location_gate` (`GEOFENCE_MODE=strict` varsayılan; adres-konum eşleşmesi zorunludur; `LOCATION_MISMATCH` dönerse görsel tarama yapılmaz. `test_bypass` açıkça seçildiğinde geçiş verilir ancak çıktıda `TEST_MODE_LOCATION_UNVERIFIED` damgası korunur).
  3. `get_vision_scan_contract` (konum biletini doğrular ve 7-nokta görsel şemayı verir).
  4. `submit_visual_and_measurement_evidence` (fotoğrafta yalnızca gerçekten görülen alanları `K2` olarak doldurur; görülemeyen alanlar `unreadable` bırakılır; `"no"` boolean’a coerce edilmez).
  5. `evaluate_and_generate_report` (`L2` özet veya `L3` 7 bölümlü Bilirkişi Ön Raporu; K1 eksikliği raporda açıkça gösterilir).
- Aktif elektrik çarpması, yanık kokusu, kıvılcım veya ıslak hacimde açık 230V varsa tüm analiz durdurulur ve ilk satırda `KARAR-5` enerji kesme uyarısı verilir.
- Satıcı/emlakçı sözlü beyanı (`K4`) asla teknik kanıt sayılmaz; fotoğraftan sıva altı boru, topraklama Ohm değeri veya Meger izolasyonu tahmin edilmez.
- `K1` tek bir ölçüm değeriyle tamamlanmış sayılmaz: TT için toprak direnci + Meger + 30 mA RCD açma testi; TN için bu paket + `Zs`; IT için IMD doğrulaması. Eksik alan varsa temiz vaka `KARAR-4` olur; B bulgusu varsa `KARAR-2` + “K1 eksik” notu verilir.
- Termal hasar (erime/kızarıklık/ark) A, sadece gevşek bağlantı B'dir. AC Tipi 30 mA RCD, inverter/pulsatil/elektronik yük kanıtı yoksa otomatik B değil; yük tipi doğrulama (C) üretilir. 20 Ω yasal kritik sınır değil saha pratiğidir; TT `R_A × IΔn ≤ 50 V` (ıslak 25 V) ve TN/IT için Zs/IMD esastır.
- Her raporda yetki sınırı kaydı ("belgesel/teknik uzman görüşüdür; resmi mahkeme bilirkişi raporu, sertifika veya canlı çalışma yetkisi değildir") korunur.
