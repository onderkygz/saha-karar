# Düzenlenebilir sunum

## [BİLGİ YÜKLEME VE DURUM ANALİZİ]

Önce proje kökünde zsh ile seçilen aracın kaydını oku. Aşağıdaki ilk adı gerektiğinde ilgili bölümün adıyla değiştir.

```zsh
arac=designkit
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

### [designkit](https://www.designkit.com/) · Düzenlenebilir sunum ve görsel üretimi

L5_MEDIA_VIDEO_ASSETS · HTTP 200 · nextjs, svg_heavy, cloudflare · level_1_mcp

Başlık dizisi, onaylı ürün görseli → PPTX. Kredi/recharge modeli. Yükleme onayı ve bakiye teyidinden sonra designkit_resume_after_recharge ile aynı işe dön.

Kanal bilgisi — designkit_designkit

designkit_get_profile sonrası designkit_prepare_upload ile tek görsel hazırla. designkit_create_task kimliğini sakla ve designkit_get_artifacts ile sayfa sırasını doğrula. designkit_submit_pptx_export → designkit_query_pptx_export veya düzenlenebilir iş için designkit_generate_editable_pptx → designkit_query_editable_pptx çiftini kullan. Aynı kimliği artan aralıklarla sorgula. Hata veya süre sınırında dur.

**Kabul ölçütü** — PPTX’i yeniden aç. İlk, en yoğun ve son slaytta metni seç, başlık taşmasını ve resim oranını denetle.

## [ÇOK KATMANLI DOĞRULAMA]

### design-master · Dört katmanlı Estetik Tercüme

1. **Gözlem** — Slayt başına iddia sayısını ve başlık ölçeğini ölç.
2. **Yapısal karar** — En yoğun slaytta kanıtın neden geri planda kaldığını bul.
3. **Soyutlama** — Her sayfanın bir ana iddiası ve görünür dayanağı olmalı.
4. **Özgün uygulama** — Müşterinin verisiyle başlığı yeniden yazıp sunum modunda oku.

## [ÖĞRENİM SETİ GÜNCELLEMESİ (SELF-TRAINING LOG)]

Bu pakette 1 URL kaydı işlendi. Yeniden ölçümde tarih ve sürümle birlikte designkit için şu kontrolün sonucunu kaydet — PPTX’i yeniden aç. İlk, en yoğun ve son slaytta metni seç, başlık taşmasını ve resim oranını denetle. HTTP değişimini 01’e, yöntem ve plan değişimini 02’ye, sınanmış akışı 03’e, engel ve yeniden deneme sonucunu 04’e işle. Oturum değerlerini saklama.

<!-- OFFICIAL_DOCS_SYNC_2026_12_31 -->
## Resmi Doküman Havuzu (`llms.txt` / `/docs` / `context7`)

| Araç | Resmi `llms.txt` | Doğrulanan Doküman | Context7 Kütüphane | CLI / Komut Örnekleri |
|---|---|---|---|---|
| `designkit` | https://www.designkit.com/llms.txt | yok | yok | yok |
