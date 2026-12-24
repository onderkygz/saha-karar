# Görev Brief: Saha Karar — Modern, Aksiyonel Arayüz Tasarımı

**Sürüm:** v1.2  
**Not:** Mevcut canvas prototipi fikir/kanıt artefaktıdır; nihai müşteriye sunulacak arayüz değildir.

## Kullanım ve kaynak haritası

Bu brief, modele verilecek asıl metindir ve tek başına kullanılabilir. Klasör verilirse model aşağıdaki statüleri fark etmeli; başka hiçbir dosyayı “kaynak brief” gibi okumamalı.

| Dosya | Statü | Modelin kullanacağı |
|---|---|---|
| `arayuz-gorev-briifi.md` | **Ana kaynak brief** | Tasarımın tek kontrol metni; sıra, matris, kapsam, kabul kriterleri. |
| `arayuz-tasimi-2d-canvas.html` | Görsel/sunum referansı | 2D canvas ile çizilmiş müşteri sunum örneği; gerçek DOM arayüz değil. Kod/implementation hedefi değil. |
| `urun-prototip.html` | Prototip/akış referansı | Cihaz ekranları, durumlar, aksiyon setleri ve iş akışı için referans; nihai müşteri arayüzü değil. |
| `urun-prototip-plan.md` | Ürün planı | Ürün tezi, segment, platform/plan–Saha bağlamı; UI brief’inin yerine geçmez. |
| `saha-ekspertiz-kontrol-listesi.html` | Eski v3.2 içerik/kontrol listesi | İçerik/terminoloji/teknik referans; yeni arayüzün veya güncel prototipin kaynağı değil. |
| `test-kitapcigi-2d-canvas.html` | Kullanıcı testi artefaktu | Test senaryosu/gözlem bağlamı; UI implementation değil. |
| `logo.svg` | Marka/logo materyali | Başlangıç logo/başlangıç görseli; tasarım sisteminin tamamı değil. |
| `.spacefast/space.json` | Deployment metadata | Canlı uygulamanın yaygın bilgisi; UI kaynağı veya canlı test/editleme hedefi değil. |
| `.DS_Store` | İşletim sistemi dosyası | Yok sayılır. |

Proje kökünde modele verilirse: `plugin/`, `skill/`, `backups/pre_v41/` ve `marka-ve-logo/` karar motoru/skill/eski kod/logo kopyalarıdır; arayüz tasarımının kaynağı değildir. `ARAC_CALISMA_PRENSIBI_VE_AMAC_BRIFINGI.md` ve `PROJE_TEKNIK_DOKUMANI_VE_GELISTIRME_SAFHALARI.md` daha eski ürün/teknik bağlamdır; yeni “tek cihaz ana akış + modern web arayüz” brief’iyle çelişen noktalar olabilir. Bunlar bağlamdır, kontroller brief değildir.

Modelin kuralları:

1. Önce bu brief’i oku. Klasör verildiyse yukarıdaki statü tablosuna bak.
2. `arayuz-tasimi-2d-canvas.html`’i implementation code gibi düzenleme; görsel referans olarak kullan.
3. `saha-ekspertiz-kontrol-listesi.html` v3.2’dir; yeni UI etiketlerini/akışı ondan kopyalama.
4. `test-kitapcigi-2d-canvas.html` test kitapçığıdır; arayüz koduna karıştırma.
5. `.spacefast/space.json` deployment metadata’sı; canlı uygulamayı kaynak sayma.
6. Eski backup/engine/skill dosyalarını UI tasarım kaynağı sayma.
7. Belirsizlik varsa modelden önce kısa bir varsayım/soru iste; ama “hangi cihazda hangi işi bitiriyor?” matrisi ve tek konsept kuralı bozulmasın.

Bu brief tek başına verilebilir. Klasör verilirse modele “bu brief dışındaki dosyalar referans/artwork/test/eski kod’dur; tek kaynak brief’tir” diye de belirt.

## Zorunlu sıra

1. Model, tasarımı üretmeden önce **“hangi cihazda hangi işi bitiriyor?”** sorusunu netleştirmeli.
2. Cihaz-iş matrisini yazmalı: her cihaz için başlatma, bitirme, tek cihazda tamamlanabilirlik, birincil eylem, kısıt/ileri mod ve devir zorunlu mu sorusu.
3. Bu matris olmadan ekran, akış veya görsel tasarım üretmemeli.
4. Sonra 2 kısa konsept önersin; gerekçeleriyle birini seçip tek güçlü konsepti bitirsin.

### Cihaz-iş matrisi şablonu

| Cihaz | Başlat | Bitir | Tek cihazda tamamlanabilir mi? | Birincil eylem | Kısıt / ileri mod | Devir zorunlu mu? |
|---|---|---|---|---|---|---|
| Telefon | İncelemeyi başlat, kanıtla | Temel incelemeyi bitir, raporu önizle/indir | Evet | Fotoğraf al / Devam | Ağır plan/SVG overlay ileri mod | Hayır |
| Tablet | Plan–Saha’ya girdi, işaretle | Farkları teyit et ve işaretle, bu cihazda tamamla | Evet | Kalemle işaretle / Tamamla | Kamera tek elde zayıf; stand/import | Hayır |
| Masaüstü | İnceleme/karar’a gir | Karar ve raporu üret/dışa aktar | Evet | Karar gör / Rapor üret | Mobil kamera/tek elde | Hayır |

Model bu taslakla başlayabilir; ürünün gerçek ihtiyacına göre güncelleyebilir. Ama her cihaz için “başlat/bitir” net olmalı ve birincil eylem görülürsün. Cihaz devri zorunlu akışta olmaz; istenirse ayrı/opsiyonel ikinci senaryodur.

## Amaç

Elektrik tesisat ekspertiz karar destek ürününün müşteriye sunulabilecek, bitmiş ve interaktif bir web arayüz tasarımı üretmek. Mevcut prototipi kopyalamak değil; saha kullanımının hızını, inceleme/rapor derinliğini ve “kanıtla, ölç, gerekçelendir” ilkesini modern bir web arayüzüne çevirmek.

## Ürün bağlamı

Saha tesisatı incelemesi: plan ile saha karşılaştırması, kanıt görselleri, ölçümler, K1 paketi, bulgular, risk/teyit durumları ve rapor. Temel kullanıcı: saha profesyoneli/eksper; alıcı/emlakçı daha çok rapor/özet tüketicisi. Sertifika, resmî uygunluk belgesi veya canlı iş yetkisi değil; bilirkişi benzeri karar destek.

## Ana ilke

Her cihaz birincil işi tek başına tamamlayabilmeli. Telefon kapture/temel inceleme, tablet plan–Saha/annotasyon, masaüstü inceleme/karar/rapor. Cihaz devri zorunlu akışta olmasın; istenirse ayrı/opsiyonel ikinci senaryo. Arayüz gerçek HTML/CSS/JS DOM üzerinde olmalı; canvas yalnızca gerekli veri görselleştirmesinde kullanılabilir, arayüzün tamamı canvas içinde çizilmemeli.

## Kullanıcılar ve işler

- Saha profesyoneli: hızla başlat, kanıtla, ölç, not al, plan–Saha farkını teyit et, K1 durumunu gör, bulgu ekle.
- Alıcı/emlakçı: özet ve bulguları anla, sonraki adımı gör, raporu paylaş/indir; sertifika gibi değil, karar destek raporu olarak.
- Yönetici/ekip (ileri): çoklu proje, rapor versiyonları, rol/izin; ana akışta zorunlu değil.

## Ekranlar ve içerik

1. Proje/list: örnek proje, durum, K1 eksikliği, son hareket, net birincil eylem.
2. Saha kapture: kamera/yakın detay, ışık, ses notu, ölçüm, kısa metin; büyük dokunuş alanları; uzun metin zorunlu değil. Telefonda da temel inceleme/rapor önizlemesi/indirme olmalı.
3. Plan–Saha: plan önizlemesi, fark listesi, kalem/metin/ölçüm; “Teyit gerek”, “Yük tipi doğrulanmadı”, “Pratik/B” gibi anlamlı etiketler; otomatik “uygunluk” yok.
4. Karar/inceleme: K1 paketi eksik/tam; bulgular; risk/teyit; neyin eksik olduğu; sonraki adım; masaüstünde yoğun ama düzenli master-detail.
5. Rapor: L2 özet + L3 detay; Alıcı/Eksper/Emlakçı dili; örnek veri sınırı ve sorumluluk uyarısı.
6. Opsiyonel aktarım/devir: ayrı ikinci senaryo; zorunlu akışta buton/akış olmasın.

## Tasarım yönü

- “Saha el aleti + mühendislik belgesi” enerjisi: pratik, keskin, güven veren; fazla genel SaaS dashboard değil.
- Marka başlangıç rengi `#DDFE52` ve `#161D21` kullanılabilir; asit sadece odak/aksiyon/uyarı için, sayfayı doldurmadan. Islak/gradyan/glass odaklı değil; net tipografi, düzen, boşluk ve güçlü hiyerarşi.
- İki içerik kalıbı: kapture (görsel, büyük, tek iş) ile inceleme/rapor (yoğun, yapılandırılmış, karşılaştırmalı). Telefonu masaüstünün küçültülmüşü gibi gösterme.
- Tipografi: güçlü bir başlık/ekran dili, okunabilir gövde, veri için mono/metin. Türkçe karakterler doğru çalışmalı.
- Mikro-kopya: sade Türkçe; K1, teyit, pratik B, veri yetersiz gibi kavramlar kısa ve anlaşılır. “GÜVENLİ” K1 eksikken üretilmez. Plan–Saha farkı “otomatik uygunluk” değil, “teyit” olarak okunmalı.
- Örnek içerik: Örnek Ev; K1 eksik; priz grubu plan 4/saha 3; RCD AC tipi/inverter kanıtı yok; toprak 21 Ω pratik/B; 2 teyit. Lorem ipsum, sahte metrik, sahte testimonial yok.

## Teknoloji ve teknik

- Gerçek DOM, semantic HTML, responsive, erişilebilir. Modern web: CSS Grid/Flex, container queries/fluid tipografi olabilir; öncelik doğru yapı, erişilebilirlik ve performans.
- Örnek teknoloji: Next.js + TypeScript + Tailwind + Radix/shadcn ya da Vite + React + TypeScript + Tailwind. Tek bir yaklaşım seç ve gerekçelendir; statik prototip yeterliyse gereksiz backend/entegrasyon ekleme.
- Veri: mock/örnek veri, tek model, rol/rapor dili için varyant. Backend/live integration/ödeme/gerçek kamera entegrasyonu kapsam dışı.
- Durumlar mutlaka görünsün: K1 eksik/tam, plan farkı/teyit, offline/local-only, loading/empty/error, okunamayan kanıt, kritik/major/minor bulgu, rapor dili.
- Erişilebilirlik: WCAG 2.2 AA hedefi; klavye, görünür focus, ekran okuyucu, kontrast, 44–48 px hedef, reduced motion. Dokunmatik önce; kalem/stil ve klavye masaüstü/tablet avantajı olarak ek.
- Performans: hızlı ilk render, layout shift yok, gereksiz ağır kütüphane yok; görseller optimize; fontlar kendi kendine çalışsın. Canvas yalnızca gerçekten gerekli veri görselleştirmesinde.
- Etkileşim: birincil eylem her ekranda net; hover/focus/active; duruma duyarlı; mikro hareket amaçlı, abartısız. Masaüstünde klavye kısayolları iyi olabilir; tablette kalem/metin; telefonda tek elde hız.

## Teslimat

- Kısa süreç: model önce cihaz-iş matrisini yazar; sonra 2 kısa konsept önerir (ör. saha-first vs karar/rapor-first), gerekçeleriyle; tekini seçip bitirir.
- Bu brief tek başına verilebilir; klasör verilirse dosya statü tablosunu ver.
- Çıktı: interaktif web prototipi; telefon, tablet ve masaüstü görünürleri; kritik durumlar; rapor dili değişimi; tek cihazda birincil işin tamamlanabildiğini gösteren akış.
- Ek olarak: 2–3 ekran görüntüsü veya yazdırılabilir sunum, tasarım kararı gerekçesi, erişilebilirlik/responsive notları.
- Mevcut canvas prototipi referans olabilir; kopyalanmaz. “Devam et/tablet/masaüstü” zorunlu geçiş etiketleri kalsın.

## Kabul kriterleri

- Cihaz-iş matrisi tasarımın önünde net; her cihazın birincil işi tek cihazda bitirilebiliyor.
- Telefon, tablet ve masaüstünde birincil iş tek cihazda tamamlanabiliyor.
- Cihaz devri opsiyonel/ayrı; zorunlu akışta “başka cihaza geç” varsayımı yok.
- K1 eksikse “GÜVENLİ” üretilmiyor; “VERİ YETERSİZ/K1 ölçüm şart” net.
- Plan–Saha farkı teyit/eksik/fazla/değişim olarak ayrık; otomatik uygunluk yok.
- Rapor dili değişiyor; sertifika/uygunluk/canlı iş iddiası yok.
- 390/768/1440 benzeri genişliklerde okunabilir; klavye/ekran okuyucu/focus/kontrast/44–48 px/reduced motion sağlanıyor.
- Modern ama amaçlı: genel dashboard kopyası değil, ürünün işine uygun kompozisyon.
- Gerçek kullanıcı verisi, canlı entegrasyon, sertifika iddiası yok.

## Yapılmayacaklar

- Arayüzü tamamen canvas içinde çizmek.
- Cihaz-iş matrisini netleştirmeden tasarıma girmek.
- Farklı statüdeki dosyaları (canvas sunum, v3.2 kontrol listesi, test kitapçığı, backup/eski kod) kaynak brief sanmak.
- Her ekranda çok sayıda buton/opsiyon; “dashboard soup” yapmak.
- K1/plan–Saha mantığını görsel etkileşime bırakıp açık metin/etiketle netleştirmemek.
- Zorunlu cihaz geçişi, senkron/BLE/uzak kontrolü ana akışa sokmak.
- Sahte kullanıcı verisi, metrik veya onay iddiası üretmek.

Bu brief’in amacı modelin “şablon uydurması” değil, işe uygun, aksiyonel ve sunulabilir bir arayüz kurması. Modelden önce “hangi cihazda hangi işi bitiriyor?” sorusunu netleştirmesini, sonra tek bir güçlü konsepti bitirtmesini iste.
