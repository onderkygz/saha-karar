# Medya ve video

## [BİLGİ YÜKLEME VE DURUM ANALİZİ]

Önce proje kökünde zsh ile seçilen aracın kaydını oku. Aşağıdaki ilk adı gerektiğinde ilgili bölümün adıyla değiştir.

```zsh
arac=envato
python3 -B - "$arac" <<'PY'
import json, sys
from pathlib import Path
tools = json.loads(Path('.agent/skills/TOOL_CATALOG_MATRIX.json').read_text())['tools']
print(json.dumps(next(t for t in tools if t['slug'] == sys.argv[1]), ensure_ascii=False, indent=2))
PY
```

31 Aralık 2026 matrisindeki HTTP izi genel sayfaya aittir. Hesap erişimini, güncel fiyatı ve işlem yetkisini ayrıca doğrula. 01’deki çapalar önerilen kontrollerdir. 02’deki bağlantılar kurulu entegrasyon kanıtı sayılmaz. Biçimi doğrulanmamış çıktılar yerel çalışma hedefidir.

## [ORKESTRASYON VE UZMAN YÜRÜTME]

CDNM sırası keşif → token → yerleşim → hareket → medya → teslim kontrolü. Yalnız girdisi gereken katmanı kullan. Tek örnek kabul edilince aynı ayarlarla sırayla ilerle.

invideo_invideo stüdyosunu teslim biçimine göre seç. Edit (@iv/edit) zaman çizelgesini Premiere, FCP veya DaVinci için hazırlar. Design (@iv/design) PSD, AI, IDML, SVG veya Lottie girdisinden PDF, MP4 veya ZIP çıkarır. Motion (@iv/motion) kinetik yazı için MP4 veya PNG üretir. TypeScript SDK ve GLSL shader ile tek kareyi sına. AI üretimi öncesinde `dry_run: true` ile fiyat al. İzinli export ücretsiz olarak kaydedildi. Son yazan kazandığı için düzenlemeleri sırala.

### [envato](https://app.envato.com/) · Stok ve şablon seçimi

L5_MEDIA_VIDEO_ASSETS · HTTP 200 · react, svg_heavy, cloudflare · level_2_hybrid_browser_codex

Çekim listesi → lisanslı klip seçkisi. Varlık ve proje kullanım hakkını ayrı doğrula.

Kanal bilgisi — Web erişimi. API/CLI/MCP doğrulanmadı.

Süre ve yönle daralt. Lisans kaydını proje ile eşle. Önce tek klibi kurguya yerleştir.

**Kabul ölçütü** — Dikey kırpımda özne güvenli alanda kalmalı.

### [mixkit](https://mixkit.co/) · Stok görüntü ve kurgu şablonu

L5_MEDIA_VIDEO_ASSETS · HTTP 200 · svg_heavy, cloudflare · level_2_hybrid_browser_codex

Kurgu boşluğu → kısa stok plan. Ücretsiz seçkide öğe lisansını kontrol et.

Kanal bilgisi — Web erişimi. API/CLI/MCP doğrulanmadı.

Eksik süreyi kare olarak ölç. Uygun lisanslı planı kesim payıyla seç ve zaman çizelgesinde dene.

**Kabul ölçütü** — Kesim öncesi ve sonrası hareket yönünü karşılaştır.

### [designelier](https://designelier.com/#top) · Uyumlu ikon ailesi

L5_MEDIA_VIDEO_ASSETS · HTTP 200 · nextjs, cloudflare · level_2_hybrid_browser_codex

Sembol listesi → saydam ikon seti. Sayısal kota ölçülmedi. Hesapta işlem bedelini doğrula.

Kanal bilgisi — Kamuya açık bağlantı etiketleri — mcp, docs, api

Bir temel simgeyle ışık ve çizgi yönünü sabitle. İki kardeş simge üret.

**Kabul ölçütü** — Dama zemininde beyaz saçakları ve optik merkezi denetle.

### [ideogram](https://ideogram.ai/) · Yazılı afiş üretimi

L5_MEDIA_VIDEO_ASSETS · HTTP 200 · tailwind, canvas, svg_heavy, cloudflare · level_2_hybrid_browser_codex

Kesin başlık ve oran → kapak görseli. Sayısal kota ölçülmedi. Planı https://ideogram.ai/pricing/api/ üzerinden incele.

Kanal bilgisi — Kamuya açık bağlantı etiketleri — mcp, api, cli

Kısa başlığı aynen ver. Tek kompozisyon seç. Hatalı yazıyı ayrı metin katmanında düzelt.

**Kabul ölçütü** — İ, ı, Ş ve Ğ harflerini kaynakla tek tek karşılaştır.

### [textile-designer](https://www.textile-designer.ai/) · Tekrarlı yüzey deseni

L5_MEDIA_VIDEO_ASSETS · HTTP 200 · nextjs, svg_heavy, cloudflare · level_2_hybrid_browser_codex

Motif ve renk sayısı → karo ve renk ayrımı. Sayısal kota ölçülmedi. Planı https://www.textile-designer.ai/pricing üzerinden incele.

Kanal bilgisi — Kamuya açık bağlantı etiketleri — api, docs

Karoyu 3×3 diz. Yatay ve dikey birleşimleri düzelt. Baskı renklerini ayrı incele.

**Kabul ölçütü** — Köşe birleşiminde çizgi veya ton sıçraması olmamalı.

### [minimax-design](https://design.minimax.io/) · Çoklu ortam stüdyosu

L5_MEDIA_VIDEO_ASSETS · HTTP 200 · nextjs, svg_heavy · level_1_skill_cli

Sahne metni → görsel ve anlatım denemesi. Sayısal kota ölçülmedi. Hesapta işlem bedelini doğrula.

Kanal bilgisi — minimax-mcp

Önce bir sahneyi görselleştir. Onaylı anlatım kaydını süreye yerleştir. Yerel dosya aktarım kapsamını denetle.

**Kabul ölçütü** — Vurgulu sözcük ile görsel değişimin zamanını eşleştir.

### [megascenes](https://megascenes.com/) · Çekim başına model karşılaştırma

L5_MEDIA_VIDEO_ASSETS · HTTP 200 · nextjs, svg_heavy · level_2_hybrid_browser_codex

Sabit istem ve süre → örnek çekim. Çekim öncesi gösterilen fiyatı süre ve modelle birlikte kaydet.

Kanal bilgisi — Web erişimi. API/CLI/MCP doğrulanmadı.

Aynı çözünürlükte iki modelin teklifini karşılaştır. Onaylı bütçede tek örnek üret.

**Kabul ölçütü** — Son karede nesne biçimini başlangıçla kıyasla.

### [kling-ai](https://kling.ai/) · Model ve iş akışı seçerek üretim

L5_MEDIA_VIDEO_ASSETS · HTTP 200 · vue, svg_heavy · level_1_mcp

Metin, görsel veya hareket referansı → görsel/video görevi. NORMAL üyelikte ölçülen bakiye 66.0 kredi. Teklif bakiyeyi aşarsa dur. Bakiye kalıcı kota değildir.

Kanal bilgisi — kling-ai_kling-ai

who_am_i ve query_membership_and_credits sonrası skill_catalog içindeki 18 iş akışından amaca uygun olanı seç. 7 kategoriyi 02’den denetle. image_to_video için kling-video-v4_0, draft_to_final_video için kling-video-v4_5_preview, text_to_image için kling-image-v4_0 eşleşmesini yeniden doğrula. Gerekirse file_upload ile tek izinli girdi gönder. query_tasks ile aynı işi izle.

**Kabul ölçütü** — İlk, orta ve son karede el, ürün etiketi ve kamera eksenini karşılaştır.

### [auteo](https://auteo.ai/) · Görüntü ve ses kurgusu

L5_MEDIA_VIDEO_ASSETS · HTTP 200 · nextjs, svg_heavy, cloudflare · level_2_hybrid_browser_codex

Klip ve konuşma → kurgu taslağı. Sayısal kota ölçülmedi. Planı https://auteo.ai/pricing üzerinden incele.

Kanal bilgisi — Kamuya açık bağlantı etiketleri — mcp

Konuşma duraklarını işaretle. Görüntü kesimlerini bu işaretlere bağla. Görüntüyü ve sesi ayrı incele.

**Kabul ölçütü** — Kesim sınırında hece kaybı ve siyah kare olmamalı.

### [magnific](https://www.magnific.com/) · Doku ve çözünürlük iyileştirme

L5_MEDIA_VIDEO_ASSETS · HTTP 403 · yığın belirlenemedi · level_1_skill_cli

Kaynak kırpım → PNG/JPG veya 2K/4K video. Günlük ücretsiz sınır ve ücretli API anahtarı koşulunu doğrula.

Kanal bilgisi — REST API (1-3 API keys on paid plans)

Katalogdaki biçimler — PNG/JPG up to 10K-16K (2x-16x), Video 2K/4K.

403 sürerse doğrudan isteği durdur. Yetkili REST yolu varsa küçük bir parçayı 2× dene. Kaynakla karşılaştırmadan büyütme oranını artırma.

**Kabul ölçütü** — Yüzey yazısında eklenen sahte ayrıntı ve keskinlik halesini ara.

### [open-design](https://open-design.ai/) · Yerel tasarım sistemi çıkarımı

L5_MEDIA_VIDEO_ASSETS · HTTP 403 · yığın belirlenemedi · level_2_hybrid_browser_codex

İzinli referans → token, kod veya yerel MP4. Apache 2.0 çekirdek, BYOK model maliyeti ve ölçümlü bulut kullanımı ayrı.

Kanal bilgisi — BYOK multi-model + local-first CLI/app (Apache 2.0 core)

Katalogdaki biçimler — Design tokens, Code artifacts, Local MP4 via HyperFrames.

Cloudflare engelinde doğrulamayı aşma. Yerel kurulum varsa tek karttan token çıkar. HyperFrames ile kısa örnek oluştur.

**Kabul ölçütü** — Karttaki yazı ve çıktı videosunun ilk karesindeki satır kırılımını karşılaştır.

### [unblast](https://unblast.com/) · Mockup ve font seçimi

L5_MEDIA_VIDEO_ASSETS · HTTP 520 · yığın belirlenemedi · level_2_hybrid_browser_codex

Boyut ve lisans filtresi → PSD, AI/EPS veya OTF/TTF. Öğe lisansı geçerli. Kaynak dosyayı yeniden dağıtma.

Kanal bilgisi — None (web download only; check per-asset license)

Katalogdaki biçimler — PSD, AI/EPS, OTF/TTF, UI kits.

520 durumunda izinli yerel dosyayla ilerle. PSD içindeki örnek yüzeyi değiştir. Font kapsamını doğrula.

**Kabul ölçütü** — Perspektif köşeleri ve Türkçe glifleri yakınlaştır.

### [skeudesign](https://www.skeudesign.com/) · Dokunsal ikon üretimi

L5_MEDIA_VIDEO_ASSETS · HTTP 200 · nextjs, svg_heavy · level_2_hybrid_browser_codex

Malzeme ve ışık yönü → ikon taslağı. Seçili indirmeler için ücretsiz hesap bilgisi var. Stüdyo kotasını denetle.

Kanal bilgisi — Web erişimi. API/CLI/MCP doğrulanmadı.

Tek kabartma derinliği belirle. Açık ve koyu zeminde küçük örnek üret.

**Kabul ölçütü** — Gölge yönü tutarlı ve simge 24 px ölçekte seçilebilir olmalı.

### [makemancer](https://makemancer.com/) · Ajan üzerinden medya üretimi

L5_MEDIA_VIDEO_ASSETS · HTTP 200 · nextjs, svg_heavy, cloudflare · level_2_hybrid_browser_codex

İstem ve çıktı türü → görsel veya video. Sayısal kota ölçülmedi. Planı https://makemancer.com/pricing üzerinden incele.

Kanal bilgisi — Kamuya açık bağlantı etiketleri — developers

Eklentinin hedef modelini kontrol et. Önce düşük maliyetli tek varyantı dene. Görev kimliğini sonraki istekten önce kaydet.

**Kabul ölçütü** — Model değişiminde kadraj kaymasını ve renk sıcaklığını karşılaştır.

### [remotion](https://www.remotion.dev/) · React ile programatik video

L5_MEDIA_VIDEO_ASSETS · HTTP 200 · canvas, svg_heavy, cloudflare · level_1_skill_cli

React kompozisyonu ve fps → video. Ekip lisansı ile render altyapısı maliyetini ayır.

Kanal bilgisi — remotion-to-hyperframes

Süreyi kareye çevir. İlk ve son kareyi ayrı render et. remotion-to-hyperframes dönüşümünde zaman tabanını koru.

**Kabul ölçütü** — Son karenin indeksi toplam kare sayısından bir eksik olmalı.

### [magiclight](https://magiclight.ai/tr/) · Uzun anlatı oluşturma

L5_MEDIA_VIDEO_ASSETS · HTTP 200 · nuxt, vue, svg_heavy · level_2_hybrid_browser_codex

Senaryo → sahne dizisi. Tanıtımda 50 dakikaya kadar video belirtiliyor. Ücretsiz süre hakkı doğrulanmadı.

Kanal bilgisi — Web erişimi. API/CLI/MCP doğrulanmadı.

Metni sahnelere ayır. Karakter tarifini sabitle. İlk iki sahneyi deneyip süre toplamını çıkar.

**Kabul ölçütü** — Sahne geçişinde kıyafet ve bakış yönünü karşılaştır.

### [remotionvideo](https://www.remotionvideo.com/) · Sohbetle hareketli grafik

L5_MEDIA_VIDEO_ASSETS · HTTP 200 · tailwind, svg_heavy · level_1_skill_cli

Cümle → düzenlenebilir video taslağı. Sayısal kota ölçülmedi. Planı https://www.remotionvideo.com/pricing üzerinden incele.

Kanal bilgisi — remotion-to-hyperframes

Tek başlıkla başla. Yalnız giriş hızını revize et. Kaynak kod aktarımı varsa yerel dönüşümü değerlendir.

**Kabul ölçütü** — Revizyon sonunda metin ve toplam süreyi ilk sürümle eşleştir.

### [hyperframes](https://hyperframes.studio/) · HTML/CSS video düzeni

L5_MEDIA_VIDEO_ASSETS · HTTP 200 · vue, svg_heavy, cloudflare · level_1_skill_cli

Ham klip ve altyazı → zamanlanmış kompozisyon. Sayısal kota ölçülmedi. Planı https://hyperframes.studio/pricing üzerinden incele.

Kanal bilgisi — hyperframes

Sessiz aralıkları işaretle. Kesimden sonra altyazı zamanlarını yeniden hesapla. Yerel CLI ile kısa önizleme al.

**Kabul ölçütü** — Son sözcük, altyazı ve son kare aynı zaman tabanında bitmeli.

### [motion-so](https://motion.so/agent) · Ajanla video düzenleme

L5_MEDIA_VIDEO_ASSETS · HTTP 200 · nextjs, svg_heavy, cloudflare · level_2_hybrid_browser_codex

Brief ve yetkili çekimler → ürün videosu. Sayısal kota ölçülmedi. Planı https://motion.so/pricing üzerinden incele.

Kanal bilgisi — Kamuya açık bağlantı etiketleri — docs, mcp

Çekimleri fayda, kanıt ve kapanış sırasına koy. Sadece orta planı değiştirip iki sürümü kıyasla.

**Kabul ölçütü** — Kapanış mesajının ekranda okunabildiği süreyi ölç.

## [ÇOK KATMANLI DOĞRULAMA]

### design-master · Dört katmanlı Estetik Tercüme

1. **Gözlem** — Plan sürelerini, yazı oranlarını ve ses girişlerini işaretle.
2. **Yapısal karar** — Kesimin hangi sözü veya nesneyi öne aldığını çöz.
3. **Soyutlama** — Her kesim yeni bilgi taşımalı.
4. **Özgün uygulama** — Kendi çekimin ve anlatımınla sessiz izleme ve görüntüsüz dinleme yap.

## [ÖĞRENİM SETİ GÜNCELLEMESİ (SELF-TRAINING LOG)]

Bu pakette 19 URL kaydı işlendi. Yeniden ölçümde tarih ve sürümle birlikte envato için şu kontrolün sonucunu kaydet — Dikey kırpımda özne güvenli alanda kalmalı. HTTP değişimini 01’e, yöntem ve plan değişimini 02’ye, sınanmış akışı 03’e, engel ve yeniden deneme sonucunu 04’e işle. Oturum değerlerini saklama.

<!-- OFFICIAL_DOCS_SYNC_2026_12_31 -->
## Resmi Doküman Havuzu (`llms.txt` / `/docs` / `context7`)

| Araç | Resmi `llms.txt` | Doğrulanan Doküman | Context7 Kütüphane | CLI / Komut Örnekleri |
|---|---|---|---|---|
| `envato` | yok | https://app.envato.com/assets/McpPromoActions-1IlGk8Gm.js | yok | yok |
| `mixkit` | https://mixkit.co/llms.txt | https://mixkit.co/free-sound-effects/click/ | yok | yok |
| `designelier` | yok | https://app.designelier.com/docs/api | yok | `claude mcp add --help`, `claude mcp add --transport` |
| `ideogram` | https://ideogram.ai/llms.txt | https://ideogram.ai/api-learn/ | yok | yok |
| `textile-designer` | https://www.textile-designer.ai/llms.txt | https://www.textile-designer.ai/docs | yok | yok |
| `minimax-design` | yok | https://platform.minimax.io/docs/guides/models-intro | yok | yok |
| `megascenes` | https://megascenes.com/llms.txt | yok | yok | yok |
| `kling-ai` | https://kling.ai/llms.txt | https://kling.ai/docs/user-policy | yok | yok |
| `auteo` | https://auteo.ai/llms.txt | https://auteo.ai/api/analytics/tracker?v=5 | yok | `claude mcp add --transport` |
| `magnific` | yok | yok | yok | yok |
| `open-design` | yok | yok | yok | yok |
| `unblast` | yok | yok | yok | yok |
| `skeudesign` | https://www.skeudesign.com/llms.txt | https://www.skeudesign.com/docs | yok | yok |
| `makemancer` | https://makemancer.com/llms.txt | https://makemancer.com/developers | yok | `claude mcp add --scope`, `codex mcp add makemancer` |
| `remotion` | https://www.remotion.dev/llms.txt | https://www.remotion.dev/docs/api | `/remotion-dev/remotion` (19528 snippet) | `npx create-video@latest`, `npx remotion` |
| `magiclight` | yok | yok | yok | yok |
| `remotionvideo` | https://www.remotionvideo.com/llms.txt | https://www.remotionvideo.com/docs | yok | yok |
| `hyperframes` | https://hyperframes.studio/llms.txt | https://hyperframes.studio/tools/mcp-server-for-video | yok | `npx skills` |
| `motion-so` | https://motion.so/llms.txt | https://docs.motion.so/guides/mcp | yok | `claude mcp add --transport` |

### Resmi InVideo Yükleme & URL Mimarisi ve Remotion CLI (`invideo:get_help` + `context7`)
- **InVideo yükleme sınırları:** Doğrudan `start_upload` -> `PUT upload_url` -> `add_media` limiti **`5 GB` / `15 dk`**; `5 GB` üstü dosyalarda **`invideo asset upload`**.
- **URL hiyerarşisi:** `workspace -> project -> notebook/page -> #thread -> seq-X.Y` (her retake yeni bir sequence'tır).
- **Stok maliyeti:** `search_library` araması ücretsiz; `add_media` ile stok eklemek iStock lisansı veya kredi harcar.
- **Remotion CLI (`/remotion-dev/remotion`, 19.528 snippet):**
  ```sh
  npx remotion render <entry-point> <composition-id> out/video.mp4 --props=./props.json
  ```
