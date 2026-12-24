# Saha Karar — Ürün Tanıtım Metni

## 1. Ürün Hikayesi

Türkiye'de konut alım-satım, kiralama, tadilat kabulü, ticari iş yeri açılışı ve endüstriyel atölye denetimlerinde elektrik tesisatı en yüksek can ve mal güvenliği riskini taşıyan, ancak alıcı ve işletmeciler tarafından en zor denetlenen kalemdir. Saha kararları, sahte veya başka yere ait kanıt riski, yapay zeka halüsinasyonu ve mevzuat ile saha pratiğinin karıştırılması gibi üç temel sorunla karşılaşır.

Bu gerçekten çıkan Saha Karar, bu üç soruyu tek mimaride çözen; konum kilitli, kanıt dereceli, standartlara tam hakim ve deterministik karar veren bağımsız bir yapay zeka eklentisi ve saha denetim aracıdır.

## 2. Neden Oluşturuldu? (Yapılış Amacı)

Uygulamanın temel amacı, saha mühendisliği ile mevzuat arasındaki boşluğu kapatmaktır. Mevcut sohbet botları, fotoğrafta görünemeyecek değerleri (sıva altı boru, topraklama direnci, kablo kesiti) tahmin eder, aynı fotoğrafa her seferinde farklı puan verir veya hayati bir kusuru yumuşatarak "güvenli" diyebilir. Bu, can ve mal güvenliği açısından kabul edilemez bir risk oluşturur.

Saha Karar, "Göz" ve "Hakem" ayrımı yoluyla bu soruyu çözer. Yapay zeka modeli ("Göz") sadece görülen fiziksel bulguları JSON formatına aktarır; göremediği her alanı zorunlu olarak `unreadable` bırakır. Plugin aracı ("Hakem") ise tamamen deterministik Python kodudur; yapay zekayı yönetir, sınırlar ve doğrular.

## 3. Karşıladığı İhtiyaçlar

| İhtiyaç | Çözüm |
|---|---|
| Sahte veya başka yere ait kanıt riski | Her fotoğraf SHA-256 ile dijital parmak izlenir ve rapora işlenir |
| Yapay zeka halüsinasyonu | "Göz" ve "Hakem" ayrımı; yapay zeka sadece görünen K2 bulgularını doldurur |
| Mevzuat ile saha pratiği karıştırılması | TS HD 60364, TS 40, EİT md. 18 gibi standartlar `standards_db.json` içinde toplanmıştır |
| Konum spozuflugu | 100 m Haversine geofence + 30 dakikalık HMAC-SHA256 check-in bileti |
| Keyfi puanlama ve hatalı onay | 0-100 sabit formülle puanlanır ve KARAR-1 ile KARAR-6 arasında karar verilir |
| K1 ölçümü olmadan "güvenli" onayı | K1 eksikse asla GÜVENLI üretilmez; KARAR-2 veya KARAR-4 verilir |

## 4. Kimlere Çözüm Getireceği (Hedef Kitle)

- **Konut alıcısı ve satıcısı:** Elektrik tesisatını ev alımında veya tadilat kabulünde denetlemek isteyen bireyler
- **Ticari iş yeri sahibi:** Ofis, mağaza, restoran, klinik elektrik tesisatını yasal sürekli olarak denetlemek isteyen işletmeciler
- **Endüstriyel tesis sahibi:** Fabrika, atölye, depo, makine parki elektrik güvenliğini denetlemek isteyen firmalar
- **Emlakçı ve muavze:** Sahte kanıt riskini azaltmak ve saha raporu sunmak isteyen meslektaşları
- **Yetkili elektrik mühendisi ve lisanslı elektrikçi:** Sahada nihai ölçüm ve müdahale yapacak profesyoneller için karar destek aracı

## 5. 360 Derece Ürün Sunumu

### Mimari Prensipler

- **Göz veHakem ayrımı:** Görsel algılama ile karar/kilit mekanizması kesin olarak ayrılmıştır
- **Konum kilidi (geofence gate):** Üretim modunda strict modda beyan adresi ile cihaz GPS konumu Haversine formülü ile 100 m yarıçap ölçülür. Eşleşmezse `LOCATION_MISMATCH` hatasıyla görsel tarama kilitlenir. Eşleşirse 30 dakikalık imzalı HMAC-SHA256 check-in bileti üretilir
- **Kanıt bütünlüğü:** Her fotoğraf SHA-256 dijital parmak izi çıkarılır ve rapora işlenir
- **K1 ve K2 bağımsızlığı:** K1 cihaz ölçümleri ve K2 görün bulguları ayrı tutulur. K1 eksikse asla GÜVENLI üretilmez

### Teknik Altyapı

- **Oracle backend:** FastAPI + SQLite + Kök Karakter + Çift Sağlayıcılı Vision
- **Karar motoru:** Deterministik Python kod (`decision_engine`, `directive_builder`, `geofence`, `report_builder`, `vision_schema`)
- **Web:** Masaüstü 3 sütunlu Ekspertiz Stüdyosu (`index.html`, `styles.css`, `app.js`)
- **Mobil:** Native Android Kotlin Compose (telefon `<600.dp` ve tablet `>=600.dp` Stylus Canvas)
- **Testler:** `plugin/server` 22/22, `backend-oracle` 8/8, web-app session reset PASS

### Kullanım Akışı (5 Adımlı)

1. **Bağlam açılışı:** Adres, tesis sınıfı (`konut` / `ticari` / `endustriyel`) ve şebene topolojisi (`TT` / `TN` / `IT`) girilir
2. **Konum check-in:** Bina girişinde GPS doğrulaması yapılır (üretimde strict 100 m kilidi)
3. **Odaklanmış görsel tarama:** Araç fotoğraf türüne özel talimatı üretir; yapay zeka sadece gerçek `K2` bulgularını iletir
4. **Ölçüm birleştirme:** Kalibrasyonlu cihazla alınan `K1` ölçümleri (topraklama Ohm, `Zs`, Meger MΩ, RCD açma süresi) eklenir
5. **Nihai rapor:** L2 Karar Özeti veya L3 7 Bölümlü Bilirkişi Ön Mutalaası üretilir

### Karar Kodları

| Kod | Anlamı |
|-----|--------|
| KARAR-1 | GÜVENLI |
| KARAR-2 | REVİZYON ŞART |
| KARAR-3 | RISKLI - UZAK DURULMALI |
| KARAR-4 | VERİ YETERSİZ |
| KARAR-5 | Acil Enerji Kesme |
| KARAR-6 | Kapsam Dışı / Sevk |

### Platformlar

- **Web Masaüstü:** 390 / 768 / 1440 responsive ekran boyutları
- **Android Telefon:** `<600.dp` tek sütunlu deneyim
- **Android Tablet:** `>=600.dp` Stylus Canvas iki sütunlu deneyim
- **Oracle Backend:** `http://92.6.72.58:8080` (production API)

### Güvenlik ve Sınırlar

- Bu araç resmi mahkeme bilirkişi raporu, EMO/TMMOB periyodik kontrol belgesi veya uygunluk sertifikası değildir
- Canlı çalışma yetkisi yerine geçmez; sahadaki nihai ölçüm ve müdahale daima yetkili elektrik mühendisi veya lisanslı elektrikçi tarafından yapılmalıdır
- Canlı dağıtım, sunucu değişikliği ve dosya silme ayrı onay gerektirir

## 6. Özet

Saha Karar, elektrik tesisatı denetiminde yapay zekayı araba aracıyla kullanmayı hedeflemez. Tersine, yapay zekayı sadece "göz" olarak kullanır; karar, puan ve kilit mekanizmasını deterministik kod içinde saklar. Konum kilidi, kanıt bütünlüğü ve K1 ölçümü bağımsızlığı ile saha mühendisine ve alıcıya güvenilir bir karar destek sunar.

Konut, ticari ve endüstriyel üç kapsamda tek bir veri çekirdeği üzerinde çalışan bu sistem, Türkiye elektrik tesisatı denetimi ihtiyacına doğrudan cevap verir.