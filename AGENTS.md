# Saha Karar - Codex CLI & Antigravity Master Operator Talimatları

Bu dosya her `codex exec` ve Antigravity oturumunda otomatik bağlam olarak yüklenir.

## 1. Kesin Kural: Figma Kullanım Dışıdır (`FIGMA_DEPRECATED`)
- Figma kısıtlar nedeniyle aktif tasarım, wireframe, handoff ve bileşen akışlarından **kalıcı olarak kaldırılmıştır**.
- Yeni görevlerde **asla** Figma önerme, `figma_figma` MCP aracı isteme veya Figma dosyası/linki üretme.
- Yerine sırasıyla şu onaylı kanalları kullan:
  1. **Penpot MCP** (`penpot`): açık kaynak vektör/kanvas/SVG/bileşen birincil ikamesi.
  2. **Subframe MCP** (`subframe_subframe`): React/Tailwind üretim bileşenleri, tema tokenları ve sayfa tasarımı.
  3. **Agent-Native Design MCP** (`agent-native-design`): çok ekranlı akış kanvası, tasarım varyantları ve kod handoff.
  4. **Stitch MCP** (`stitch_StitchMCP`) + **DESIGN.md** (`design-md` skill) + **Material 3** (`m3.material.io`) + **Framer** (`framer` skill).

## 2. Zorunlu Başlangıç Referansları (`design-master` + Master Operator)
Tasarım, UI/UX, hareket, 3B, görsel, video veya ikon içeren her görevden önce:
1. `.agent/skills/MASTER_OPERATOR_PROTOCOL.md` dosyasını oku.
2. `.agent/skills/TOOL_CATALOG_MATRIX.json` içinden ilgili araç ve `mastery_pack` klasörünü seç.
3. `.agent/skills/<mastery_pack>/` altındaki 4 kalıcı öğrenim dosyasını yükle:
   - `01_ui_and_visual_map.json` (DOM seçicileri + Codex görsel çapaları; kanıtsız seçici uydurulmaz)
   - `02_api_cli_mcp_bridges.json` (MCP / CLI / REST / yerel skill köprüleri)
   - `03_master_workflows.md` (ustalık iş akışları, kısayollar, toplu işlem reçeteleri)
   - `04_edge_cases_and_fixes.json` (hata hafızası ve kanıtlanmış çözümler)

## 3. Kanal Seçim Matrisi
- **Seviye 1 (Doğrudan Protokol: MCP / CLI / API / Yerel Skill):** `penpot`, `subframe_subframe`, `agent-native-design`, `netlify_netlify`, `designkit_designkit`, `design-md`, `sleek-design-mobile-apps`, `framer`, `threejs-master`, `hyperframes*`, `minimax-mcp` mevcutsa önce bunu kullan.
- **Seviye 2 (Hibrit Tarayıcı: Antigravity DOM + Codex Görsel):** Protokol desteği olmayan sitelerde form/buton için DOM, kanvas/sürükle-bırak/görsel analiz için Codex görsel kontrolü kullan.
- **Seviye 3 (OS / Yerel Dosya Entegrasyonu):** Yerel dosya transferi, JDK/Gradle, görsel işleme ve ortam ayarlarını Codex yerel kontrolüyle yürüt.

## 4. 4 Aşamalı Operasyonel Döngü ve Self-Training
Her tasarım/araç görevini şu 4 başlıkla raporla:
1. `[BİLGİ YÜKLEME VE DURUM ANALİZİ]`
2. `[ORKESTRASYON VE UZMAN YÜRÜTME]`
3. `[ÇOK KATMANLI DOĞRULAMA]` (protokol/test + görsel çıktı)
4. `[ÖĞRENİM SETİ GÜNCELLEMESİ (SELF-TRAINING LOG)]` (`01`-`04` dosyalarına işlenen yeni kanıtlı bulgular)

## 5. Kanıt Dürüstlüğü ve Proje Güvenlik Sınırları
- Canlı DOM taraması yapılmamış web sitelerinde asla uydurma CSS/XPath/`data-testid` yazma; `evidence_status: "pending_live_dom_capture"` olarak etiketle.
- Değişiklikten önce kullanıcı onayı veya açık paket görevi olmadan şu dosyalara dokunma: `engine/decision_engine.py`, `backend/.env`, `STOK GORSEL/`, gizli anahtar/token/SSH dosyaları.
- `git commit` ve `git push` ile canlı Oracle/Netlify deploy işlemleri yalnızca Antigravity tarafından doğrulanarak yürütülür (açıkça görev verilmedikçe Codex commit/push yapmaz).
- Tasarım kararlarında her zaman 6 katmanlı CDNM ve 4 katmanlı Estetik Tercüme ilkelerini uygula; referans sitenin yüzeyini kopyalama, yapısal ilkesini soyutla.
