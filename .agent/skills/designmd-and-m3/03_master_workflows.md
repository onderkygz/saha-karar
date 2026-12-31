# Tasarım sistemi

## [BİLGİ YÜKLEME VE DURUM ANALİZİ]

Önce proje kökünde zsh ile seçilen aracın kaydını oku. Aşağıdaki ilk adı gerektiğinde ilgili bölümün adıyla değiştir.

```zsh
arac=designmd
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

### [designmd](https://designmd.me/) · Kaynak sayfadan tasarım sözlüğü çıkarma

L2_TOKENS_SYSTEM · HTTP 200 · nextjs, svg_heavy · level_1_skill_cli

İzinli URL → DESIGN.md. URL çözümleme ve yeniden üretim hakkını kontrol et.

Kanal bilgisi — design-md

Başlık, kart ve formdan ölçü al. design-md ile aynı değeri paylaşan fakat farklı anlam taşıyan renkleri rol bazında ayır. Bir kartı yalnız sözlükle yeniden kur.

**Kabul ölçütü** — Kartın kenar boşluğu ve etiket kontrastını kaynak ölçülerle karşılaştır.

### [sleek-design](https://sleek.design/) · Mobil ekran ailesi tasarlama

L3_LAYOUT_AI_UI · HTTP 200 · nextjs, tailwind, canvas, svg_heavy · level_1_skill_cli

Platform ve görev tarifi → React veya HTML. Ücretsiz başlangıç açıklaması mevcut. Kod ihracı hakkını ayrıca doğrula.

Kanal bilgisi — sleek-design-mobile-apps

Önce listeyi üret. Aynı tokenlarla ayrıntı ve boş durum ekle. React veya HTML çıktısını telefon genişliğinde aç.

**Kabul ölçütü** — Alt eylemin klavyeyle örtüşmesini ve geri dönüşte liste konumunu sına.

### [framer](https://www.framer.com/) · Etkileşimli site ve CMS önizlemesi

L3_LAYOUT_AI_UI · HTTP 200 · framer, threejs_webgl · level_1_mcp

Proje kimliği ve session handle → önizleme, analitik dışa aktarımı. Free çalışma alanı, admin rolü ve create_project izni kaydedildi. Yayın ve analitik haklarını ayrıca kontrol et.

Kanal bilgisi — framer_framer

list_workspaces ve list_projects ile hedefi bul. open_project ile oturum al. read_docs çağrısına proje session handle değerini ver. read_only_exec ile katmanları incele. Yetkili tek değişikliği exec ile uygula. open_preview sonrası izin varsa export_analytics işini get_export_status ile izle.

**Kabul ölçütü** — CMS’de en uzun başlığın mobil kırılımını ve önizlemedeki bağlantı hedefini doğrula.

### [material-3](https://m3.material.io/) · Anlamsal renk ve durum rolleri

L2_TOKENS_SYSTEM · HTTP 200 · angular · level_2_hybrid_browser_codex

Marka paleti → yerel rol tablosu. Başvuru sayfası için üretim kredisi ölçülmedi.

Kanal bilgisi — Web erişimi. API/CLI/MCP doğrulanmadı.

Birincil yüzey, üzerindeki yazı ve hata rollerini eşle. Açık ve koyu temada aynı formu çiz.

**Kabul ölçütü** — Hata metni ve odak çizgisi renksiz görünümde de ayrışmalı.

### [material-angular](https://material.angular.dev/) · Angular bileşen davranışı

L2_TOKENS_SYSTEM · HTTP 200 · angular · level_2_hybrid_browser_codex

Angular sürümü ve rol tablosu → yerel tema örneği. Doküman erişimi uygulama bağımlılıklarının lisansını belirlemez.

Kanal bilgisi — Web erişimi. API/CLI/MCP doğrulanmadı.

Kurulu sürümle uyumlu form alanını seç. Hata, ipucu ve devre dışı durumlarını ayrı bağla. Klavyeyle sırayla dolaş.

**Kabul ölçütü** — Etiket yükseldiğinde ipucuyla çakışmayı ve hata anonsunu denetle.

### [unlayer](https://unlayer.com/) · Gömülü görsel içerik editörü

L2_TOKENS_SYSTEM · HTTP 200 · nextjs, svg_heavy · level_2_hybrid_browser_codex

Şablon ve içerik blokları → editör taslağı ve izinli API çıktısı. Gömme ve export API planlarını ayrı denetle.

Kanal bilgisi — Kamuya açık bağlantı etiketleri — docs

İki sütunlu tek örnek hazırla. Taslağı yeniden yükle ve dışa aktarım API’sinin desteklediği biçimi doğrula.

**Kabul ölçütü** — Dar görünümde sütun sırası ve bağlantı metni korunmalı.

## [ÇOK KATMANLI DOĞRULAMA]

### design-master · Dört katmanlı Estetik Tercüme

1. **Gözlem** — Başlık ölçeği, yüzey kontrastı ve durum renklerini çıkar.
2. **Yapısal karar** — Hangi rolün etkileşimi belirginleştirdiğini çöz.
3. **Soyutlama** — Aynı anlam platformlar arasında aynı görsel ağırlığı taşımalı.
4. **Özgün uygulama** — Kendi rol tablonu mobil ve web örneğine bağla.

## [ÖĞRENİM SETİ GÜNCELLEMESİ (SELF-TRAINING LOG)]

Bu pakette 6 URL kaydı işlendi. Yeniden ölçümde tarih ve sürümle birlikte designmd için şu kontrolün sonucunu kaydet — Kartın kenar boşluğu ve etiket kontrastını kaynak ölçülerle karşılaştır. HTTP değişimini 01’e, yöntem ve plan değişimini 02’ye, sınanmış akışı 03’e, engel ve yeniden deneme sonucunu 04’e işle. Oturum değerlerini saklama.

<!-- OFFICIAL_DOCS_SYNC_2026_12_31 -->
## Resmi Doküman Havuzu (`llms.txt` / `/docs` / `context7`)

| Araç | Resmi `llms.txt` | Doğrulanan Doküman | Context7 Kütüphane | CLI / Komut Örnekleri |
|---|---|---|---|---|
| `designmd` | https://designmd.me/llms.txt | yok | yok | `npm install -g`, `npx skills` |
| `sleek-design` | https://sleek.design/llms.txt | yok | yok | `npx skills` |
| `framer` | https://www.framer.com/llms.txt | https://www.framer.com/docs | `/websites/framer_developers` (2874 snippet) | yok |
| `material-3` | yok | https://m3.material.io/docs | yok | yok |
| `material-angular` | yok | https://material.angular.dev/docs | `/websites/material_angular_dev` (5136 snippet) | yok |
| `unlayer` | https://unlayer.com/llms.txt | https://docs.unlayer.com/ | yok | `npm install @hyper-elements/react`, `npx skills` |

### Resmi Framer Developers & Material Angular Özetleri (`context7`)
- **Framer (`/websites/framer_developers`, 2.874 snippet):** Nodes API, Plugins API ve Server API (`/websites/framer_developers_server-api-reference`).
- **Angular Material M3 (`/websites/material_angular_dev`, 5.136 snippet):** `@include mat.theme((color, typography, density))` ve `--mat-sys-*` CSS belirteçleri (`primary`, `surface`, `error`, `display-*`, `body-*`, `label-*`).
