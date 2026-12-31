# Vektör ve bileşen

## [BİLGİ YÜKLEME VE DURUM ANALİZİ]

Önce proje kökünde zsh ile seçilen aracın kaydını oku. Aşağıdaki ilk adı gerektiğinde ilgili bölümün adıyla değiştir.

```zsh
arac=penpot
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

### [penpot](https://penpot.app/) · Vektör bileşen ve token yönetimi

L2_TOKENS_SYSTEM · HTTP 200 · nextjs, tailwind, svg_heavy, cloudflare · level_1_mcp

Bağlı proje, şekil kimliği → SVG. Proje erişimini ve dışa aktarım hakkını denetle.

Kanal bilgisi — penpot

Penpot MCP Plugin ile doğru projeyi bağlat. high_level_overview ile sayfayı, penpot_api_info ile şekil şemasını oku. execute_code dönüşünü ikinci kez loglama. Kaynağın dolgu, font ve konturuna katı sadakatle tek şekli export_shape üzerinden çıkar. Raster gerekirse import_image öncesi ölçü al.

**Kabul ölçütü** — SVG viewBox sınırında dış konturu ve 16 px ölçekte iç boşluğu iki zeminde karşılaştır.

## [ÇOK KATMANLI DOĞRULAMA]

### design-master · Dört katmanlı Estetik Tercüme

1. **Gözlem** — İkonun çizgi kalınlığını, dolgu oranını ve iç boşluğunu ölç.
2. **Yapısal karar** — Küçük ölçekte hangi boşluğun simgeyi tanıttığını belirle.
3. **Soyutlama** — Siluet, ayrıntı kaybolduğunda da işlevi anlatmalı.
4. **Özgün uygulama** — Markanın kendi geometrisini kullan ve onaylı bileşenin stilini aynen koru.

## [ÖĞRENİM SETİ GÜNCELLEMESİ (SELF-TRAINING LOG)]

Bu pakette 1 URL kaydı işlendi. Yeniden ölçümde tarih ve sürümle birlikte penpot için şu kontrolün sonucunu kaydet — SVG viewBox sınırında dış konturu ve 16 px ölçekte iç boşluğu iki zeminde karşılaştır. HTTP değişimini 01’e, yöntem ve plan değişimini 02’ye, sınanmış akışı 03’e, engel ve yeniden deneme sonucunu 04’e işle. Oturum değerlerini saklama.

<!-- OFFICIAL_DOCS_SYNC_2026_12_31 -->
## Resmi Doküman Havuzu (`llms.txt` / `/docs` / `context7`)

| Araç | Resmi `llms.txt` | Doğrulanan Doküman | Context7 Kütüphane | CLI / Komut Örnekleri |
|---|---|---|---|---|
| `penpot` | https://penpot.app/llms.txt | https://penpot.app/ai/mcp-server | `/penpot/penpot-mcp` (495 snippet) | yok |

### Resmi Penpot Global Arayüz Metodları (`penpot_api_info(Penpot)`)
- **Şekil ve SVG üretimi:** `createRectangle()`, `createBoard()`, `createEllipse()`, `createPath()`, `createBoolean(type, shapes)`, `createText(text)`, `createShapeFromSvg(svgString)`, `createShapeFromSvgWithImages(svgString)`.
- **Kod ve stil dışa aktarım:** `generateMarkup(shapes, { type: "html" | "svg" })`, `generateStyle(shapes, { type: "css", withPrelude, includeChildren })`, `generateFontFaces(shapes)`.
- **Düzen ve hizalama:** `alignHorizontal`, `alignVertical`, `distributeHorizontal`, `distributeVertical`, `flatten(shapes)`.
- **Context7 referansları:** `/penpot/penpot-mcp` (495 snippet) ve `/penpot/penpot-export` (263 snippet).
