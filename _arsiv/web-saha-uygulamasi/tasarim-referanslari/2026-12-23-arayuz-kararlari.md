# Saha Karar · Ekran kararları ve kanıtlar

[Uygulama planı ve cihaz–iş matrisi](2026-12-23-arayuz.md) · 23 Aralık 2026 · İkinci araştırma turu

**Seçim: Saha defteri.** Telefon çekime, tablet konuma, masaüstü gerekçeye öncelik verir. Aynı projede üçü de kendi işini bitirir. Örnek Ev’de temel soru “Planda dört priz var, sahada üçü görüldü. Dördüncü nokta nerede ve hangi kanıt eksik?” Bu sorunun cevabı fotoğraf, plan, karar ve indirmede aynı kalmalı.

## Eklentilerden çıkan dört karar

| Ekran | Görselde gözlenen yapı | Projedeki karşılığı |
|---|---|---|
| [Hygraph](https://www.saasframe.io/examples/graphcms-asset-details-and-preview) | Büyük görsel, sağda sürümler, altta alanlar | Kanıtı büyüt, önceki çekimleri ayrıntıda tut. Görüntü yenilenince eski kanıtın izini koru. |
| [Huly](https://www.saasframe.io/examples/huly-issue-tracker) | Ortada açıklama ve geçmiş, sağda çok sayıda alan | Sağda yalnız eksik, gerekçe ve sonraki iş sürekli görünür. |
| [Pangram](https://www.saasframe.io/examples/pangram-ai-image-detection-heatmap) | Aynı görüntüde özgün ve katmanlı görünüm | “Orijinal / İşaretli” görünümünde büyütme ve konum korunur. |
| [Composal](https://www.saasframe.io/examples/composal-test-run-recording) | Adım listesi, merkezde kayıt, yanda hata | Eksik satırını seçince ilgili kanıta git. Teknik günlükleri varsayılan görünümden çıkar. |

Önceki [Plain](https://www.saasframe.io/examples/plain-issues-details) kuyruğu ile [Linear](https://www.saasframe.io/examples/linear-issue-details) gerekçe görünümünü karşılaştırınca merkezde büyük kanıtı koruyan Hygraph düzeni ağır basıyor. Better Design Projects satırı telefonda karta dönüşür. Documents yapısından son hareket ve dosya durumu alınır.

## Dokuz görev akışı

SaaSFrame akış kayıtlarındaki başlangıç ve bitiş adımları incelendi. Aşağıdaki Türkçe diziler Saha Karar için önerilen davranışlardır. Canlı hesapta işlem yapılmadı.

| Kaynak ve kayıt uzunluğu | Uyarlanan görev | Bitiş kontrolü |
|---|---|---|
| [Tines · Inspect employee onboarding](https://www.saasframe.io/flows/tines-inspect-employee-onboarding) · 5 ekran | K1 → kontrol listesi → geçmiş → eksik kalem | Eksik satırı kanıt alanına odaklanır |
| [Cake Equity · Create A Note](https://www.saasframe.io/flows/cake-equity-create-a-note) · 3 ekran | Boş not → kısa giriş → bağlı not | Listeye tek not eklenir |
| [Loops · Import Contacts](https://www.saasframe.io/flows/loops-import-contacts) · 6 ekran | Dosya seç → konum eşleştir → önizle → kaydet | İptalde taslak korunur |
| [Chronicle · Sharing and Exporting a Deck](https://www.saasframe.io/flows/chronicle-sharing-and-exporting-a-deck) · 3 ekran | Rapor → okuyucu → çıktı önizleme → indir | Açılan dosyanın dili önizlemeyle eşleşir |
| [Tona · Create A Screenshot Routine](https://www.saasframe.io/flows/tona-create-a-screenshot-routine) · 4 ekran | Çekim → incele → sakla | Okunamayan çekim teyidi kapatmaz |
| [Current · Create A Post](https://www.saasframe.io/flows/current-create-a-post) · 6 ekran | Bulgu → önizle → kayda dön | Geri dönüşte seçim korunur |
| [Height · Create A Task](https://www.saasframe.io/flows/height-create-a-task) · 3 ekran | Bulgu ekle → önem ve gerekçe → kaydet | Çift dokunmada tek kayıt oluşur |
| [Sanity · Project Setup](https://www.saasframe.io/flows/sanity-project-setup) · 6 ekran | Örnek Ev → proje özeti → aktif çalışma alanı | Son açık kayıt erişilir |
| [Frame · Create New Note](https://www.saasframe.io/flows/frame-create-new-note) · 5 ekran | Not listesi → yeni not → düzenle → geri dön | Not doğru bulguda kalır |

Tona zamanlanmış ekran yakalamadan yalnız boş, dolu ve kaydedildi durumları alındı. Sanity’nin hesap ve kurulum adımları atlandı. Chronicle dışa aktarma seçeneklerine kadar örnek sağlıyor. Dosyanın açılabilmesi yerel kabul testidir.

## Beş tasarım sistemi

Better Design önizlemelerindeki CSS tanımları ve katalog açıklamaları karşılaştırıldı. Seçim ölçütü uzun teknik metin, ölçü hizası ve marka vurgusunun birlikte çalışması.

- [Precision](https://better-design.com/design-systems/precision) — Açık yüzey ve dar satırlar proje listesine uygun. Tek fontlu yapı ölçü ayrımını zayıflatıyor.
- [Telemetry](https://better-design.com/design-systems/telemetry) — Koyu zemin ve mono yazı cihaz hissi veriyor. Çok sayıda sinyal rengi risk sırasını gölgeleyebilir.
- [Instrument](https://better-design.com/design-systems/instrument) — Katmanlı koyu paneller çekimde görseli çerçeveliyor. Altın kontroller marka odağını dağıtıyor.
- [Slate](https://better-design.com/design-systems/slate) — **Seçilen temel.** Beyaz çalışma yüzeyi, grafit kontroller, sans ve mono ayrımı. Durum renkleri brief’e göre yeniden atanacak.
- [Linear Quality](https://better-design.com/design-systems/linear-quality) — Koyu katmanlar ve mor vurgu gece görünümü için aday. Uzun raporda açık sayfa tercih edildi.

**Font Pairing çıktıları** · Başlık / gövde / veri. Eklenti aile ve ağırlık döndürdü. Cihazda Türkçe glif, çevrimdışı font ve satır kırılımı testi uygulama aşamasındadır.

1. Inter 700 / Inter 400 / IBM Plex Mono 500 — Seçim. Slate ile uyumlu, ölçü satırı ayrışıyor.
2. Barlow Condensed 700 / Barlow 400 / Roboto Mono 500 — Dar başlık uzun konum adlarına alan açar.
3. IBM Plex Sans 700 / IBM Plex Sans 400 / IBM Plex Mono 500 — Tutarlı teknik aile, yedek tercih.
4. Manrope 700 / Source Sans 3 400 / Space Mono 400 — Üç aileli yapı daha fazla dosya gerektiriyor.

Test dizisi “İç ölçüm · Şüpheli bağlantı · Çığ Özü · 21 Ω · 0,03 A”. Gövde 16 px, saha ölçüsü 32 px, dokunma 48 px. Asit düğmede grafit yazı 14,92:1. Beyazda asit 1,14:1 olduğu için açık zeminde koyu odak çizgisi kullanılır.

## Üç cihazda dokuz yerleşim seçeneği

| Cihaz | A | B | C | Karar gerekçesi |
|---|---|---|---|---|
| 390 px | **Görsel + sabit alt eylem** | Önce soru listesi | Oda kartları | A çekimi doğrudan açar. B tekrar eden kontrollerde, C konum değişiminde ikincil görünüm olur. |
| 768 px | Sürekli çift panel | **Plan + açılır ayrıntı** | Tam ekran form | B seçili işareti korur. Yatayda yeterli alan oluşunca yan panel açılır. C konumu örter. |
| 1440 px | Tablo ve pencere | Tam sayfa bulgu | **Liste + kanıt + gerekçe** | C sıradaki kayda geçişte kanıtı ve eksikleri karşılaştırmayı sağlar. B dar ekranda kullanılır. |

```mermaid
flowchart TD
 A[Örnek Ev] --> B[Telefon · Kanıt al]
 A --> C[Tablet · Noktayı seç]
 A --> D[Masaüstü · Bulguyu seç]
 B --> E[Priz grubu · Plan 4 / Saha 3]
 C --> E
 D --> E
 E --> F[Fark türü ve teyit kaydı]
 E --> G[K1 ölçüm kaydı]
 F --> H[Rapor önizleme]
 G --> H
 H --> I[Bu cihazda indir]
```

**Örnek geçiş.** Başlangıçta iki açık teyit vardır. Dördüncü priz konumu için gözlem kaydedildiğinde yalnız ilgili teyit kapanır. Yük tipi doğrulanmadığı için bir teyit kalır. K1 eksikse “Veri yetersiz — K1 ölçüm şart” raporda sürer. K1 tam senaryosuna geçmek saha farkını kapatmaz. 21 Ω Pratik/B ölçümü kendi yöntem etiketiyle gösterilir.

## Sektör görsellerinin karşılaştırması

Eklenti incelemesinden ayrı olarak yayıncıların ABD App Store kayıtlarından ilk dörder görsel incelendi. 21 × 4 = 84 görsel. Kırpımlar, afişler ve tekrarlar var. Örneğin ilk Fieldwire, PlanRadar, Fluke, Forma, Bluebeam, ArcGIS, HomeGauge, CertSuite, Morpholio ve Drawboard satırlarının dörder görselinde de arayüz örneği görülüyor. Bunlar canlı kullanım testi değildir. Bağlantılar değişebilen mağaza kayıtlarına gider.

Puanlar editoryal tasarım aktarımı tahminidir. Sekiz rakam sırasıyla saha, bilgi, işlem kolaylığı, kanıt, plan, karar, görsel uyum ve görünen okunabilirlik için 1–5 puandır. Ağırlıklar %20, 15, 15, 15, 10, 10, 10, 5. Son ölçüt erişilebilirliğin yalnız görsel ipuçlarını kapsar. Düşük puan, örneklerde az kanıt bulunmasından da kaynaklanabilir. Tek bir uzmanlık için alan uyumu toplamdan önemlidir.

| Ürün | Görülen içerik | Tasarım kararı | 8 puan | /100 |
|---|---|---|---|---:|
| [PlanRadar](https://apps.apple.com/us/app/id720159081) | Proje seçimi, nokta ayrıntısı, tarih, fotoğraf çizimi | Tablette plan açıkken ayrıntı düzenlenir | 4 5 4 5 5 5 4 3 | 89 |
| [Fieldwire](https://apps.apple.com/us/app/id780165517) | Plan, görev, işaretli fotoğraf, kontrol listesi | Nokta ve fotoğraf aynı bulguya bağlanır | 4 5 4 5 5 4 4 3 | 87 |
| [Bosch MeasureOn](https://apps.apple.com/us/app/id1515070546) | Oda, ölçülü fotoğraf, dışa aktarma | Ölçü etiketini doğrudan görsele bağla | 4 5 4 5 5 4 4 3 | 87 |
| [ArcGIS Field Maps](https://apps.apple.com/us/app/id1515671684) | Harita, seçim, konum düzeltme, form | Dikey tablette açılır alt panel | 4 5 4 5 5 3 4 3 | 85 |
| [Bluebeam](https://apps.apple.com/us/app/id1479484276) | Açıklama, ölçü, araç paleti, görsel geçmişi | İşaret seçilince kanıt paneli aç | 4 5 3 5 5 4 4 3 | 84 |
| [Fluke Connect](https://apps.apple.com/us/app/id694449312) | Cihaz, ölçüm, eğri, kayıt paneli | Değer ve birim bitişik, Kaydet altta | 5 5 5 4 1 2 4 3 | 79 |
| [Spectora](https://apps.apple.com/us/app/id1185947333) | Takvim ve bölüm listesi, kusur sınıflaması | Kaydın kapsamını ve eksiklerini ayır | 4 4 4 4 3 4 3 4 | 76 |
| [magicplan](https://apps.apple.com/us/app/id427424432) | Plan seçkisi, nesne ve fotoğraf üzerinde çizim | Oda bağlamını koru | 4 4 3 4 5 3 4 3 | 76 |
| [GoAudits](https://apps.apple.com/us/app/id1077350870) | Soru, fotoğraf işareti, rapor özeti | Kanıtı ilgili soruya ekle | 4 4 4 5 2 4 3 3 | 76 |
| [MaintainX](https://apps.apple.com/us/app/id1437854484) | İş listesi, asistan, tarama, durum düzenleyici | Açık işten kanıta kısa yol | 4 4 4 4 2 3 4 3 | 73 |
| [Lumiform](https://apps.apple.com/us/app/id1509975632) | Soru ve sorun kaydı | Teyit gereğinde kısa not aç | 4 4 4 4 2 3 4 3 | 73 |
| [UpKeep](https://apps.apple.com/us/app/id921799415) | Kuyruk, iş emri, varlık, bildirim | Kaynak fotoğrafı ve durum yan yana | 4 4 4 4 2 3 4 3 | 73 |
| [testo Smart](https://apps.apple.com/us/app/id1482139629) | Ölçüm seçimi ve termal görsel | Kanıt üzerinde seçili ölçümün konumu | 4 4 4 4 2 3 4 3 | 73 |
| [CompanyCam](https://apps.apple.com/us/app/id960043499) | Proje ve fotoğraf şeridi, işaretli görsel | Çekimden önce etkin konum görünür | 4 3 4 5 1 3 4 3 | 71 |
| [CertSuite](https://apps.apple.com/us/app/id1567220288) | Ölçüm tablosu, rapor, test satırı, cihaz fotoğrafı | L3 için yöntem, değer ve kanıt sütunları | 3 5 3 5 1 5 3 2 | 71 |
| [Autodesk Forma](https://apps.apple.com/us/app/id498795789) | Sorun, faaliyet, günlük form, varlık | Seçili satır ile detayı birlikte göster | 3 4 3 4 3 4 3 3 | 68 |
| [Mitti by SafetyCulture](https://apps.apple.com/us/app/id499999532) | Asistan, soru ve günlük iş listesi | Bekleyen işi öne al | 4 3 4 3 2 3 3 3 | 65 |
| [Drawboard PDF](https://apps.apple.com/us/app/id1086503728) | Kalem, not, ortak açıklama, araç seçimi | Renk menüsünü ikinci seviyeye al | 3 4 3 3 4 2 4 2 | 64 |
| [HomeGauge](https://apps.apple.com/us/app/id881517977) | Bölümler, durum satırları, yorum işlemleri | Kısaltmalar yerine tam Türkçe etiketler | 3 4 3 4 2 4 2 2 | 63 |
| [Morpholio Trace](https://apps.apple.com/us/app/id547274918) | Çizim, cetvel, vektör, fırça | Ölçeği görünür tut, araç sayısını azalt | 3 3 3 3 5 1 4 2 | 61 |
| [Inspectify](https://apps.apple.com/us/app/id1577408351) | Giriş, parola, hesap, proje kartı | Yalnız kart örneği, erişim akışını çıkar | 2 3 2 1 1 2 3 3 | 41 |

### Uygulamaya geçiş

1. Önce Örnek Ev verisiyle bir uçtan uca kesit geliştir. Yerel kayıt, okunamayan görsel, teyit ve K1 bağımsızlığını test et.
2. Seçilen üç yerleşimi aynı model üzerinde kur. Plan işaretlerini erişilebilir listeyle eşleştir. Ölçek tanımsızsa çizgiden fiziksel değer hesaplama.
3. Üç rapor dilini ve indirilen belgeyi karşılaştır. Alıcı sonraki işi, eksper kanıtı ve yöntemi, emlakçı bekleyen teyidi ilk bölümde görsün.
4. Ana plandaki 13 senaryoyu çalıştır. 390, 768 ve 1440 px’de beş ana ekranı, açık panelleri ve hata durumlarını denetle. Her cihaz için bir tamamlanmış akış görüntüsü al. Başarısız geçişte ilgili aşamaya dön.

**Doğrulama sınırı.** Bu belge tasarım araştırması ve uygulama kararlarını kapsar. Dokuz seçenek yazılı yerleşim karşılaştırmasıdır. Ürün arayüzünün uygulanması, saha kullanıcı testi ve WCAG doğrulaması bekliyor.
