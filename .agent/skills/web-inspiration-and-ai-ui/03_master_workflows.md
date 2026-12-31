# Web keşfi ve arayüz

## [BİLGİ YÜKLEME VE DURUM ANALİZİ]

Önce proje kökünde zsh ile seçilen aracın kaydını oku. Aşağıdaki ilk adı gerektiğinde ilgili bölümün adıyla değiştir.

```zsh
arac=collectui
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

### [collectui](https://collectui.com/) · Bileşen kalıpları

L1_DISCOVERY · HTTP 200 · svelte, svg_heavy, cloudflare · level_2_hybrid_browser_codex

Form görevi → alan gruplama notu. Sayısal kota ölçülmedi. Hesapta işlem bedelini doğrula.

Kanal bilgisi — Web erişimi. API/CLI/MCP doğrulanmadı.

Üç form seç. Zorunlu alanları görev sırasına diz ve kendi verinle tek sütun çiz.

**Kabul ölçütü** — Etiket ile alan mesafesi gruplar arası boşluktan küçük olmalı.

### [dribbble](https://dribbble.com/) · Görsel hiyerarşi araştırması

L1_DISCOVERY · HTTP 202 · yığın belirlenemedi · level_2_hybrid_browser_codex

İzinli görsel → oran eskizi. Sayısal kota ölçülmedi. Hesapta işlem bedelini doğrula.

Kanal bilgisi — Web erişimi. API/CLI/MCP doğrulanmadı.

202 yanıtında içerik varsayma. Erişilebilir örnekte başlık ve gövde oranını ölç. Başka bir yazı ailesiyle yeniden kur.

**Kabul ölçütü** — Küçük önizlemede ilk okunan metni işaretle.

### [bestsaaswebdesigns](https://bestsaaswebdesigns.com/) · SaaS sayfa bölümleri

L1_DISCOVERY · HTTP 200 · nextjs, tailwind, svg_heavy, cloudflare · level_2_hybrid_browser_codex

Ürün vaadi → bölüm planı. Sayısal kota ölçülmedi. Hesapta işlem bedelini doğrula.

Kanal bilgisi — Kamuya açık bağlantı etiketleri — mcp

İki fiyat sayfasında kanıtın konumunu bul. Kendi ürününde kanıtı ana eyleme yakın yerleştir.

**Kabul ölçütü** — Mobilde aylık ve yıllık birimler fiyatla birlikte kalmalı.

### [saasframe](https://www.saasframe.io/) · SaaS kayıt ve ödeme akışları

L1_DISCOVERY · HTTP 429 · yığın belirlenemedi · level_2_hybrid_browser_codex

Görev → adım haritası. Free erişim sınırlı. Takım koltuğu ayrı fiyatlanır.

Kanal bilgisi — SaaSFrame MCP server (external) + Chrome extension

Katalogdaki biçimler — UI reference captures, Web/Framer reference links.

429 sürerse kayıtlı izinli örneği kullan. Plan seçimi ile ilk başarı arasındaki kararları say. İptal dönüşünü ekle.

**Kabul ölçütü** — Geri dönüşte seçili planı ve toplamı karşılaştır.

### [b12](https://www.b12.io/) · Sohbetle hizmet sitesi taslağı

L3_LAYOUT_AI_UI · HTTP 200 · svg_heavy · level_2_hybrid_browser_codex

Hizmet ve müsaitlik → rezervasyon prototipi. Başlangıç ücretsiz olarak tanıtılıyor. Yayın hakkını kontrol et.

Kanal bilgisi — Web erişimi. API/CLI/MCP doğrulanmadı.

Örnek hizmeti tanımla. Tarih seçimi ile özet arasına düzeltme yolu ekle. Gerçek ödeme bağlamadan dene.

**Kabul ölçütü** — Özette saat dilimi ve seçilen gün eşleşmeli.

### [brilliant-design](https://brilliant.design/) · Ortak vektör kanvası

L1_DISCOVERY · HTTP 200 · svg_heavy · level_2_hybrid_browser_codex

İkon taslağı → düzenlenebilir katmanlar. Sayfa ücretsiz MCP sunucusu tanıtıyor. Üretim kotası belirsiz.

Kanal bilgisi — Kamuya açık bağlantı etiketleri — api, docs, developers, mcp

İnsan ve ajan için ayrı çalışma alanı belirle. Bir simgenin yalnız dış çizgisini değiştir. Katmanları yeniden seç.

**Kabul ölçütü** — İç şekil bağımsız seçilebilmeli.

### [gethumandesign](https://www.gethumandesign.com/tr/) · Kişisel harita ve açıklama akışı

L1_DISCOVERY · HTTP 200 · svg_heavy, cloudflare · level_2_hybrid_browser_codex

Sentetik tarih ve yer → anlatı şeması. Harita ücretsiz olarak tanıtılıyor. Sohbet kotası ayrı.

Kanal bilgisi — Kamuya açık bağlantı etiketleri — mcp, docs

Kişisel veri girmeden giriş, harita ve açıklama sırasını incele. Kendi raporunda alanla açıklama arasında bağlantı kur.

**Kabul ölçütü** — Seçili bölgenin vurgusu ile açıklama başlığı eşleşmeli.

### [ifact](https://ifact.net/) · Çok katılımcılı kanvas

L1_DISCOVERY · HTTP 200 · svg_heavy, cloudflare · level_2_hybrid_browser_codex

Örnek tablo → görsel sunum taslağı. Sayısal kota ölçülmedi. Planı https://ifact.net/en/pricing üzerinden incele.

Kanal bilgisi — Kamuya açık bağlantı etiketleri — docs

Tabloyu ve çizimi ayrı bölgelere ayır. Tek satır değiştirip sunuma yansıyan değeri izle.

**Kabul ölçütü** — Yakınlaştırınca hücre etiketi ile çizim üst üste binmemeli.

### [regards-design](https://www.regards.design/) · Görünüme göre bölüm arama

L1_DISCOVERY · HTTP 200 · svelte, threejs_webgl, svg_heavy · level_2_hybrid_browser_codex

Görsel ölçüt → karşılaştırma notu. Sayısal kota ölçülmedi. Planı https://www.regards.design/pricing üzerinden incele.

Kanal bilgisi — Web erişimi. API/CLI/MCP doğrulanmadı.

Benzer yoğunlukta iki açılış bölümü bul. Görsel genişliği sabitken satır uzunluğunu değiştir.

**Kabul ölçütü** — Son satırdaki tek kelimeyi ve başlığın görseli örtmesini kontrol et.

### [wonder-design](https://wonder.design/) · Ajanla etkileşimli prototip

L3_LAYOUT_AI_UI · HTTP 200 · nextjs, canvas, svg_heavy · level_2_hybrid_browser_codex

Kullanıcı görevi → iki gezilebilir varyant. Sayısal kota ölçülmedi. Planı https://wonder.design/pricing üzerinden incele.

Kanal bilgisi — Kamuya açık bağlantı etiketleri — docs, mcp

Aynı içerikle liste ve kart düzeni oluştur. Ayrıntıya erişim adımlarını karşılaştır.

**Kabul ölçütü** — Geri eylemi iki varyantta da aynı bağlama dönmeli.

### [better-design](https://better-design.com/) · Ajan için tasarım kaynakları

L1_DISCOVERY · HTTP 200 · nextjs, react, svg_heavy, cloudflare · level_2_hybrid_browser_codex

Bileşen tarifi → yerel stil kuralları. Sayısal kota ölçülmedi. Planı https://better-design.com/pricing üzerinden incele.

Kanal bilgisi — Kamuya açık bağlantı etiketleri — mcp

Şablondan yalnız aralık ölçeğini çıkar. Aynı ölçekle kendi filtre grubunu kur.

**Kabul ölçütü** — Etkin filtre ile temizleme eyleminin ağırlığını kıyasla.

### [nyainteriors](https://nyainteriors.com/) · İç mimari proje onay akışı

L1_DISCOVERY · HTTP 200 · nextjs, svg_heavy · level_2_hybrid_browser_codex

Örnek malzeme → seçim ve onay tablosu. Sayısal kota ölçülmedi. Planı https://nyainteriors.com/pricing üzerinden incele.

Kanal bilgisi — Kamuya açık bağlantı etiketleri — developers

Malzeme örneğini teklif satırına bağla. Revizyon ve kabul durumlarını ayrı göster.

**Kabul ölçütü** — Doku üzerinde miktar ve onay etiketi kaybolmamalı.

### [superdesign](https://superdesign.dev/) · IDE içinde HTML prototipi

L3_LAYOUT_AI_UI · HTTP 200 · yığın belirlenemedi · level_2_hybrid_browser_codex

Ekran tanımı → HTML ZIP ve Tailwind parçaları. Freemium. Yoğun üretim bağlı IDE model kotasına da bağlı.

Kanal bilgisi — CLI (@superdesign/cli) + IDE agent skill

Katalogdaki biçimler — Multi-page HTML ZIP, Copyable HTML/Tailwind snippets.

@superdesign/cli kurulumunu denetle. İki sayfa üret. ZIP içindeki göreli yolları yerelde açıp tek kartı ayır.

**Kabul ölçütü** — İkinci sayfada ortak gezinme ve font yüklemesini doğrula.

### [vibrant-design](https://vibrant.design/) · Pano ve uygulama notları

L3_LAYOUT_AI_UI · HTTP 200 · svg_heavy, cloudflare · level_2_hybrid_browser_codex

Bölüm seçkisi → uygulama notu. Sayısal kota ölçülmedi. Hesapta işlem bedelini doğrula.

Kanal bilgisi — Web erişimi. API/CLI/MCP doğrulanmadı.

Örnekleri vurgu alanına göre sırala. Tek vurgu kuralını marka renkleriyle dene.

**Kabul ölçütü** — Birincil eylem dışında eş ağırlıklı vurgu sayısını ölç.

### [aiverse-design](https://aiverse.design/) · Yapay zekâ etkileşim kalıpları

L1_DISCOVERY · HTTP 200 · nextjs, canvas, svg_heavy · level_2_hybrid_browser_codex

Uzun süren istek → durum diyagramı. Sayısal kota ölçülmedi. Planı https://aiverse.design/pricing üzerinden incele.

Kanal bilgisi — Kamuya açık bağlantı etiketleri — mcp

Bekleme, kısmi çıktı, iptal ve yeniden denemeyi çiz. İptalden sonra yeni istek başlat.

**Kabul ölçütü** — Önceki yanıt yeni isteğin alanına yazılmamalı.

### [setdesign](https://setdesign.app/) · Vitrin düzeni araştırması

L3_LAYOUT_AI_UI · HTTP 200 · threejs_webgl, canvas, svg_heavy, cloudflare · level_2_hybrid_browser_codex

Ürün listesi → yerel vitrin eskizi. Sayısal kota ölçülmedi. Hesapta işlem bedelini doğrula.

Kanal bilgisi — Web erişimi. API/CLI/MCP doğrulanmadı.

Katalog rolünü hipotez olarak al. Ürün işlevini canlıda teyit etmeden otomasyon kurma. Öne çıkan ürün ile ayrıntı arasını çiz.

**Kabul ölçütü** — İlk kart ile ayrıntıdaki ürün adı aynı olmalı.

### [flownato](https://www.flownato.com/) · Mobil ekran zincirleri

L3_LAYOUT_AI_UI · HTTP 200 · canvas, svg_heavy, cloudflare · level_2_hybrid_browser_codex

Kayıt görevi → karar ağacı. Ücretsiz başlangıç bilgisi var. Tam akış erişimini denetle.

Kanal bilgisi — Kamuya açık bağlantı etiketleri — api, mcp

İlk açılıştan izne kadar geçişleri sırala. İzin reddi için ikinci yol çiz.

**Kabul ölçütü** — Reddetme sonrasında ana göreve dönüş görünmeli.

### [ui8-forge](https://ui8.ai/forge/) · Ajanla bileşen geliştirme

L3_LAYOUT_AI_UI · HTTP 200 · react, threejs_webgl, svg_heavy, cloudflare · level_2_hybrid_browser_codex

Özellik listesi → bileşen taslağı. Sayısal kota ölçülmedi. Planı https://ui8.ai/forge/pricing üzerinden incele.

Kanal bilgisi — Kamuya açık bağlantı etiketleri — docs

Tek kartta zorunlu ve isteğe bağlı alanları ayır. Başlıksız ve uzun başlıklı örnekleri dene.

**Kabul ölçütü** — Eksik görselde işlem satırı hizasını korumalı.

### [appdesigns-click](https://appdesigns.click/) · Mağaza ekran görselleri

L1_DISCOVERY · HTTP 200 · nextjs, svg_heavy · level_2_hybrid_browser_codex

Mobil görüntü ve başlık → mağaza görsel dizisi. Meta açıklama sınırsız, filigransız ücretsiz ihracı bildiriyor. Hesapta sınanmadı.

Kanal bilgisi — Web erişimi. API/CLI/MCP doğrulanmadı.

İki cihaz oranına aynı ekranı yerleştir. İlk karede tek faydayı anlat. Önizlemeyi küçük boyutta aç.

**Kabul ölçütü** — Çerçeve köşeleri ve durum çubuğu başlığı kesmemeli.

### [tapnow-ai](https://app.tapnow.ai/) · Çoklu ortam kanvası

L3_LAYOUT_AI_UI · HTTP 200 · canvas, svg_heavy · level_2_hybrid_browser_codex

Sahne tanımı → görsel ve video denemesi. Sayısal kota ölçülmedi. Planı https://app.tapnow.ai/pricing üzerinden incele.

Kanal bilgisi — Kamuya açık bağlantı etiketleri — mcp, docs

Tek ana kare seç. Aynı kadrajı kısa harekete taşı ve giriş karesini sabitle.

**Kabul ölçütü** — İlk hareket anında nesne konumu değişmemeli.

### [designobo](https://designobo.com/) · Mac üzerinde yerel kanvas

L3_LAYOUT_AI_UI · HTTP 200 · svg_heavy, cloudflare · level_2_hybrid_browser_codex

Yerel çizim → düzenlenebilir ekran. Kişisel kullanım ücretsiz olarak tanıtılıyor. Ticari kapsamı doğrula.

Kanal bilgisi — Web erişimi. API/CLI/MCP doğrulanmadı.

Bir çalışma kopyasında katmanları adlandır. Yeniden açıp bir metni değiştir.

**Kabul ölçütü** — Yazı tipi ikamesi ve taşan satırları incele.

### [miromiro](https://miromiro.app/) · Yetkili sayfadan kod çıkarma

L3_LAYOUT_AI_UI · HTTP 200 · nuxt, vue, tailwind, svg_heavy · level_2_hybrid_browser_codex

Kendi URL’n → Tailwind, React veya Vue örneği. Sayısal kota ölçülmedi. Hesapta işlem bedelini doğrula.

Kanal bilgisi — Kamuya açık bağlantı etiketleri — mcp, docs

Tek bölümü incele. Özel verileri çıkar. Üretilen bileşeni yalıtılmış önizlemede iki genişlikte çalıştır.

**Kabul ölçütü** — Hesaplanan satır yüksekliği ve kırılma noktalarını kıyasla.

### [polymet](https://polymet.ai/) · Ürün ekranından React üretimi

L3_LAYOUT_AI_UI · HTTP 429 · yığın belirlenemedi · level_2_hybrid_browser_codex

İstem veya ekran → React/Tailwind ZIP. Katalogda Free 300–500 kredi/ay ve Pro 1.000 kredi. ZIP ve GitHub hakkını tekrar doğrula.

Kanal bilgisi — Polymet MCP server (external)

Katalogdaki biçimler — React + Tailwind ZIP, GitHub Export & Sync.

429 kalkınca tek kartı üret. ZIP’i yerelde incele. GitHub eşitlemesini ayrı yetkiye bırak.

**Kabul ölçütü** — Kartın boş veri ve ağ hatası durumlarını karşılaştır.

### [iart-ai](https://app.iart.ai/create) · Hareketli grafik denemesi

L3_LAYOUT_AI_UI · HTTP 200 · nextjs, svg_heavy · level_2_hybrid_browser_codex

Başlık ve sahne → hareket eskizi. Sayısal kota ölçülmedi. Hesapta işlem bedelini doğrula.

Kanal bilgisi — Web erişimi. API/CLI/MCP doğrulanmadı.

Başlık girişini görüntü sabitlendikten sonra başlat. İki süreyi sessiz kıyasla.

**Kabul ölçütü** — Yazı okunmadan çıkış hareketi başlamamalı.

### [uxpilot](https://uxpilot.ai/) · Wireframe ve öngörülen dikkat haritası

L3_LAYOUT_AI_UI · HTTP 200 · nextjs, tailwind, threejs_webgl, svg_heavy · level_2_hybrid_browser_codex

Görev metni → HTML/CSS ve akış. Günlük ücretsiz kredide dışa aktarım kısıtlı.

Kanal bilgisi — UX Pilot MCP server (external: start_design_agent)

Katalogdaki biçimler — HTML/CSS code handoff, Webflow mapping.

Harici MCP erişimi varsa start_design_agent ile tek görev çiz. Isı haritasındaki varsayımı klavye testiyle karşılaştır. HTML/CSS çıktısını aç.

**Kabul ölçütü** — Odak sırası görsel sırayla uyuşmalı. Isı haritası kullanıcı testi sayılmaz.

### [designerbox](https://designerbox.ai/) · Ürün fotoğrafı ve reklam uyarlama

L3_LAYOUT_AI_UI · HTTP 200 · svg_heavy · level_2_hybrid_browser_codex

Ürün görseli ve marka seti → reklam varyantları. Sayısal kota ölçülmedi. Hesapta işlem bedelini doğrula.

Kanal bilgisi — Kamuya açık bağlantı etiketleri — developers, mcp, docs

Aynı ürünle kare ve dikey kompozisyon dene. Marka alanını sabit tut ve yalnız arka planı değiştir.

**Kabul ölçütü** — Etiket harfleri ile ürün kenarlarını asılla karşılaştır.

## [ÇOK KATMANLI DOĞRULAMA]

### design-master · Dört katmanlı Estetik Tercüme

1. **Gözlem** — Boşluk ritmini, başlık oranını ve ilk üç görsel durağı ölç.
2. **Yapısal karar** — Hangi kontrastın bir sonraki eylemi açıkladığını bul.
3. **Soyutlama** — Tek karar için tek baskın eylem yeterli olmalı.
4. **Özgün uygulama** — Referansın metin, palet ve görsellerini taşımadan kendi uzun içeriğinle dene.

## [ÖĞRENİM SETİ GÜNCELLEMESİ (SELF-TRAINING LOG)]

Bu pakette 26 URL kaydı işlendi. Yeniden ölçümde tarih ve sürümle birlikte collectui için şu kontrolün sonucunu kaydet — Etiket ile alan mesafesi gruplar arası boşluktan küçük olmalı. HTTP değişimini 01’e, yöntem ve plan değişimini 02’ye, sınanmış akışı 03’e, engel ve yeniden deneme sonucunu 04’e işle. Oturum değerlerini saklama.

<!-- OFFICIAL_DOCS_SYNC_2026_12_31 -->
## Resmi Doküman Havuzu (`llms.txt` / `/docs` / `context7`)

| Araç | Resmi `llms.txt` | Doğrulanan Doküman | Context7 Kütüphane | CLI / Komut Örnekleri |
|---|---|---|---|---|
| `collectui` | yok | yok | yok | yok |
| `dribbble` | yok | yok | yok | yok |
| `bestsaaswebdesigns` | https://bestsaaswebdesigns.com/llms.txt | https://pilotfox.app/api/s.js | yok | `claude mcp add --transport`, `codex mcp add bestsaaswebdesigns` |
| `saasframe` | https://www.saasframe.io/llms.txt | yok | yok | yok |
| `b12` | https://www.b12.io/llms.txt | https://www.b12.io/client-intake-forms | yok | yok |
| `brilliant-design` | https://brilliant.design/llms.txt | https://brilliant.design/docs/editor/vectors | yok | `claude mcp add --scope`, `claude mcp add --transport` |
| `gethumandesign` | https://www.gethumandesign.com/llms.txt | https://www.gethumandesign.com/tr/docs/ | yok | `claude mcp add --transport`, `codex mcp add gethumandesign` |
| `ifact` | https://ifact.net/llms.txt | https://ifact.net/en/docs | yok | yok |
| `regards-design` | https://www.regards.design/llms.txt | https://www.regards.design/docs | yok | yok |
| `wonder-design` | https://wonder.design/llms.txt | https://wonder.design/docs/wonder-mcp | yok | `claude mcp add --transport`, `codex mcp add wonder` |
| `better-design` | https://better-design.com/llms.txt | https://better-design.com/mcp/install/claude | yok | `claude mcp add --scope`, `claude mcp add --transport` |
| `nyainteriors` | https://nyainteriors.com/llms.txt | https://nyainteriors.com/developers | yok | yok |
| `superdesign` | https://superdesign.dev/llms.txt | https://superdesign.dev/docs | yok | yok |
| `vibrant-design` | https://vibrant.design/llms.txt | https://vibrant.design/sections/docs | yok | yok |
| `aiverse-design` | https://aiverse.design/llms.txt | https://aiverse.design/mcp | yok | yok |
| `setdesign` | yok | https://setdesign.app/docs | yok | yok |
| `flownato` | https://www.flownato.com/llms.txt | https://www.flownato.com/mcp | yok | yok |
| `ui8-forge` | https://ui8.ai/llms.txt | https://ui8.ai/forge/docs | yok | `claude mcp add --transport` |
| `appdesigns-click` | https://appdesigns.click/llms.txt | yok | yok | yok |
| `tapnow-ai` | https://app.tapnow.ai/llms.txt | https://docs.tapnow.ai/en/docs | yok | `claude mcp add --transport` |
| `designobo` | yok | yok | yok | yok |
| `miromiro` | https://miromiro.app/llms.txt | https://miromiro.app/api/docs/introduction | yok | `claude mcp add --transport`, `npx miromiro-mcp` |
| `polymet` | yok | yok | yok | yok |
| `iart-ai` | yok | yok | yok | yok |
| `uxpilot` | https://uxpilot.ai/llms.txt | https://uxpilot.ai/mcp | yok | `claude mcp add --transport`, `npx mcp-remote.` |
| `designerbox` | https://designerbox.ai/llms.txt | https://designerbox.ai/mcp/docs | yok | yok |
