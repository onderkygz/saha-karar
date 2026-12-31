# Veltor — DESIGN.md (Token ve Tasarım Sözleşmesi)

> **Marka:** Veltor (`Volt` + `Vector` + `Auditor`)
> **Konumlandırma:** Global, kanıt-öncelikli, deterministik elektrik tesisatı karar motoru.
> **Slogan:** *Göz görür. Hakem karar verir.*
> **Referans İlke (`https://exa.ai/` Estetik Tercüme):** Yüzey kopyalanmaz; tek cümlelik net hero, üst katta çalışan interaktif ürün vitrini, kanıt-öncelikli blok ritmi ve teknik güvenlik/standart mimarisi Veltor kimliğine tercüme edilir.

## 1. Onaylı 10 Renkli Palet ve WCAG Kontrast Kilidi
Dışarıdan rastgele renk eklenmez; yalnızca aşağıdaki 10 HEX değeri kullanılır:

| Token | HEX | H / S / Ö | Kullanım Rolü | Kontrast Notu |
|---|---|---|---|---|
| `--bg-obsidian` | `#121818` | `180 / 14 / 8` | Ana sayfa zemini, simülatör içi ekran | — |
| `--surface-slate` | `#2F3532` | `150 / 6 / 20` | İkincil yüzey, navigasyon bar, tablo satırı | `#E2F093`: `10.21:1` (AAA), `#C7CB91`: `7.39:1` (AAA) |
| `--surface-teal` | `#223834` | `169 / 24 / 18` | Öne çıkan kart, mimari vitrin, aktif blok | `#E2F093`: `10.17:1` (AAA), `#C7CB91`: `7.35:1` (AAA) |
| `--muted-bronze` | `#5A5441` | `46 / 16 / 30` | İkincil ayraç, rozet zemini (pasif) | Yüksek dikkat |
| `--moss-mid` | `#767F48` | `70 / 28 / 39` | Aktif iz çizgisi, grafik dolgusu, orta vurgu | — |
| `--text-sage` | `#C7CB91` | `64 / 36 / 68` | Ana gövde metni, açıklamalar | `#121818` üstünde `10.58:1` (AAA) |
| `--border-forest` | `#475A3A` | `96 / 22 / 29` | 1px yapısal kenarlık, grid çizgileri | — |
| `--accent-olive` | `#999D5F` | `64 / 25 / 49` | Yalnız `#121818` üstünde etiket, ikon veya büyük başlık | `#121818`: `6.28:1` (AA); `#2F3532`/`#223834` üstünde normal metin YASAK (`4.38:1` / `4.36:1`) |
| `--trust-blue` | `#29547D` | `209 / 51 / 33` | Teknik güven / mevzuat / standart bloğu zemini | Üstünde yalnızca `#E2F093` (`6.44:1`) veya `#C7CB91` (`4.66:1`) |
| `--volt-lime` | `#E2F093` | `69 / 76 / 76` | Ana başlık, skor, birincil CTA, `KARAR-5` çerçeve | `#121818` üstünde `14.64:1` (AAA) |

## 2. Tipografi ve Sayısal Hizalama
- **Başlık / Gövde:** `"Space Grotesk", "Inter", system-ui, -apple-system, sans-serif` (yerel sistem fallback garantili, sıfır kırılma).
- **Teknik / Kod / Skor:** `"JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, monospace` (`font-variant-numeric: tabular-nums` zorunlu).
- **Ölçek:** Hero `clamp(2.35rem, 5vw, 4.25rem)`, H2 `clamp(1.65rem, 3vw, 2.5rem)`, gövde `1rem / 1.65`, etiket `0.75rem` uppercase `0.1em` tracking.

## 3. Izolasyon, İkon ve Hareket Sözleşmesi
- **CSS İzolasyonu:** Pazarlama ve kategori sayfaları (`index.html`, `mimari.html`, `roller.html`, `guvenlik-mevzuat.html`, `pricing.html`) yalnızca `web/landing.css` kullanır; oturumlu panel `web/styles.css` dosyasına dokunulmaz.
- **Sıfır Sistem Emojisi:** Tüm ikonlar palet tokenlarıyla çizilmiş satır içi SVG vektörlerdir.
- **Hareket (`subframe:get_motion_guidance`):** `transform` ve `opacity` öncelikli (`150-350 ms`, `cubic-bezier(0.22, 1, 0.36, 1)`), `transition: all` yasak, `@media (prefers-reduced-motion: reduce)` ile anlık/sade geçiş zorunlu.
- **`KARAR-5` Acil Ayrıştırma:** Palette kırmızı bulunmadığından acil enerji kesme bloğu `2px-3px` `#E2F093` çerçeve, `#121818` zemin ve yüksek gerilim SVG uyarısı ile ayrıştırılır.
- **Responsive Hedefler:** `390px` (mobil), `768px` (tablet), `1440px` (masaüstü) genişliklerinde `0px` yatay taşma ve `>= 44px` / `48px` dokunma hedefleri.
