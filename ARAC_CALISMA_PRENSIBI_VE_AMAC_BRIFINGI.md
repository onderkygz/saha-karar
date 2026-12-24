# Elektrik Ekspertiz AI: Çalışma Prensibi ve Amaç Brifingi

**Belge Türü:** Yönetici ve Paydaş Brifingi  
**Sürüm:** v4.0 (360 Derece Ev, Ticari İş Yeri ve Endüstriyel Kapsam)  
**Tarih:** 23 Aralık 2026

---

## 1. Bu Araç Neden Var? (Amaç ve Çözdüğü Sorun)

Türkiye'de konut alım-satım, kiralama, tadilat kabulü, ticari iş yeri açılışı ve endüstriyel atölye denetimlerinde elektrik tesisatı en yüksek can ve mal güvenliği riskini taşıyan, ancak alıcı ve işletmeciler tarafından en zor denetlenen kalemdir. Sahada üç temel sorun yaşanır:

1. **Sahte veya Başka Yere Ait Kanıt Riski:** İlanlarda veya tadilat teslimlerinde başka bir dairenin, eski bir dönemin veya internetten alınmış bir panonun fotoğrafı sunulabilir.
2. **Yapay Zeka Halüsinasyonu ve Tutarsız Yorum:** Sıradan bir sohbet botuna pano fotoğrafı yüklendiğinde model bazen fotoğraftan görülemeyecek değerleri (sıva altı boru, topraklama direnci, kablo kesiti) tahmin eder, aynı fotoğrafa her seferinde farklı puan verir veya hayati bir kusuru yumuşatarak "güvenli" diyebilir.
3. **Mevzuat ile Saha Pratiğinin Karıştırılması:** Yasal yönetmelik zorunluluğu (örneğin EİT md. 18, TS HD 60364, TS 40) ile saha mühendisliği pratiği (örneğin 20 Ohm topraklama eşiği) ve satıcı sözlü beyanları birbirine karışır.

**Elektrik Ekspertiz AI**, bu üç sorunu tek mimaride çözen; **konum kilitli, kanıt dereceli, standartlara tam hakim ve deterministik karar veren bağımsız bir yapay zeka eklentisi (plugin) ve saha denetim aracıdır.**

---

## 2. Çalışma Prensibi: "Göz" ve "Hakem" Ayrımı

Sistemin temel mühendislik prensibi, **görsel anlama işi ile karar/kilit mekanizmasını birbirinden kesin olarak ayırmaktır.**

### Yapay Zeka Modeli ("Göz") Ne Yapar?
Klasik bir yazılım bir fotoğraftaki `B16` sigorta yazısını, kaçak akım rölesinin üzerindeki `~` (AC Tipi) sembolünü, sarı-yeşil topraklama kablosunun faz köprüsü yapıldığını veya priz arkasındaki doğalgaz hortumunu kendi başına okuyamaz. Görsel tarama yeteneğine sahip yapay zeka modeli (Gemini, Claude, GPT, Hermes vb.) fotoğrafa bakar ve yalnızca doğrudan gördüğü fiziksel bulguları standart JSON formatına aktarır. Göremediği veya kapak kapalı olduğu için okuyamadığı her alanı zorunlu olarak `unreadable` bırakır.

### Plugin Aracı ("Güvenlik Kilidi, Standart Hafızası ve Hakem") Ne Yapar?
Aracın içinde yapay zeka yoktur; tamamı deterministik Python kodudur. Görevi yapay zekayı yönetmek, sınırlamak ve doğrulamaktır:

1. **Araç-Güdümlü Dinamik Talimat Üretir:** Herhangi bir yapay zeka araca bağlanıp tesis sınıfını (`konut`, `ticari` veya `endustriyel`) ve fotoğraf türünü (`pano`, `priz`, `sayac_kofre`, `banyo_islak_hacim`, `asma_tavan_buat`, `endustriyel_pano_kompanzasyon`) bildirdiğinde, araç o anda yalnızca o görsele özel adım adım inceleme talimatını ve doldurulacak kesin JSON şablonunu üretir. Böylece yapay zeka vakit kaybetmez, dağılmaz ve hangi model kullanılırsa kullanılsın aynı uzman odakla çalışır.
2. **Konum Kilidini Zorlar (Geofence Gate):** Üretim modunda (`strict`) beyan edilen adres koordinatı ile cihazın GPS konumu Haversine formülüyle ölçülür (`100 m` yarıçap). Konum eşleşmezse araç `LOCATION_MISMATCH` hatasıyla görsel taramayı teknik olarak kilitler. Eşleşirse bodrum veya kapalı kat holünde GPS kopmasına karşı **30 dakikalık imzalı HMAC-SHA256 check-in bileti** üretir. Test aşamasında (`test_bypass`) konum kilidi esnetilir ancak her rapora `TEST_MODE_LOCATION_UNVERIFIED` damgası basılarak test çıktısının saha onaylı sanılması engellenir.
3. **Kanıt Bütünlüğünü Mühürler:** Her fotoğrafın tarayıcıda veya araçta **SHA-256** dijital parmak izi çıkarılır ve rapora işlenir.
4. **Keyfi Puanlamayı ve Hatalı Onayı Engeller:** Tüm veriler `0-100` arası sabit formülle puanlanır ve `KARAR-1..6` hükümlerinden birine bağlanır. Yapay zeka ne kadar iyimser olursa olsun:
   * Aktif elektrik çarpması, yanık kokusu veya kıvılcım varsa tüm analiz durur ve ilk satırda **`KARAR-5` (Acil Enerji Kesme)** verilir.
   * Tek bir kritik kusur (Kategori A: sıfırlama, sarı-yeşil faz köprüsü, banyo 60 cm içi priz, TT sistemde 30 mA RCD yokluğu, şişmiş kondansatör vb.) varsa skor en fazla `45` olabilir ve karar otomatik **`KARAR-3` (RİSKLİ - UZAK DURULMALI)** olur.
   * Yalnız satıcı sözlü beyanı (`K4`) varsa veya pano kapağı kapalı / `K1` cihaz ölçümü eksikse araç asla `GÜVENLİ` demez; **`KARAR-2` (REVİZYON ŞART)** veya **`KARAR-4` (VERİ YETERSİZ)** verir.
   * Yüksek gerilim (`1 kV+`), ATEX patlayıcı ortam veya canlı çalışma talebi gelirse **`KARAR-6` (KAPSAM DIŞI / SEVK)** ile yetkili merciye yönlendirir.

---

## 3. 360 Derece Kapsam (Ev, İş Yeri ve Endüstriyel)

Araç tek bir veri çekirdeğinde (`standards_db.json`) üç farklı ölçeğin Türkiye ve uluslararası standartlarını barındırır:

* **Konut (Ev / Apartman):** Elektrik İç Tesisleri Yönetmeliği (md. 18 dahil), Topraklamalar Yönetmeliği, TS HD 60364-4-41 / 6 / 7-701, TS EN 61008-1 (A Tipi 30 mA / 300 mA selektif RCD), TS 40 Schuko priz, TS HD 308 S2 renk kodları ve EV Wallbox için TS 13912.
* **Ticari / İş Yeri (Ofis, Mağaza, Restoran, Klinik):** İş Ekipmanları Yönetmeliği (yıllık zorunlu EMO kontrolü), Binaların Yangından Korunması Hakkında Yönetmelik (BYKHY, halojen-free kablo, acil aydınlatma), Parafudr (SPD Tip 1+2 / Tip 2) arıza penceresi, 3 faz yük dengeleme ve ticari mutfak IP55/IP65 koruma.
* **Endüstriyel (Fabrika, Atölye, Depo, Makine Parkı):** TS EN 61439 (Tip Testli Pano, kapak topraklama köprüsü), TS EN 60204-1 (Acil Stop, LOTO), IEC 60309 (Kırmızı 400V / Mavi 230V CEE prizler), minimum `10 kA+` TMŞ, yüksük/pabuç düzeni ve kompanzasyon kondansatör güvenliği.

---

## 4. Sahadan Karara 5 Adımlı Kullanım Akışı

1. **Bağlam Açılışı:** Kullanıcı (veya saha uygulaması) adresi, tesis sınıfını (`konut / ticari / endustriyel`) ve şebeke topolojisini (`TT / TN / IT`) girer.
2. **Konum Check-In:** Bina girişinde GPS doğrulaması yapılır (üretimde `strict` 100 m kilidi, testte `test_bypass`).
3. **Odaklanmış Görsel Tarama:** Araç fotoğraf türüne özel talimatı üretir; görsel yapay zeka fotoğrafı okuyup yalnız gerçek `K2` bulguları ve `SHA-256` özetini araca iletir.
4. **Ölçüm Birleştirme (Varsa):** Yetkili elektrikçinin kalibrasyonlu cihazla aldığı `K1` ölçümleri (topraklama Ohm, TN çevrim empedansı $Z_s$, 500V DC Meger MΩ, RCD açma süresi ms) eklenir.
5. **Nihai Rapor:** Sistem ister alım/pazarlık için hızlı **L2 Karar Özeti**, ister uyuşmazlık/gizli ayıp/kurumsal arşiv için **L3 7 Bölümlü Bilirkişi Ön Mütalaası** üretir ve fotoğraftan görülemeyen 5 kör noktayı her zaman şeffaf biçimde listeler.

---

## 5. Yetki ve Güvenlik Sınırı

Bu araç Türkiye ve uluslararası elektrik standartlarına göre hazırlanmış **belgesel ve teknik uzman görüşü** üretir. Resmi mahkeme bilirkişi raporu, EMO/TMMOB periyodik kontrol belgesi, uygunluk sertifikası, tasarım onayı veya enerjili (canlı) çalışma yetkisi yerine geçmez; sahadaki nihai ölçüm ve müdahaleler daima yetkili elektrik mühendisi veya lisanslı elektrikçi tarafından yapılmalıdır.
