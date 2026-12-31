# Master Operator Protokolü (Design Master + Figma-Sız Çoklu Erişim)

Bu protokol, **Google Antigravity** (Baş Orkestratör ve Bilgi Mimarı) ile **Codex CLI** (Yüksek Görsel Algı ve OS/GUI Kontrolcüsü) ikilisinin web tasarım, UI/UX, hareket, 3B, görsel, video ve ikon araçlarını `design-master` zanaat ilkeleriyle kalıcı olarak öğrenip en üst düzey teknik uygulayıcı (**Master Operator**) olarak yönetmesi için tek kanonik rehberdir.

## 1. Figma Kullanım Dışı Bildirimi ve Yerine Geçen Mimari
Kısıtlar nedeniyle **Figma artık kullanım dışıdır (`FIGMA_DEPRECATED`)**. Yeni tasarım, wireframe, sistem tokenı, ikon veya geliştirici handoff işlerinde Figma kullanılmaz.

| Eski Figma İhtiyacı | Yeni Birincil Araç (Seviye 1) | Yedek / Tamamlayıcı Kanal |
|---|---|---|
| Açık kaynak vektör / wireframe / kanvas | **Penpot MCP** (`penpot`) | `agent-native-design` (`create-journey-canvas`) |
| UI bileşen sistemi & kod-hazır sayfa | **Subframe MCP** (`subframe_subframe`) | `sleek-design-mobile-apps`, `design-md` |
| Çok ekranlı akış & varyant sunumu | **Agent-Native Design MCP** (`agent-native-design`) | `stitch_StitchMCP` (mevcut kurulu eklenti) |
| Token spesifikasyonu & sistem standardı | **`design-md` skill** + `designmd.me` + `m3.material.io` | `material.angular.dev` (Android/Angular referans) |
| Etkileşimli web & prototip yayını | **`framer` skill** + **Netlify MCP** (`netlify_netlify`) | `motion.dev`, `spline.design/tr`, `threejs-master` |
| Sunum, PPTX ve görsel varlık paketi | **Designkit MCP** (`designkit_designkit`) | `hyperframes*`, `remotion-to-hyperframes`, `minimax-mcp` |

## 2. `design-master` Düşünce Yapısı (Zorunlu Filtre)
1. **Sektör-Bağımsız Zanaat + Müşteri İzolasyonu:** Her proje kendi dizininde ve kendi görsel dilinde yaşar; bir projenin paleti başka projeye sızmaz.
2. **4 Katmanlı Estetik Tercüme:** İlham sitelerinden (`dribbble.com`, `collectui.com`, `bestsaaswebdesigns.com`, `saasframe.io` vb.) **yüzey/görsel kopyalanmaz**; önce kompozisyon, ritim, kontrast/tipografi ve etkileşim ilkesi ölçülür ve soyutlanır.
3. **6 Katmanlı Kolektif Tasarım Sinir Ağı (CDNM):**
   - `L1_DISCOVERY`: Referans toplama, marka keşfi, bilgi mimarisi (`collectui`, `dribbble`, `saasframe`, `bestsaaswebdesigns`, `gethumandesign`).
   - `L2_TOKENS_SYSTEM`: `DESIGN.md`, Material 3, tema tokenları ve bileşen kütüphaneleri (`designmd.me`, `m3.material.io`, `material.angular.dev`, `subframe`, `penpot`).
   - `L3_LAYOUT_AI_UI`: Çok ekranlı arayüz üretimi ve wireframe (`agent-native-design`, `uxpilot`, `polymet`, `superdesign`, `b12`, `vibrant`, `aiverse`, `setdesign`, `flownato`, `miromiro`, `designerbox`).
   - `L4_MOTION_3D_VECTOR`: Hareket, mikro-etkileşim, 3B/WebGL ve vektör ikon (`motion.dev`, `spline.design/tr`, `threejs.cc`, `svglab.app`, `svgator.com`).
   - `L5_MEDIA_VIDEO_ASSETS`: Görsel, video, ses ve şablon üretimi (`app.envato.com`, `mixkit.co`, `designkit.com`, `ideogram.ai`, `kling.ai`, `magnific.com`, `design.minimax.io`, `remotion.dev`, `hyperframes.studio`, `magiclight.ai`, `motion.so`).
   - `L6_DEPLOY_QA`: Canlı önizleme, dağıtım, performans ve görsel QA (`netlify.com`, Antigravity `browser` ekran görüntüsü + Codex görsel öz-denetim).

## 3. Kalıcı Öğrenim Seti Mimarisi (`.agent/skills/<mastery_pack>/`)
Her paket tam olarak 4 dosya içerir:
1. `01_ui_and_visual_map.json`: Arayüz çapaları, DOM seçicileri (`data-testid`, `aria-label`, XPath) ve Codex `visual_anchors`. Canlı taranmamış sitelerde seçici uydurulmaz; `evidence_status: "pending_live_dom_capture"` ve boş/şema listesi tutulur.
2. `02_api_cli_mcp_bridges.json`: Gerçek MCP araç adları, yerel skill/CLI komutları, keşfedilmiş API uçları ve kanal seviyesi (`level_1_mcp`, `level_1_skill_cli`, `level_1_marketplace_plugin`, `level_2_hybrid_browser_codex`).
3. `03_master_workflows.md`: En kısa ve kararlı iş akışları, toplu işlem kalıpları, klavye kısayolları ve `design-master` kullanım reçeteleri.
4. `04_edge_cases_and_fixes.json`: Bilinen sınırlar, zaman aşımları, kimlik/kota engelleri ve kanıtlanmış çözüm reçeteleri.

## 4. Çoklu Erişim Kanal Önceliği
- **Seviye 1 — Doğrudan Protokol (MCP / CLI / API / Skill):** Veri okuma, toplu üretim, tema tokenı ve deploy işlerini tarayıcıyı yormadan doğrudan protokolden yürüt.
- **Seviye 2 — Hibrit Tarayıcı (Antigravity DOM + Codex Görsel):** Protokolü olmayan sitelerde standart form/buton işlemlerini DOM ajanı, kanvas/sürükle-bırak/estetik ölçümü Codex görsel kontrolüyle yap.
- **Seviye 3 — OS & Masaüstü Kontrolü (Codex):** Yerel dosya transferi, pano, font/SVG/görsel dönüştürme ve yerel derleme/test araçlarını ana akışa bağla.

## 5. Kanıt Etiketleri ve Sürekli Güncelleme
- `verified_mcp_schema`: Bu ortamda kurulu MCP sunucu şemasından doğrudan doğrulandı.
- `verified_local_skill`: Yerel `~/.agents/skill_catalog.json` veya `~/.gemini/config/plugins/` altında doğrulandı.
- `marketplace_available_not_installed`: Katalogda mevcut ancak henüz kurulmamış (ör. `kling-ai`).
- `pending_live_dom_capture`: Web sitesi kataloğa işlendi; canlı tarayıcı DOM/ekran görüntüsü keşfi henüz yapılmadı (uydurma seçici yasak).

## 6. Operasyonel Döngü Rapor Şablonu
Her görev çıktısında 4 aşama raporlanır:
1. `[BİLGİ YÜKLEME VE DURUM ANALİZİ]`
2. `[ORKESTRASYON VE UZMAN YÜRÜTME]`
3. `[ÇOK KATMANLI DOĞRULAMA]`
4. `[ÖĞRENİM SETİ GÜNCELLEMESİ (SELF-TRAINING LOG)]`

Doğrulama aracı: `python3 .agent/skills/validate_mastery_kb.py`
