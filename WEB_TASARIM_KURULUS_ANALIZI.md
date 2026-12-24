# Elektrik Ekspertiz AI — Web Tasarım Şirketine Ürün Tasarlatma: Kuruluş Tarafından 360 Derece Analiz ve Metinler

Bu belge, **Elektrik Ekspertiz AI (Saha Karar)** ürününün arayüz, kullanıcı deneyimi ve web tabanlı deneyim tasarımını bir web tasarım şirketine yaptırmak isteyen kuruluşun perspektifinden hazırlanmıştır. Aşağıdaki bölümler, web tasarım şirketiyle işbirliğine girilmeden önce kuruluş tarafından yazılması ve paylaşılması gereken metinleri içerir: İşin Tanımı, Yetkinliğin Açıklanması, Görev Tanımı, Ekip Dağılımı ve 360 Derece Eksik Analitim Öğeleri.

---

## 1. İŞİN TANIMI (Web Tasarım Şirketine Ne Yaptırılmak İsteniyor?)

### 1.1 Kuruluşun Temel Tanımı ve Ürünü

Kuruluşumuz, Türkiye'nin konut, ticari iş yeri ve endüstriyel tesislerinde elektrik tesisat denetimini, **yapay zeka destekli ve kanıt odaklı** bir şekilde yöneten bağımsız bir teknik denetim aracı geliştiren bir yapay zeka / saha denetim yazılım kuruluşudur. Ürünümüz **Elektrik Ekspertiz AI (Saha Karar)** adını taşır ve şu üç temel sahada sorunu çözer:

1. **Sahte veya Başka Yere Ait Kanıt Riski:** İlanlarda veya tadilat teslimlerinde başka bir dairenin, eski bir dönemin veya internetten alınmış panonun fotoğrafı sunulabiliyor.
2. **Yapay Zeka Halüsinasyonu ve Tutarsız Yorum:** Sadece fotoğrafa dayanan sıradan bir sohbet botu, fotoğraftan görülemeyecek değerleri (sıva altı boru, topraklama direnci, kablo kesiti) tahmin edip hayati kusurları yumuşatarak "güvenli" diyebiliyor.
3. **Mevzuat ile Saha Pratiğinin Karıştırılması:** Yasal yönetmelik zorunluluğu ile saha mühendisliği pratiği ve satıcı sözlü beyanları birbirine karıştırılıyor.

Ürününün temel mühendislik prensibi, **görsel anlama işi (Göz: yapay zeka modeli) ile karar/kilit mekanizması (Hakem: deterministik Python eklentisi) arasında kesin ayrım yapmaktır.** Yapay zeka yalnızca fotoğrafta doğrudan gördüğü fiziksel bulguları JSON formatına aktarır; deterministik eklenti ise konum kilidi, kanıt bütünlüğü, standartlara uygun puanlama ve karar kılavuzunu yönetir.

### 1.2 Web Tasarım Şirketinden Beklenen Kapsam

Kuruluşumuz, web tasarım şirketinden aşağıdaki kapsamda tasarım hizmeti beklemektedir:

| Ürün Bileşeni | Açıklama | Platform / Cihaz |
|---|---|---|
| **Masaüstü Web Stüdyosu** | Ekspertiz Stüdyosu: 3 sütunlu çalışma alanı, oturum açma, fotoğraf yükleme, canlı analiz, K1 ölçüm girişi, rapor üretimi ve indirme | Web (Masaüstü: 1440px, responsive 390/768/1440) |
| **Mobil Web Arayüzü** | Saha akışını büyük birincil aksiyonla ("Fotoğraf çek / Kanıtla"), 11 kısayol, yatay kategoriler, plan/saha görseli, alttan bağlamsal işlem paneli | Web (Mobil: 390px ve altı tek sütun) |
| **Android Telefon Uygulaması** | Native Android (Kotlin + Compose): kamera entegrasyonu, GPS konum kapısı, fotoğraf çek ve analiz et, galeri, plan-saha stylus çizim masası | Android Telefon (<600.dp) |
| **Android Tablet Uygulaması** | Native Android Tablet: stylus destekli plan çizim masası, iki sütunlu geniş deneyim, tablet özel yerleşim | Android Tablet (>=600.dp) |
| **AI Kanal Arayüz Entegrasyonları** | ChatGPT Custom GPT, Gemini Gem, Antigravity Oracle Bridge için web tabanlı konfigürasyon ve eylem arayüzleri | Web / API tabanlı entegrasyon arayüzleri |
| **Spacefast Canlı Saha Uygulaması** | Mevcut Spacefast private space panelinin web tabanlı görünümünü ve akışını destekleyici tasarım | Web (Spacefast panel) |

**Önemli kısıtlama:** Web tasarım şirketi yalnızca **arayüz ve kullanıcı deneyimi tasarımını** (UI/UX, wireframe, mockup, etkileşim prototipi, stil kılavuzu) üretmeye adaydır. Arka uç (Oracle backend, FastAPI, deterministic engine, geofence, vision zinciri), mobil native kodlama (Kotlin, CameraX, GPS entegrasyonu) ve veritabanı altyapısı kuruluşumuz tarafından veya ayrı teknik ekibimiz tarafından yürütülür. Web tasarım şirketi, bu altyapıyla uyumlu,.frontend-odaklı tasarımlar üretmelidir.

### 1.3 İşin Amacı ve Beklenen Çıktı

Bu tasarım çalışmasının amacı, kuruluşumuzun elektrik denetim aracının **saha personeli, emlak alıcısı/satıcısı, emlakçı ve bilirkişi gibi farklı roller için**, erişilebilir, mobil öncelikli ve standartlara uygun bir web ve mobil arayüz deneyimi sunmaktır.

Beklenen çıktı dosyaları:
- Figma kaynak tasarım dosyası (tüm ekranlar, komponentler, auto-layout)
- Düşük ve yüksek loyaliteli wireframe ve mockup'lar
- Etkileşimli prototip (akış prototipi)
- Stil kılavuzu (brand guideline): renk paleti, tipografi, iconografi, imaj kuralları
- Responsive breakpoint tasarımları (390px, 768px, 1440px ve tablet özel)
- Web ve mobil ekran akış haritası (user flow diagram)
- Developer handoff notları ve CSS class önerileri

---

## 2. YETKİNLİĞİN AÇIKLANAMASI (Kuruluşun Bu Konudaki Yeterliliği)

Kuruluşumuz, web tasarım şirketiyle işbirliğine girmeden önce şu yetkinliklere sahip olup, proje kapsamında şu bilgileri ve varlıkları sağlayabilir:

### 2.1 Teknik Ürün Bilgisi ve Sector Uzmanlığı

- **Elektrik tesisat denetimi ve mevzuat uzmanlığı:** Elektrik İç Tesisleri Yönetmeliği (md. 18), Topraklamalar Yönetmeliği, TS HD 60364, TS 40, TS EN 61008-1, TS HD 308 S2, TS EN 61439, TS EN 60204-1, IEC 60309 gibi standarlara tam hakimiyet.
- **AI destekli karar motoru:** Deterministik 0-100 puanlama, 7 negatif kural, KARAR-1..6 karar kılavuzu, K1-K4 kanıt hiyerarşisi (K1: cihaz ölçümü, K2: görsel bulgu, K3: satıcı sözlü beyanı, K4: bilinmeyen).
- **Konum ve kanıt güvenliği:** Geofence (Haversine 100 m), SHA-256 fotoğraf parmak izi, 30 dakikalık HMAC-SHA256 check-in bileti, TEST_MODE damgası.
- **Çok platformlu mimari:** Web masaüstü, Android telefon, Android tablet, AI kanalları (ChatGPT, Gemini, Antigravity) ve Spacefast canlı saha uygulaması ile tek ortak çekirdek.

### 2.2 Mevcut Varlık ve Marka Kimliği

| Varlık | Açıklama | Dosya / Konum |
|---|---|---|
| **Marka Renkleri** | Ana Vurgu `#DDFE52` (rgb 221,254,82), Gövde & Kontrast `#161D21` (rgb 22,29,33) | PROJE_TEKNIK_DOKUMANI.md |
| **Logo** | Pergel-Gönye-Göz-Yıldırım vektör logo (SVG) ve 512x512 PNG | marka-ve-logo/logo.svg, logo_512x512.png |
| **Canlı Web Arayüzü** | Oracle sunucuda canlı çalışan web-app (http://92.6.72.58:8080/studio/) | web-app/index.html, styles.css, app.js |
| **Konsept Tasarımları** | 390 px genişliğinde 3 konsept (premium-teknoloji, akıllı-saha, modern-hizmet); karar: Akıllı Saha (02) | web-saha-uygulamasi/konseptler/ |
| **Teknik Dokümantasyon** | Çalışma prensibi, geliştirme safhaları, test sınırları, API dokümantasyonu | ARAC_CALISMA_PRENSIBI.md, DURUM.md, CANLI-TEST-SINIRLARI.md |

### 2.3 Web Tasarım Şirketine Sağlanacak Girdiler

Kuruluşumuz, web tasarım şirketine şunları iletecektir:
- Ürün gereksinim belgesi (PRD) ve kullanıcı hikayeleri
- Tüm ekran akışları ve user journey haritaları
- Mevcut web arayüzü kodları ve konsept HTML dosyaları
- Marka varlıkları (logo, renk paleti, tipografi önerileri)
- Teknik API dokümantasyonu ve entepon noktaları (OpenAPI 3.1.0, 10 yol)
- Kullanıcı rolleri: alıcı, emlakçı, eksper (rapor seviyesi L2/L3 farklılığı)
- Mevcut Android ekran tasarımları ve referans görüntüleri

### 2.4 Yetkinlik Özeti Metni

> "Kuruluşumuz, elektrik tesisat denetimi alanında derin teknik ve mevzuat uzmanlığına sahip; yapay zeka destekli, kanıt dereceli ve konum kilitli bir saha denetim aracı geliştirmiştir. Web, mobil ve AI kanallarında tek ortak çekirdekle çalışan çok platformlu bir mimariye sahiptir. Marka kimliği, logo, mevcut web arayüzü ve teknik dokümantasyon hazırdır. Web tasarım şirketimizle iş birliği sırasında, ürünün arayüz ve kullanıcı deneyimi tasarımını ortakça şekillendirecek, teknik altyapıyla uyumlu ve svilupp edilebilir UI/UX çıktıları beklemektedir."

---

## 3. GÖREV TANIMI (Kuruluş ve Web Tasarım Şirketi İşbirliğinde Rolleri)

Aşağıda, web tasarım şirketiyle işbirliği sırasında **kuruluş tarafında** üstlenilecek rollerin ve sorumlulukların 360 derece tanımı verilmiştir.

### 3.1 Ürün Sahibi / Proje Sponsoru (Kuruluş Tarafından)
- Ürün vizyonunu, hedef kitleyi ve iş hedeflerini web tasarım şirketiyle paylaşır.
- Brif (ihtiyaç analizi) belgesini hazırlar ve onaylar.
- Tasarımçıların sunduğu wireframe, mockup ve prototipleri teknik ve iş açısından inceleyip onaylar veya revizyon ister.
- Proje bütçesi, zaman çizelgesi ve milestone'ları belirler.
- Web tasarım şirketi ile teknik ekip arasındaki koordinasyonu sağlar.

### 3.2 Teknik Danışman / Mimarlık Uzaklaşma (Kuruluş Tarafından)
- Web tasarım şirketinin üretmiş olduğu tasarımların, mevcut backend API'si (FastAPI, OpenAPI) ve Android native altyapısıyla uyumlu olup olmadığını değerlendirir.
- Frontend geliştiricilere developer handoff sürecinde teknik rehberlik sağlar.
- Responsive breakpoint, mobil özel davranışlar ve erişilebilirlik (WCAG) gerekliliklerini belirler.
- Geofence, konum kapısı, SHA-256 kanıt bütünlüğü gibi güvenlik gerekliliklerinin arayüzde nasıl yansıtılacağına karar verir.

### 3.3 Kullanıcı Deneyimi (UX) Rehberi (Kuruluş Tarafından)
- Farklı kullanıcı rolleri (alıcı, emlakçı, eksper) için user journey haritalarını oluşturur.
- Her rollerin arayüzde görmesi gereken bilgileri, eylemleri ve kısıtlamaları tanımlar.
- Saha akışını (bağlam açılışı → konum check-in → odaklanmış görsel tarama → ölçüm birleştirme → nihai rapor) arayüz akışıyla eşler.
- Kullanılabilirlik testlerini planlar ve sonuçlara göre tasarım revizyonlarını yönlendirir.

### 3.4 İçerik ve Metin Yazarı (Kuruluş Tarafından)
- Arayüzdeki tüm Türkçe metinleri (etiketler, butonlar, uyarılar, rapor başlıkları, yardım metinleri) yazar ve düzenler.
- Teknik terimlerin (KARAR-1..6, K1-K4 kanıt hiyerarşisi, geofence, RCD, topraklama direnci vb.) arayüzde doğru ve tutarlı kullanıldığından emin olur.
- Rapor şablonları (L2 hızlı karar özeti, L3 7 bölümlü Bilirkişi Ön Mütalaası) için metin akışını hazırlar.

### 3.5 Kalite Kontrol ve Kabul (Kuruluş Tarafından)
- Teslim edilen tasarım dosyalarını (Figma, prototip, stil kılavuzu) kabul kriterlerine göre inceler.
- Farklı cihaz ve ekran boyutlarında (390px, 768px, 1440px, tablet) görünüm denetimi yapar.
- Web tasarım şirketinin sunduğu etkileşim prototiplerini test eder ve hata/eksiklik listesini iletir.
- Final tasarım onayı verir ve geliştirme ekibine devreder.

### 3.6 Görev Tanımı Özeti Metni

> "Kuruluşumuz, web tasarım şirketiyle işbirliğinde ürün sahibi, teknik danışman, UX rehberi, içerik yazarı ve kalite kontrol rolleri üstlenir. Ürün vizyonunu, kullanıcı hikayelerini, marka varlıklarını ve teknik dokümantasyonu paylaşır; tasarımçıların sunduğu çıktıları teknik ve iş açısından değerlendirir. Arayüz tasarımının, mevcut backend API'si, Android native altyapısı ve elektrik denetim iş akışıyla uyumlu olmasını garanti eder. Final tasarım onayı ve geliştirme ekibine devretme sürecini yönetir."

---

## 4. EKİP DAĞILIMI (Kuruluş Tarafından Web Tasarım Şirketiyle Etkileşim)

Kuruluşumuz, 11-50 persone arası bir startup/SMB yapısında organize edilmiştir. Web tasarım şirketiyle işbirliği sırasında kuruluş tarafındaki ekip dağılımı ve sorumluluk matrisi şöyle planlanmıştır:

### 4.1 Organizasyon Şeması (Metinsel)

```
Kuruluş Liderliği / Ürün Sahibi
├── Proje Yönetimi (Brif, zaman çizelgesi, onay akışı)
├── Teknik Danışmanlık (API uyumu, frontend handoff, güvenlik gereklilikleri)
├── UX Rehberliği (User journey,roller, saha akışı eşleme)
├── İçerik ve Metin (Türkçe arayüz metinleri, rapor şablonları)
└── Kalite Kontrol / Kabul (Tasarım denetimi, test, final onay)
```

### 4.2 Ekip Dağılımı ve Yüzdelikler (Örnek 11-50 Kişilik Kuruluş)

| Birim / Rol | Kişi Sayısı | Örgün Yüzde | Web Tasarım Şirketiyle İlişki |
|---|---|---|---|
| Liderlik / Ürün Sahibi | 1-2 | %8-12 | Vizyon, brif, bütçe, milestone onayı |
| Proje Yönetimi | 2-3 | %8-15 | Koordinasyon, zaman çizelgesi, iletişim |
| Teknik Danışmanlık | 2-3 | %10-15 | API uyumu, frontend handoff, güvenlik |
| UX Rehberliği | 1-2 | %5-10 | User journey, roller, akış eşleme |
| İçerik ve Metin | 1-2 | %5-10 | Arayüz metinleri, rapor metinleri |
| Kalite Kontrol / Kabul | 1-2 | %5-10 | Tasarım denetimi, test, final onay |
| **Toplam (Kuruluş Tarafı)** | **8-14** | **%41-72** | **Web tasarım şirketiyle doğrudan etkileşim** |

Not: Kalan yüzdelik (diğer operasyonel, geliştirme, operasyon, satış vb. ekipler), web tasarım projesi dışında kuruluşun diğer işlerini yürütür.

### 4.3 Web Tasarım Şirketi İle Çalışma Akışı

```
Kuruluş (Brif ve varlık paylaşımı)
    ↓
Web Tasarım Şirketi (Araştırma, wireframe, mockup)
    ↓
Kuruluş UX Rehberi ve Teknik Danışman (İnceleme, geri bildirim)
    ↓
Web Tasarım Şirketi (Revizyon, prototip, stil kılavuzu)
    ↓
Kuruluş İçerik Yazarı (Metin entegrasyonu)
    ↓
Kuruluş Kalite Kontrol (Çoklu cihaz denetimi, kabul)
    ↓
Geliştirme Ekibine Developer Handoff (Figma, CSS önerileri, notlar)
```

### 4.4 Ekip Dağılım Özeti Metni

> "Kuruluşumuz, 11-50 persone arası bir startup/SMB yapısında organize edilmiştir. Web tasarım şirketiyle doğrudan çalışacak kurulus tarafındaki ekibi, ürün sahibi, proje yönetimi, teknik danışmanlık, UX rehberliği, içerik ve metin, kalite kontrol rolleriyle oluşur. Bu ekipler, brif paylaşımından başlayarak wireframe incelemesi, prototip onayı, metin entegrasyonu, çoklu cihaz testleri ve final tasarım kabulüne kadar süreci yönetir. Web tasarım şirketiylekuruluş arasındaki iletişim, proje yöneticisi aracılığıyla tek noktadan yürütülür."

---

## 5. 360 DERECE EKSİK ANALİTİM ÖĞELERİ (Web Tasarım Şirketine İletilmesi Gereken Eksik Bilgiler)

Aşağıda, kuruluşun web tasarım şirketine ürün tasarlatmadan önce doldurması veya netleştirmesi gereken **eksik anlatım öğeleri** yer almaktadır. Bu öğeler, web tasarım şirketinin projeyi doğru kapsamda anlayabilmesi için kritik öneme sahiptir.

### 5.1 Şirket / Kuruluş Alanı
> "Kuruluşumuz, elektrik tesisat denetimi için yapay zeka destekli, kanıt dereceli ve konum kilitli bir saha denetim aracı geliştiren bir teknik denetim yazılım kuruluşudur. Elektrik İç Tesisleri Yönetmeliği, TS HD 60364, TS EN 61008-1, TS EN 61439, TS EN 60204-1 ve IEC 60309 gibi ulusal ve uluslararası standarlara dayalı bir karar motoru sunar. Web, masaüstü, Android telefon ve tablet ile AI kanallarında (ChatGPT, Gemini, Antigravity) tek ortak çekirdekle çalışan çok platformlu bir mimariye sahiptir."

### 5.2 Estetik / Beğeni (Marka Yönü)
> "Markamızın ana vurgu rengi `#DDFE52` (açık yeşil-sarı), gövde ve kontrast rengi ise `#161D21` (koyu siyah-mavi) dir. Logo: Pergel-Gönye-Göz-Yıldırım vektör logosu. Estetik anlayışımız, modern, teknoloji odaklı ve saha personeli için net ve okunabilir bir arayüz benimser. Fazla süslemeyen, iş odaklı, yüksek kontrastlı ve mobil öncelikli bir dil kullanırız. Elektrik denetiminin ciddiyetini yansıtıcı, ancak kullanımı kolay bir görsel kimlik hedefleriz."

### 5.3 Varsayılan Çıktılar (Web Tasarım Şirketinden Beklenen)
> "Her web ve mobil ekran akışı için şu çıktı dosyalarını bekliyoruz: Figma kaynak dosyası (tüm ekranlar, komponentler, auto-layout), düşük ve yüksek loyaliteli wireframe ve mockup'lar, etkileşimli akış prototipi, stil kılavuzu (renk paleti, tipografi, iconografi, imaj kuralları), responsive breakpoint tasarımları (390px, 768px, 1440px, tablet), ekran akış haritası (user flow diagram) ve developer handoff notları. Arayüz metinleri Türkçe olup, içerik ekibi tarafından sağlanacaktır."

### 5.4 Güncel Hedefler
> "Yıllık aktif kullanıcı sayısını artırmak, saha denetim iş akışını web ve mobilde tamamen dijitalleştirmek, AI kanallarında (ChatGPT, Gemini, Antigravity) entegrasyonu güçlendirmek ve Spacefast canlı saha uygulamasının web görünümünü modernize etmek gibi hedeflerimize doğru ilerliyoruz. Web tasarım çalışması, bu hedefleri destekleyecek şekilde ölçeklenebilir ve yeniden kullanılabilir komponentler üretmelidir."

### 5.5 Birincil Hedef Kitlesi
> "Hedef kitlemiz dört ana gruttan oluşur: (1) Konut alıcı/satıcıları ve emlakçıları (elektrik denetimi isteyenler), (2) Tadilat yapan ticari iş yerleri ve endüstriyel tesis sahipleri, (3) Saha personeli ve elektrik mühendisleri (denetim aracını kullanacaklar), (4) Bilirkişi ve teknik denetim firmaları (rapor üretimi yapacaklar). Farklı roller için farklı arayüz seviyeleri (L2 hızlı özet, L3 7 bölümlü rapor) sunulmaktadır."

### 5.6 Yerel Ayar / Dil
> "Türkçe (TR), Türkiye saati (UTC+3), Türk Lirası (TRY) ve Türkiye'ye özgü yerel elektrik standartları ile çalışırız. Arayüzde Türkçe metinler kullanılır; teknik terimler (KARAR-1..6, K1-K4, geofence, RCD, topraklama direnci) Türkçe olarak tanımlanır ve tutarlı bir şekilde kullanılır. İsteğe bağlı olarak İngilizce alternate arayüz desteği planlanabilir."

### 5.7 Teknik Kısıtlamalar ve Entegrasyon Noktaları (Kritik Eksik Bilgi)
> "Web tasarım şirketi, aşağıdaki teknik kısıtlamaları ve entegrasyon noktalarını bilmelidir:
> - Backend API: Oracle sunucuda çalışan FastAPI, OpenAPI 3.1.0, 10 yol (`http://92.6.72.58:8080/openapi.json`).
> - Kullanıcı rolleri: `alıcı`, `emlakçı`, `eksper`; rapor seviyesi `L2` (hızlı karar özeti) veya `L3` (7 bölümlü Bilirkişi Ön Mütalaası).
> - Dil seçimi: `target_lang` bağımsız seçilebilir (`eksper` varsayılan L3).
> - Konum kapısı: `GEOFENCE_MODE=strict` (100 m Haversine kilidi) veya `test_bypass` (TEST_MODE damgalı).
> - Güvenlik: SHA-256 fotoğraf parmak izi, 30 dakikalık HMAC-SHA256 check-in bileti, KVKK uyumluluğu.
> - Android native altyapısı (Kotlin, CameraX, GPS) web tasarım kapsamında değildir; yalnızca web ve mobil web arayüzü tasarımı istenir.
> - Erişilebilirlik: WCAG standarlarına uygun renk kontrastı ve klavyenle gezinme gereklidir."

### 5.8 Eksik Analitim Özeti Metni

> "Web tasarım şirketimize ileteceğimiz bu 360 derece analiz, kuruluşumuzun kim olduğunu, ne yaptığını, hangi marka kimliğine sahip olduğunu, hangi çıktıları beklediğini, hangi hedeflere doğru gittiğini, kimleri hedef kitle olarak belirlediğini ve hangi yerel ayarlarla çalıştığını kapsamlı bir şekilde açıklar. Özellikle teknik kısıtlamalar ve entegrasyon noktaları bölümü, web tasarım şirketinin projeyi doğru kapsamda anlayabilmesi için kritik öneme sahiptir."

---

## 6. UÇTAN UCA ÖZET

Bu belge, Elektrik Ekspertiz AI ürününün web tasarım şirketine tasarlatılmasını planlayan kuruluş tarafından yazılması gereken tüm metinleri içerir:

1. **İşin Tanımı:** Kuruluşun ne istediği, kapsam ve platformlar
2. **Yetkinliğin Açıklanması:** Kuruluşun teknik varlıkları, marka kimliği ve sağlayacağı girdiler
3. **Görev Tanımı:** Kuruluş tarafındaki rollerin ve sorumlulukların 360 derece tanımı
4. **Ekip Dağılımı:** Kurulus tarafındaki ekip yapısı ve web tasarım şirketiyle etkileşim akışı
5. **Eksik Analitim Öğeleri:** Web tasarım şirketine iletilecek eksik bilgiler (şirket alanı, estetik, çıktı, hedef, kitlesi, yerel ayar, teknik kısıtlamalar)

Bu metinler, web tasarım şirketiyle ilk toplantıdan başlayarak final tasarım onayına kadar tüm sürecin referans metni olarak kullanılabilir. Web tasarım şirketiyle paylaşılmadan önce, kurulus içindeki ilgili yetkililer tarafından gözden geçirilip onaylanmalıdır.

---

**Belge Sonu**
**Hazırlayan:** Elektrik Ekspertiz AI Kuruluş Analizi
**Tarih:** 24 Aralık 2026
**Kaynak Proje:** ~/Desktop/Elektrik-Ekspertiz-AI-Projesi/