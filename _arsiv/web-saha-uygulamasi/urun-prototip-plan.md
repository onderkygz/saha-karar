# Saha Karar — Ürün Prototipi ve Plan

Bu dosya, `web-saha-uygulamasi/urun-prototip.html` prototipinin plan/kaynak belgesidir. Prototip, beyin fırtınası postitlerini (P1–P10, X1–X2) nihai karar etiketlerine (D1–D10) bağlar. Canlı uygulama test edilmemiştir; prototip örnek veriyle çalışır. v1.1: ana akış tek cihaz; cihaz devri opsiyonel.

## 1. Ürün tezi

**Kanıtla, ölç, gerekçelendir; saha hızlı, inceleme derin.**

- Ürün kontrol listesi formu değil; saha karar destek ve kanıt yönetim sistemidir.
- “Güvenli” iddiası kanıt ve teyitle gelir; K1 eksikse üretilmez.
- Rapor sertifika, resmî uygunluk belgesi, mahkeme bilirkişisi raporu veya canlı iş yetkisi değildir; bilirkişi benzeri karar destek içindir.
- Tek çekirdek (veri, kanıt, karar, rapor) + platform/rol/dile göre sunum.

## 2. Postit → karar haritası

| Postit | Fikir | Nihai karar / kullanım |
|---|---|---|
| P1 | Form değil, karar destek + kanıt | D1: çekirdek; ölçüm/kanıt/K1/bulgu/rapor. |
| P2 | Telefon / tablet / masaüstü | D2: üç platform modu; ortak veri motoru; aksiyon seti farklı. |
| P3 | Alıcı / eksper / emlakçı aynı değil | D3: üretici ile tüketici; üyelik ve rapor dili farklı. |
| P4 | Plan–Saha kıyası | D4: plan kalemi + saha gözlemi; fark/teyit; otomatik uygunluk yok. |
| P5 | K1 eksikse güvenli değil | D5: K1 paketi; eksikse VERİ YETERSİZ veya REVİZYON + K1 notu. |
| P6 | Cihaz devri (opsiyonel) / BLE | D6: ana akışta devir yok; tek cihaz tamamlanır. Devir/QR/senkron ileri faz. |
| P7 | Platform aksiyon seti | D7: telefonda kapture, tablette annotasyon, masaüstünde karar. |
| P8 | L2/L3 rapor | D8: L2 hızlı özet; L3 teknik detay; dil/şablon farklı. |
| P9 | Sertifika değil | D9: sorumluluk/uzman sınırı; rapor dili ve uyarılar. |
| P10 | Saha testi | D10: 3 cihaz, eldiven/güneş/tek el/offline, 44–48 px. |
| X1 | Çıkarılan: tek responsive, her buton, otomatik güvenlik | Kapsam dışı; platform adaptif ve kanıt gate. |
| X2 | Ertelenen: BLE kontrol, dış kamera, CAD fark | İleri faz; gerekçe/güvenlik/entegrasyon sonrası. |

## 3. Hedef kitle ve ödeme

| Kitle | İş / tetikleyici | Kimin ödediği | Üyelik |
|---|---|---|---|
| Ev alıcı | Satın alma/kiralama öncesi risk ve sonraki adım | Alıcı/ev sahibi; aile/emlakçı/kurum aracılık edebilir | Tek seferlik rapor + isteğe bağlı takip/revizyon; çok ev/portföy ayrı |
| Eksper/elektrikçi | Saha üretimi, ölçüm/kanıt, rapor | Profesyonel/şirket | Saha lisansı + ekip lisansı; kullanım/rapor kotası; kurumsal |
| Emlakçı/ofis | İlan/transaction, müşteriye sunum | Ofis/ekip; bazen alıcı | Ofis aboneliği + aktiv ilan/rapor paketi; marka/paylaşım/CRM |
| Yönetici/portföy | Tekrarlı inceleme, arşiv, takip | Yönetim/şirket | Portföy aboneliği (ileride) |

Doğrulama sorusu: ilk ödeyen kim? Alıcı mı, eksper mi, emlakçı ofisi mi? Önce üretici tarafı (eksper/elektrikçi) ile başlamak önerilir; alıcı/emlakçı “işlem raporu” tüketicisi/kanalı olur. Üretici yoksa talep var da rapor yoktur; partner/kalite/sorumluluk yönetimi gerekir.

## 4. Platform modları

| Cihaz | Güçlü | Zayıf/kısıt | Ana aksiyon |
|---|---|---|---|
| Telefon | Kamera, yakın detay, ışık, ses, GPS | Uzun metin, plan kanvası, yoğun tablo | Fotoğraf, ışık, ses, hızlı ölçüm, bu cihazda tamamla |
| Tablet | Kalem/metin, büyük ekran, plan markup | Tek elde kamera ergonomisi; flaş her cihazda yok | İşaretle, metin, ölçüm, karşılaştır |
| Masaüstü | Klavye/fare, tablo, rapor, yazdırma | Mobil kamera/tek elde | Karşılaştır, düzelt, dışa aktar, paylaş |

Ortak veri; farklı giriş/aksiyon. Kritik yetenek yoksa gizleme; alternatif göster. Web/PWA BLE/arka plan kısıtları olabilir; native gerekebilir.

**Ana ilke:** tek cihazda birincil iş tamamlanabilir. Cihaz devri/aktarım zorunlu akış değil; kullanıcı isterse ikinci senaryo.

## 5. Plan–Saha akışı

1. Plan yükle/sürüm: tür, sayfa, kaynak, tarih, revizyon, birim/ölçek.
2. Plan kalemleri: önce elle; sonra OCR/AI öneri + insan onayı. CAD/vector fark analizi ileri faz.
3. Saha gözlemi: fotoğraf/not/ölçüm; plan kalemine bağlanabilir.
4. Eşleştirme: öneri + teyit; “aynı görünüyor” otomatik uyumlu değil.
5. Kıyas: uyumlu/eksik/fazla/değişim/karşılaştırılamaz/teyit. Fark otomatik bulgu değil, inceleme gerektiren fark.
6. Rapor: plan sürümü, saha tarihi, yöntem, sınırlamalar; karar sertifikası değil.

K1: TT için toprak direnci + Meger + RCD açma testi; TN için + Zs; IT için + IMD. 20 Ω tek başına yasal kritik sınır değil; TT’de `R_A × IΔn` (ıslak 25 V), TN’de Zs, IT’de IMD esastır. AC Tipi RCD’de inverter/pulsatil/elektronik yük kanıtı yoksa otomatik kritik değil; “yük tipi doğrulanmadı”. Termal hasar A, gevşek bağlantı B; birleşik alan teyit.

## 6. Cihaz devri / bağlantı (opsiyonel)

- **Ana ilke:** tek cihazda birincil iş tamamlanır; devir/aktarım zorunlu değil.
- Kullanıcı isterse: hesap cihaz listesi + QR/kısa kod + yerel ağ/bulut senkron.
- BLE: eşleştirme/durum/hafif komut; büyük fotoğraf/video için uygun değil.
- Uzak kontrol: varsayılan kapalı; açık onay, görünür oturum, iptal. Kamera/mikrofon/ışık sessizce çalışmaz.
- Senkron: yerel önce, olay kaydı, idempotent, hash’li kanıt, çakışma yan yana; sessiz ezme yok. “Local only/senkron bekliyor” görünür.
- Platform kısıtları: iOS/Android/tablet/web; BLE izinleri, yerel ağ izni, arka plan, pil, kurumsal ağ. “Her ortamda aynı deneyim” yok.
- Üretim modeli: web/PWA dağıtım kolay; BLE/derin cihaz kontrolü için native gerekebilir.

## 7. MVP ve yol haritası

0. Doğrulama: 15–30 görüşme/kitle; konkür MVP; fiyat/ödeme testi; üretici-talep pilotu.
1. Tasarım: bu prototip; 3 cihaz, tek cihaz tamamlama; devir opsiyonel; plan–Saha; erişilebilirlik; durumlar.
2. Saha MVP: proje/oturum, kanıt, ölçüm, checklist, K1, bulgu, L2/L3, offline.
3. Rapor/ekip: versiyon, karşılaştırma, rolleri, ofis/portföy, dışa aktarma.
4. Cihaz/BLE: QR/hesap senkron; BLE hafif kontrol; dış kamera; uzak kontrol ayrı politika.

## 8. Kabul kriterleri

- K1 eksikse “GÜVENLİ” üretilmez.
- Plan–Saha’da otomatik “uygunluk” yok; teyit/eksik durumlar ayrı.
- Telefonda uzun metin zorunlu değil; detay sonraya kayar.
- Tablet kalem/metin; kamera stand/import alternatifi.
- Masaüstünde kıyas/düzeltme/rapor; klavye/fare.
- Tek cihaz akış çalışır; cihaz devri opsiyonel. Devir butonu zorunlu akışta olmasın.
- Offline/local-only görünür; senkron/çakışma şeffaf.
- 44–48 px hedef, kontrast, klavye, ekran okuyucu, reduced motion.
- Rapor/sertifika sınırı ve sorumluluk uyarısı.
- Örnek veri; sahte metrik/testimonial yok.

## 9. Açık sorular

- Hangi kitle ilk ödedi? Alıcı mı, eksper mi, emlakçı ofisi mi?
- Plan verisi ne kadar yapılandırılmış? PDF/IMG mi, CAD mi?
- Eksper üretimi elimizde mi, partner mi? Kalite/sorumluluk kim?
- Ücretsiz alıcı raporu mümkün mü; yoksa tümü ödemeli mi?
- Tek cihazda tamamlama yeterli mi; devir/aktarım gerçekten ihtiyaç mı?
- Rapor dili/şablonları hukuki/sorumluluk açısından kim onaylar?

## 10. Dosya haritası

- `urun-prototip.html`: etkileşimli prototip; sol postitler, sağ prototype, plan görünümü.
- `urun-prototip-plan.md`: bu plan/kaynak belgesi.
- Mevcut web dosyası: `saha-ekspertiz-kontrol-listesi.html` (içerik tabanı; yenisi ürün iskeleti olarak prototipte).
