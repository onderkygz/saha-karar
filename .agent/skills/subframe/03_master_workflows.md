# Tema ve sayfa

## [BİLGİ YÜKLEME VE DURUM ANALİZİ]

Önce proje kökünde zsh ile seçilen aracın kaydını oku. Aşağıdaki ilk adı gerektiğinde ilgili bölümün adıyla değiştir.

```zsh
arac=subframe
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

### [subframe](https://www.subframe.com/) · React ve Tailwind bileşenlerini temayla eşleme

L2_TOKENS_SYSTEM · HTTP 200 · nextjs, tailwind, svg_heavy, cloudflare · level_1_mcp

JSX alt kümesi ve tema → React/Tailwind kaynak dosyaları. Takımın bileşen ve yazma izinlerini kontrol et.

Kanal bilgisi — subframe_subframe [Resmî kontrol](https://docs.subframe.com/develop/upgrading/component-directories)

list_projects ile Dijital Abi (8898df79cd9c) hedefini doğrula. get_theme ve get_implementation_guidance sonrası tek bileşeni screenshot_component ile kaydet. Yeni kurulumda npx @subframe/cli@latest init kullan. Özel mantığı ayrı dosyada // @subframe/sync-disable ile koru. Otomatik çift yönlü senkron yok. npx @subframe/cli@latest sync --help ile söz dizimini denetle ve yalnız adı verilen bileşeni eşitle. Çıplak sync çalıştırma.

**Kabul ölçütü** — Yerel JSX ile kanvas görüntüsünde devre dışı düğme, odak halkası ve uzun etiket satırını kıyasla. Git farkında özel dosyayı denetle.

## [ÇOK KATMANLI DOĞRULAMA]

### design-master · Dört katmanlı Estetik Tercüme

1. **Gözlem** — Etiket, alan ve yardım metni aralıklarını ölç.
2. **Yapısal karar** — Hata oluşunca hangi satırın yer değiştirdiğini bul.
3. **Soyutlama** — Geri bildirim ait olduğu alanın yanında kalmalı.
4. **Özgün uygulama** — Tema tokenlarıyla uzun Türkçe hata durumunu kur.

## [ÖĞRENİM SETİ GÜNCELLEMESİ (SELF-TRAINING LOG)]

Bu pakette 1 URL kaydı işlendi. Yeniden ölçümde tarih ve sürümle birlikte subframe için şu kontrolün sonucunu kaydet — Yerel JSX ile kanvas görüntüsünde devre dışı düğme, odak halkası ve uzun etiket satırını kıyasla. Git farkında özel dosyayı denetle. HTTP değişimini 01’e, yöntem ve plan değişimini 02’ye, sınanmış akışı 03’e, engel ve yeniden deneme sonucunu 04’e işle. Oturum değerlerini saklama.

<!-- OFFICIAL_DOCS_SYNC_2026_12_31 -->
## Resmi Doküman Havuzu (`llms.txt` / `/docs` / `context7`)

| Araç | Resmi `llms.txt` | Doğrulanan Doküman | Context7 Kütüphane | CLI / Komut Örnekleri |
|---|---|---|---|---|
| `subframe` | yok | yok | yok | yok |

### Resmi Hareket ve Erişilebilirlik Kuralları (`subframe:get_motion_guidance`)
- **Süreler:** hover/press/toggle `100-200 ms`, tooltip/menu/popover `150-250 ms`, dialog/drawer/toast `200-350 ms`, sayfa geçişi `300-500 ms` (çıkışlar ~%33 daha hızlı).
- **Eğri:** `cubic-bezier(0.22, 1, 0.36, 1)` (güçlü ease-out); ürün UI'ında spring bounce `0`.
- **Performans:** `transition: all` kullanma; `transform` ve `opacity` tercih et; yalnızca profilleme sonrası kapsamlı `will-change` ekle.
- **Erişilebilirlik:** `prefers-reduced-motion` zorunlu; hareket tek başına anlam taşımaz, 5sn+ otomatik harekette durdurma kontrolü gerekir.
