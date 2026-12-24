# Elektrik Ekspertiz AI Plugin (TR v3.1)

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

Varsayılan mod test amaçlı `GEOFENCE_MODE=test_bypass` olarak ayarlıdır (tüm çıktılarda `TEST_MODE_LOCATION_UNVERIFIED` damgası yer alır). Üretimde adres-konum eşleşmesini zorunlu kılmak için `mcp_config.json` içindeki `GEOFENCE_MODE` değerini `"strict"` yapın.

## Test ve CLI Çalıştırma

```bash
# Tüm birim, Geofence, Red-Team ve MCP JSON-RPC testleri
python3 ~/.gemini/config/plugins/elektrik-ekspertiz-plugin/server/tests/test_engine.py

# Bağımsız CLI çalıştırma
python3 ~/.gemini/config/plugins/elektrik-ekspertiz-plugin/server/cli.py --input ornek.json --level L3
```
