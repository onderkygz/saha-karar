# Oracle CPU Sunucu Kurulumu ve Çoklu Kanal Bağlantısı (Alan Adı Olmadan)

## 1. Mimari Özet
- **Sunucu:** Oracle Cloud CPU (Ubuntu veya Oracle Linux)
- **Doğrudan IP Test Adresi:** `http://<ORACLE_IP>:8080`
- **Çift Sağlayıcılı Vision Zinciri:**
  1. Birincil: `nvidia/nemotron-3.5-super-vl-120b-a12b` (`NVIDIA_PRIMARY_API_KEY`)
  2. Yedek 1: `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning` (`NVIDIA_SECONDARY_API_KEY`)
  3. Yedek 2 (Otomatik Kesinti Koruması): `gemini-2.5-flash` (`GEMINI_API_KEY`)
- **OCR Bayrağı:** `NVIDIA_OCR_ENABLED=false` (CPU kurulumda bulut timeout önlenir)
- **Konum Kapısı:** `GEOFENCE_MODE=test_bypass` (`TEST_MODE_LOCATION_UNVERIFIED` damgası korunur)

## 2. Oracle Sunucuya Tek Komutla Kurulum
Proje kökünden (`Elektrik-Ekspertiz-AI-Projesi/`):
1. `plugin/server` ve `backend-oracle` klasörlerini sunucuda `/opt/saha-karar/` altına kopyalayın.
2. `/opt/saha-karar/backend-oracle/.env` içine `NVIDIA_PRIMARY_API_KEY`, `NVIDIA_SECONDARY_API_KEY` ve `GEMINI_API_KEY` değerlerini yazın (`chmod 600 .env`).
3. `./deploy-oracle.sh` çalıştırın.
4. `saha-karar.service` dosyasını `/etc/systemd/system/` altına koyup `sudo systemctl enable --now saha-karar` ile 7/24 servis olarak başlatın.
5. Oracle Cloud Console -> VCN -> Security List -> Ingress Rules altında TCP `8080` portunu açın (ve Ubuntu'da `ufw`/`iptables` izin verin).

## 3. Çoklu Kanal Bağlantısı (Aynı Tek Çekirdek)
- **Sağlık Kontrolü:** `GET http://<ORACLE_IP>:8080/health`
- **Kök Karakter Anayasası:** `GET http://<ORACLE_IP>:8080/api/v1/character`
- **ChatGPT Custom GPT Actions / Gemini OpenAPI:** `GET http://<ORACLE_IP>:8080/openapi.json`
- **Web / Mobil / Tablet:** `POST /api/v1/sessions` -> `POST /api/v1/sessions/{id}/vision/upload` -> `GET /api/v1/sessions/{id}/report`
- **ChatGPT / Gemini / Antigravity (Kullanıcının Kendi Vision Kotasıyla):** `GET /api/v1/directive` -> `POST /api/v1/sessions/{id}/evidence` -> `GET /api/v1/sessions/{id}/report`
