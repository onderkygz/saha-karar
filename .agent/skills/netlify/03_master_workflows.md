# Önizleme denetimi

## [BİLGİ YÜKLEME VE DURUM ANALİZİ]

Önce proje kökünde zsh ile seçilen aracın kaydını oku. Aşağıdaki ilk adı gerektiğinde ilgili bölümün adıyla değiştir.

```zsh
arac=netlify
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

### [netlify](https://www.netlify.com/) · Dağıtım ve önizleme denetimi

L6_DEPLOY_QA · HTTP 200 · astro, svg_heavy · level_1_mcp

Derleme dizini ve site kimliği → dağıtım kaydı, önizleme URL’si. Bir site mevcut kullanım sayısıdır. Derleme, trafik ve fonksiyon bütçesini ayrı oku.

Kanal bilgisi — netlify_netlify

netlify-project-services-reader ile studio hesabındaki tek siteyi alan adıyla eşle. mfa_enabled=false ve graphql_enabled=false kayıtlarını hesaba kat. netlify-deploy-services-reader ile derleme ve sürümü bul. Mevcut önizlemeyi aç. Yeni dağıtım için hedef yetkisini ve Antigravity doğrulamasını bekle. netlify-observability-services-reader ile aynı sürümün hata kayıtlarını incele.

**Kabul ölçütü** — Derin bağlantıyı yenile. Ana sayfa yerine beklenen başlık geldiğini ve görsel CDN’den gelen resmin mobilde kırpılmadığını denetle.

## [ÇOK KATMANLI DOĞRULAMA]

### design-master · Dört katmanlı Estetik Tercüme

1. **Gözlem** — Yerel ve önizleme sayfasında başlık satırlarını, görsel boyunu ve yükleme sırasını kaydet.
2. **Yapısal karar** — Geciken fontun ana eylemi nasıl ittiğini incele.
3. **Soyutlama** — Yükleme boyunca eylemin yeri öngörülebilir kalmalı.
4. **Özgün uygulama** — Kendi fontun ve gerçek CDN oranlarınla soğuk yüklemeyi sına.

## [ÖĞRENİM SETİ GÜNCELLEMESİ (SELF-TRAINING LOG)]

Bu pakette 1 URL kaydı işlendi. Yeniden ölçümde tarih ve sürümle birlikte netlify için şu kontrolün sonucunu kaydet — Derin bağlantıyı yenile. Ana sayfa yerine beklenen başlık geldiğini ve görsel CDN’den gelen resmin mobilde kırpılmadığını denetle. HTTP değişimini 01’e, yöntem ve plan değişimini 02’ye, sınanmış akışı 03’e, engel ve yeniden deneme sonucunu 04’e işle. Oturum değerlerini saklama.

<!-- OFFICIAL_DOCS_SYNC_2026_12_31 -->
## Resmi Doküman Havuzu (`llms.txt` / `/docs` / `context7`)

| Araç | Resmi `llms.txt` | Doğrulanan Doküman | Context7 Kütüphane | CLI / Komut Örnekleri |
|---|---|---|---|---|
| `netlify` | https://www.netlify.com/llms.txt | https://docs.netlify.com/ | yok | `npm install -g`, `npx -y` |
