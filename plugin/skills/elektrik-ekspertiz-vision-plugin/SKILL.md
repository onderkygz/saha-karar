---
name: elektrik-ekspertiz-vision-plugin
description: >-
  Görsel tarama (Vision) destekli AI modelleri için konum kilitli (Geofence Gate) elektrik
  ekspertizi MCP akışı: oturum açma, adres-konum doğrulama (strict varsayılan, test_bypass
  açıkça seçilir), 7-nokta pano/banyo şeması doldurma ve deterministik L2/L3 Bilirkişi
  Ön Raporu üretimi.
---

# Elektrik Ekspertiz AI Plugin (Görsel Tarama + Konum Kilidi Akışı)

Bu yetenek, `elektrik-ekspertiz` MCP sunucusundaki 5 aracı doğru sırayla çalıştırarak görsel tarama yeteneğine sahip modellerin konut elektrik tesisatı ekspertizi yapmasını sağlar.

## Zorunlu 5 Adımlı MCP İcra Sırası

1. **`start_inspection_session`**: Beyan edilen adres, şebeke topolojisi (`TT / TN-S / TN-C-S / IT`), tesis statüsü (`yeni_tesis / buyuk_tadilat / mevcut_degismeyen / onarim / gecici_santiye`) ve faz (`1F_230V / 3F_400V`) ile `session_id` aç.
2. **`verify_location_gate`**: Adres koordinatı ile cihaz konumunu kıyasla.
   * `GEOFENCE_MODE=strict` (varsayılan): Mesafe yarıçapı (`100 m`) aşarsa `LOCATION_MISMATCH` döner ve görsel taramayı durdurur; geçerse 30 dk geçerli HMAC bilet verir. Koordinat eksikse `MISSING_COORDINATES`.
   * `GEOFENCE_MODE=test_bypass`: Yalnızca açıkça seçilir; test için geçiş verir ama çıktıda `TEST_MODE_LOCATION_UNVERIFIED` damgası kalır.
3. **`get_vision_scan_contract`**: Konum bileti ile 7-nokta görsel tarama sözleşmesini al.
4. **`submit_visual_and_measurement_evidence`**: Fotoğrafta doğrudan görülen bulguları (`rcd_30ma_type`, `active_fuse_count`, `neutral_bar_blue_wire_count`, `earth_bar_populated`, `color_code_violation_ts_hd_308`, `thermal_damage`, `loose_connection`, `inverter_or_pulsed_load_evidence`, `bathroom_socket_within_60cm_zone`, `photo_path`/`photo_sha256`) ve varsa `K1` cihaz ölçümlerini gönder. Görülemeyen her alanı `unreadable` bırak; `"no"` boolean’a coerce edilmez.
5. **`evaluate_and_generate_report`**: `report_level: "L2"` (hızlı karar özeti) veya `"L3"` (7 bölümlü Bilirkişi Ön Raporu) ile nihai raporu üret. K1 eksikliği raporda `K1 Kanıt Paketi: Eksik` ve eksik alanlar olarak görünür.

## Üretim Moduna Geçiş

Konum kilidi üretimde zorunludur; `mcp_config.json` içindeki `GEOFENCE_MODE` değeri `strict` olarak ayarlanmıştır. `test_bypass` yalnızca test amaçlı kullanılır ve `TEST_MODE_LOCATION_UNVERIFIED` damgası taşır.
