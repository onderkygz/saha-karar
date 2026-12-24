# Antigravity Plugin + Oracle Ortak Çekirdek Köprüsü

Mevcut yerel Antigravity eklentisi (`~/.gemini/config/plugins/elektrik-ekspertiz-plugin/`) ile Oracle sunucudaki canlı çekirdek (`http://92.6.72.58:8080`) **birebir aynı deterministik motoru** (`plugin/server/decision_engine.py`, `directive_builder.py`, `geofence.py`, `report_builder.py`) çalıştırır.

- **Yerel MCP Modu:** Antigravity içindeki `elektrik-ekspertiz-plugin` çevrimdışı veya yerel dosya analizinde doğrudan yerel Python MCP sunucusunu kullanır.
- **Ortak Bulut Modu (Oracle):** Web (`http://92.6.72.58:8080/studio/`), Mobil (`mobile-app/`), Tablet (`tablet-app/`), ChatGPT ve Gemini oturumlarıyla ortak veritabanı paylaşımı gerektiğinde aynı REST uç noktaları (`http://92.6.72.58:8080/api/v1/...`) kullanılır.
