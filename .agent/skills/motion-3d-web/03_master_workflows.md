# Hareket ve 3B

## [BİLGİ YÜKLEME VE DURUM ANALİZİ]

Önce proje kökünde zsh ile seçilen aracın kaydını oku. Aşağıdaki ilk adı gerektiğinde ilgili bölümün adıyla değiştir.

```zsh
arac=motion-dev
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

### [motion-dev](https://motion.dev/) · JS, React ve Vue hareket kütüphanesi

L4_MOTION_3D_VECTOR · HTTP 200 · react, threejs_webgl, canvas, svg_heavy, cloudflare · level_2_hybrid_browser_codex

Durum geçişi → yerel animasyon kodu. Seçilen modülün kullanım koşulunu kontrol et.

Kanal bilgisi — JavaScript, React ve Vue animasyon API’leri · JavaScript, React ve Vue animasyon API’leri

Açılır panelde giriş ve çıkış sürelerini ayır. Hızlı ikinci tıklamada geçişi tersine çevir. Hareket azaltma tercihinde son durumu doğrudan göster.

**Kabul ölçütü** — Kapanan panelde klavye odağı kalmamalı. İlk ve son karede düzen atlamasını ölç.

### [spline](https://spline.design/tr) · Tarayıcıda etkileşimli 3B ürün sahnesi

L4_MOTION_3D_VECTOR · HTTP 200 · nextjs, threejs_webgl, canvas, svg_heavy · level_1_skill_cli

Model, kamera ve malzeme → GLTF/GLB, USDZ, STL veya platform kodu. Free web çıktısı filigranlı. Hobby aylık 2.000, Pro 3.000 kredi sağlar. API ve webhook için Pro kapsamını kontrol et.

Kanal bilgisi — Spline MCP (external) + Pro API/Webhooks

Katalogdaki biçimler — GLTF, GLB, USDZ, STL, React/Next.js/Swift/Kotlin, PNG/JPG/MP4/WebM. [Resmî kontrol](https://spline.design/pricing)

Tek nesnede pivot ve ölçeği ayarla. Web için GLB, yerel deneyim için React, Swift veya Kotlin yolunu sınayarak seç. Spline MCP harici kanaldır. threejs-master ile yerel yükleme testi yap.

**Kabul ölçütü** — Kamerayı döndür. Silueti, malzeme yansımalarını ve Free filigranının ürünle çakışmasını incele.

### [threejs-cc](https://threejs.cc/en/) · WebGL örneklerinden sahne tekniği araştırma

L4_MOTION_3D_VECTOR · HTTP 200 · threejs_webgl, wasm, svg_heavy, cloudflare · level_1_skill_cli

Örnek davranışı → yerel Three.js denemesi. Örnek ve doku lisanslarını ayrı kontrol et.

Kanal bilgisi — threejs-master

Lisansı kontrol et. threejs-master ile yalnız kamera ve ışığı yeniden kur. Dokuyu sonradan ekleyip kare sürelerini karşılaştır.

**Kabul ölçütü** — Pencere boyutu değişince en boy oranı ve kamera hedefi sabit kalmalı.

### [svglab](https://svglab.app/) · Düzenlenebilir vektör çizimi

L4_MOTION_3D_VECTOR · HTTP 200 · wasm, svg_heavy, cloudflare · level_2_hybrid_browser_codex

Geometri ve renk rolleri → SVG. AI üretimi ve elle düzenleme haklarını ayır.

Kanal bilgisi — Kamuya açık bağlantı etiketleri — mcp, api

Ortak ızgarada iki ikon çiz. Gereksiz dönüşümleri sadeleştir. SVG’yi yeniden içe al.

**Kabul ölçütü** — 16 ve 32 px boyutta iç deliklerin kapanmasını ve çizgi kalınlığını kontrol et.

### [svgator](https://www.svgator.com/) · Vektör hareketi ve oynatıcı entegrasyonu

L4_MOTION_3D_VECTOR · HTTP 200 · yığın belirlenemedi · level_2_hybrid_browser_codex

SVG yolları → animasyon veya statik ikon. Free yalnız statik SVG. Resmî yıllık faturalandırma görünümünde Starter 20 USD/ay, Pro 24 USD/ay. Matris tahminlerinden farklı.

Kanal bilgisi — SVG Player JS API (paid tiers)

Katalogdaki biçimler — Static SVG, Animated SVG (CSS/JS), Lottie JSON (optimized), React Native JS, Flutter Dart, GIF/WebP/MP4 (Pro). [Resmî kontrol](https://www.svgator.com/pricing)

Dönüş merkezini sabitle. İlk ve son anahtar kareleri eşle. Starter ile Animated SVG, Lottie, React Native veya Flutter yolunu seç. Player API ile duraklatmayı sına. Pro ile MP4/GIF al.

**Kabul ölçütü** — Döngü dikişinde sıçramayı, saydam kenarı ve statik yedeği karşılaştır.

## [ÇOK KATMANLI DOĞRULAMA]

### design-master · Dört katmanlı Estetik Tercüme

1. **Gözlem** — Hareket süresini, dönüş merkezini ve son kareyi ölç.
2. **Yapısal karar** — Hareketin hangi durum değişimini anlattığını belirle.
3. **Soyutlama** — Hareket durunca sonuç okunabilir kalmalı.
4. **Özgün uygulama** — Ürün siluetini koruyan statik yedeği aynı ölçüde üret.

## [ÖĞRENİM SETİ GÜNCELLEMESİ (SELF-TRAINING LOG)]

Bu pakette 5 URL kaydı işlendi. Yeniden ölçümde tarih ve sürümle birlikte motion-dev için şu kontrolün sonucunu kaydet — Kapanan panelde klavye odağı kalmamalı. İlk ve son karede düzen atlamasını ölç. HTTP değişimini 01’e, yöntem ve plan değişimini 02’ye, sınanmış akışı 03’e, engel ve yeniden deneme sonucunu 04’e işle. Oturum değerlerini saklama.

<!-- OFFICIAL_DOCS_SYNC_2026_12_31 -->
## Resmi Doküman Havuzu (`llms.txt` / `/docs` / `context7`)

| Araç | Resmi `llms.txt` | Doğrulanan Doküman | Context7 Kütüphane | CLI / Komut Örnekleri |
|---|---|---|---|---|
| `motion-dev` | https://motion.dev/llms.txt | https://motion.dev/assets/docs-grid-demo-DilnY3PT.js | `/websites/motion_dev` (4520 snippet) | `npm install motion`, `npm install motion-plus-vue` |
| `spline` | https://spline.design/llms.txt | https://docs.spline.design/ | `/splinetool/react-spline` (178 snippet) | yok |
| `threejs-cc` | https://threejs.cc/llms.txt | yok | `/mrdoob/three.js` (35431 snippet) | yok |
| `svglab` | https://svglab.app/llms.txt | https://svglab.app/api-docs | yok | `claude mcp add --transport`, `codex mcp add svglab` |
| `svgator` | yok | yok | yok | yok |

### Resmi SDK Özetleri (`context7`)
- **Motion (`/websites/motion_dev`, 4.520 snippet):** `import { useScroll, useTransform, useSpring } from "motion/react"` (GPU dostu `scaleX`/`opacity`, `clamp`, `ease`, `skipInitialAnimation`).
- **Three.js (`/mrdoob/three.js`, 35.431 snippet; `/llmstxt/threejs_llms-full_txt`):** `WebGPURenderer`, `GLTFLoader` ve TSL node materyalleri.
- **React Spline (`/splinetool/react-spline`, 178 snippet):** `onLoad(splineApp)` ref -> `emitEvent(eventName, nameOrUuid)`, `emitEventReverse`, `findObjectById`, `findObjectByName`, `setZoom`.
