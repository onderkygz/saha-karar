# Çok ekranlı akış

## [BİLGİ YÜKLEME VE DURUM ANALİZİ]

Önce proje kökünde zsh ile seçilen aracın kaydını oku. Aşağıdaki ilk adı gerektiğinde ilgili bölümün adıyla değiştir.

```zsh
arac=agent-native-design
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

Stitch için stitch_StitchMCP bağlantısı denktablo hesabında kaydedildi. Hedef hesabı yeniden doğrula. Seçilen tek ekranı alternatif düzen için kullan ve dönüşte token rollerini karşılaştır.

### [agent-native-design](https://design.agent-native.com/home) · Çok ekranlı yolculuk ve kod devri

L3_LAYOUT_AI_UI · HTTP 200 · react, svg_heavy, cloudflare · level_1_mcp

Yerel rota, ekran durumu → PNG ve kod teslim paketi. Şablon sayısı kota değildir. Dışa aktarım iznini sınayarak başla.

Kanal bilgisi — agent-native-design

list-designs ile mevcut 1 tasarımı ayır. list-design-templates envanterinde 19 şablon 6 kategoride kayıtlı. connect-localhost ve add-localhost-screens ile sentetik verili rotaları al. create-journey-canvas üzerinde giriş, hata ve başarıyı sırala. present-design-variants sonrası seçimi index-design-tokens ile eşle. export-png ve export-coding-handoff ile aynı sürümü çıkar.

**Kabul ölçütü** — Geri dönüş oku ve hata sonrası korunan alanları localhost görüntüsüyle yan yana denetle. PNG ile teslimdeki ekran adlarını say.

## [ÇOK KATMANLI DOĞRULAMA]

### design-master · Dört katmanlı Estetik Tercüme

1. **Gözlem** — Girişten başarıya dokunuş ve geri dönüşleri say.
2. **Yapısal karar** — Kullanıcının hangi kararda bağlam kaybettiğini bul.
3. **Soyutlama** — Her geri dönüş son geçerli seçimi korumalı.
4. **Özgün uygulama** — Yerel rotalardaki örnek veriyi iki varyantta aynı tut.

## [ÖĞRENİM SETİ GÜNCELLEMESİ (SELF-TRAINING LOG)]

Bu pakette 1 URL kaydı işlendi. Yeniden ölçümde tarih ve sürümle birlikte agent-native-design için şu kontrolün sonucunu kaydet — Geri dönüş oku ve hata sonrası korunan alanları localhost görüntüsüyle yan yana denetle. PNG ile teslimdeki ekran adlarını say. HTTP değişimini 01’e, yöntem ve plan değişimini 02’ye, sınanmış akışı 03’e, engel ve yeniden deneme sonucunu 04’e işle. Oturum değerlerini saklama.

<!-- OFFICIAL_DOCS_SYNC_2026_12_31 -->
## Resmi Doküman Havuzu (`llms.txt` / `/docs` / `context7`)

| Araç | Resmi `llms.txt` | Doğrulanan Doküman | Context7 Kütüphane | CLI / Komut Örnekleri |
|---|---|---|---|---|
| `agent-native-design` | yok | https://design.agent-native.com/docs | yok | yok |
