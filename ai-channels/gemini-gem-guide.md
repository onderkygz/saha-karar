# Google Gemini (Gem / API / Extension) Bağlantı Rehberi (Saha Karar)

Gemini aboneliği olan kullanıcılar aynı Oracle Ortak Çekirdeğini iki şekilde kullanabilir:

1. **Gemini Gem (System Instructions):**
   - `http://92.6.72.58:8080/api/v1/character` adresindeki **Kök Karakter (v1.0 + Rol Belirleme Protokolü)** metnini Gem talimatına ekleyin.
   - `GET http://92.6.72.58:8080/api/v1/directive` çıktısındaki 7-nokta K2 şemasını referans bilgi olarak yükleyin.
2. **Gemini Function Calling / OpenAPI Araç Bağlantısı:**
   - `http://92.6.72.58:8080/openapi.json` şemasını doğrudan araç tanımı olarak bağlayın.
   - Gemini fotoğrafı kendi Vision modeliyle okuyup `POST /api/v1/sessions/{session_id}/evidence` üzerinden deterministik karar ve `L2/L3` rapor alır.
