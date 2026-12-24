# ChatGPT Custom GPT Actions Bağlantı Rehberi (Saha Karar)

ChatGPT Plus/Pro aboneliği olan kullanıcılar kendi ChatGPT Vision kotalarını kullanarak doğrudan Oracle Ortak Çekirdeğine bağlanabilir.

## 1. Custom GPT Actions (OpenAPI Import)
1. ChatGPT > **Explore GPTs > Create > Configure > Actions > Create new action** ekranını açın.
2. **Import from URL** alanına canlı Oracle OpenAPI şemasını yapıştırın:
   - `http://92.6.72.58:8080/openapi.json` *(Not: ChatGPT Actions üretimde HTTPS zorunlu kılar; alan adı aldığınızda `https://<alan-adiniz>/openapi.json` veya geçici olarak `https://92.6.72.58.sslip.io/openapi.json` ile Let's Encrypt HTTPS bağlanır.)*
3. **Authentication:** Test aşamasında `None` (üretimde `API Key` Bearer header eklenir).

## 2. Custom GPT System Instructions (Kök Karakter)
Canlı Kök Karakter metnini şu adresten kopyalayıp doğrudan **Instructions** kutusuna yapıştırın:
- `http://92.6.72.58:8080/api/v1/character`

## 3. Çalışma Akışı (Sıfır Token Maliyeti)
1. Kullanıcı ChatGPT sohbetine sigorta panosu / priz fotoğrafı yükler.
2. ChatGPT önce `GET /api/v1/directive` çağırıp 360 derece standart tarama adımlarını ve K2 JSON şablonunu alır.
3. ChatGPT kendi Vision modeliyle fotoğrafı okuyup yalnız gözle görünen alanları doldurur (görülemeyenler `unreadable`/`null`).
4. ChatGPT `POST /api/v1/sessions` (uygun `user_role` ile) ve `POST /api/v1/sessions/{session_id}/evidence` çağırarak deterministik `KARAR-1..6` sonucunu ve `GET /api/v1/sessions/{session_id}/report` çıktısını kullanıcıya sunar.
