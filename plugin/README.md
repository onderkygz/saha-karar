# Elektrik Ekspertiz AI Plugin (TR v4.0.1)

Türkiye standartlarına (Elektrik İç Tesisleri Yönetmeliği md. 18, Topraklamalar Yönetmeliği, TS HD 60364-4-41 / 6 / 7-701, TS EN 61008-1, TS HD 308 S2 ve EV şarj için TS 13912) göre çalışan, **konum kilitli (Geofence Gate)** ve **görsel tarama (Vision) uyumlu** bağımsız konut elektrik tesisatı ekspertiz ve bilirkişi karar motoru.

## Bileşenler

- **Antigravity Plugin:** `plugin.json`, `mcp_config.json`, `rules/AGENTS.md`, `skills/elektrik-ekspertiz-vision-plugin/SKILL.md`, `assets/logo.svg`
- **Bağımsız MCP Sunucusu (`server/server.py`):** Sıfır harici bağımlılık (yalnızca Python 3 stdlib), JSON-RPC 2.0 stdio üzerinden 5 araç sunar:
  1. `start_inspection_session`
  2. `verify_location_gate` (`test_bypass` / `strict`, Haversine mesafe + 30 dk HMAC check-in bileti)
  3. `get_vision_scan_contract` (7-nokta pano/banyo görsel tarama sözleşmesi)
  4. `submit_visual_and_measurement_evidence` (`K2` görsel + SHA-256 hash + `K1` cihaz ölçümleri)
  5. `evaluate_and_generate_report` (`0-100` skor, `KARAR-1..6`, 7 negatif kural, L2 özet veya L3 7 bölümlü Bilirkişi Ön Raporu)
- **Bağımsız CLI (`server/cli.py`):** MCP istemcisi olmadan terminalden doğrudan JSON dosyasıyla çalışır.
- **Canlı Saha Uygulaması (Gizli Spacefast):** `https://konut-elektrik-ekspertiz.space.fast/` (`Dijital-Abi` takımı `private`)

## Test Modundan Üretim Moduna Geçiş (Konum Kilidi)

Varsayılan mod **strict**'tir. `mcp_config.json` içindeki `GEOFENCE_MODE` değeri `strict` olarak ayarlanmıştır. Test amaçlı konum doğrulamasını devre dışı bırakmak yalnızca açıkça `GEOFENCE_MODE=test_bypass` seçildiğinde olur ve tüm çıktılarda `TEST_MODE_LOCATION_UNVERIFIED` damgası yer alır. Üretimde adres-konum eşleşmesi zorunludur; `MISSING_COORDINATES`, `LOCATION_MISMATCH`, `TICKET_EXPIRED` ve `INVALID_TICKET` durumlarında görsel tarama ve kanıt gönderimi engellenir.

**Taşınabilirlik:** `mcp_config.json` aktif kurulumun mutlak yolunu gösterir. Projeyi kopyalayan bir kurulumda `args` yolunu plugin klasörüne göre güncelleyin (ör. `plugin/server/server.py`); `test_bypass` yalnızca test amaçlı, üretimde kullanmayın.

## K1 Kanıt Paketi ve Şema Dürüstlüğü

- `K1` tek bir ölçüm değeriyle tamamlanmış sayılmaz. TT için toprak direnci + Meger + 30 mA RCD açma testi; TN için bu paket + `Zs`; IT için IMD doğrulaması gerekir. Eksik alan varsa temiz vaka **KARAR-4 / VERİ YETERSİZ** olur; mevcut B bulgusu varsa KARAR-2 ile “K1 eksik” notu verilir.
- Görsel şema `panel_labels_missing`, `loose_sockets_visible`, `thermal_damage`, `loose_connection` ve `inverter_or_pulsed_load_evidence` alanlarında `"yes" | "no" | "unreadable"` string statesini kullanır. `"no"` boolean’a coerce edilmez; okunamayan alan “no” sanılmaz.
- Termal hasar (erime/kızarıklık/ark) A; sadece gevşek bağlantı B. AC Tipi 30 mA RCD, inverter/pulsatil/elektronik yük kanıtı yoksa otomatik B değil; yük tipi doğrulama notu (C) üretilir ve yük listesi teyidi istenir. 20 Ω yasal kritik sınır değil saha pratiğidir; TT `R_A × IΔn ≤ 50 V` (ıslak 25 V) ve TN/IT için Zs/IMD esastır.

## Test ve CLI Çalıştırma

```bash
# V4.0.1 regresyon testleri
python3 plugin/server/tests/test_regression_v41.py

# Tüm birim, Geofence, Red-Team ve MCP JSON-RPC testleri
python3 plugin/server/tests/test_engine.py
```
