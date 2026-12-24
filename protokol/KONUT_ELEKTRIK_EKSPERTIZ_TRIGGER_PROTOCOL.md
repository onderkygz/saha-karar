# KONUT ELEKTRİK TESİSATI EKSPERTİZ VE BİLİRKİŞİ OTONOM TETİKLEME PROTOKOLÜ (KEE-ITP v1.0)

**Dayanak Kanonlar:** `KR-KANON.md` (`KR-NIYET-YETENEK`, `KR-YETENEK-ENTEGRASYON`, `KR-DERIN-DOGRULAMA`, `KR-ILLİYET`, `KR-KANIT`, `KR-YEREL-KATALOG-ONCE`), `SKILL_ROUTING_PROTOCOL.md`
**Çekirdek Yetenek:** `konut-elektrik-ekspertiz` (`/Users/macbook-onderkygz/.gemini/config/skills/konut-elektrik-ekspertiz/SKILL.md` + 4 referans modülü)
**Canlı Saha Kontrol Aracı (Gizli Spacefast):** `https://konut-elektrik-ekspertiz.space.fast/` (`spc_9dfd56d623e34fe5ab1177dac2dfdc8c`, `Dijital-Abi` takımı `private`)
**Kapsam:** Antigravity ve `~/.agents/` ekosistemindeki tüm ajan oturumları

---

## 1. YÖNETİCİ ÖZETİ (BLUF) VE SMART BAŞARI EŞİKLERİ

Bu protokol, `konut-elektrik-ekspertiz` yeteneğini pasif bir bilgi tabanından çıkarıp **bağımsız karar veren bilirkişi motoruna** dönüştürür. Kullanıcı bir daire fotoğrafı, ölçüm sonucu, emlakçı beyanı, tadilat faturası, elektrik çarpması/sigorta atması şikayeti veya gizli ayıp uyuşmazlığı getirdiğinde ajan otomatik olarak doğru seviyeyi (`L0` - `L3`) seçer, kanıt güvenilirliğini (`K1` - `K4`) etiketler, sert veto kapılarını işletir ve yalnızca gerçek illiyet bağı bulunan uzman yetenekleri zincire bağlar.

| SMART Boyutu | Tanım ve Kabul Eşiği |
| :--- | :--- |
| **Specific (Özgül)** | Türkiye standartlarına göre konut elektrik tesisatı teknik ekspertizi, 8 kullanım alanı, L0-L3 karar seviyeleri, K1-K4 kanıt hiyerarşisi ve doğrulanmış çapraz yetenek domino zinciri. |
| **Measurable (Ölçülebilir)** | (1) Tüm çapraz yetenek yolları diskte `SKILL.md` varlığıyla kanıtlı (%0 hayalet referans); (2) her girdi L0-L3 seviyelerinden tam 1 tanesine ve `KARAR-1..5` hükümlerinden tam 1 tanesine düşer (%100 MECE); (3) K4 beyanla `GÜVENLİ` kararı verilme oranı %0; (4) aktif çarpma/yangın riskinde `KARAR-5` acil uyarı oranı %100. |
| **Achievable (Uygulanabilir)** | Sıfır ek bağımlılık; yerel `konut-elektrik-ekspertiz` yeteneği, OCR/hukuk/belge/Spacefast yetenekleri ve canlı çevrimdışı kontrol listesiyle doğrudan çalışır. |
| **Relevant (İlgili)** | Konut alımı, tadilat kabulü, kiracı güvenliği, gizli ayıp ihtarı ve apartman ortak tesisat kararlarında can güvenliği ve mali kayıp riskini somut veriye bağlar. |
| **Time-bound (Zaman Sınırlı)** | L0 pasif refleks 0 ek tur; L1 acil güvenlik/tekil soru 1 yanıt; L2 tam ekspertiz analizi tek oturumda; L3 bilirkişi ön raporu + hukuki/PDF teslimatı teyitli tek akışta tamamlanır. |

---

## 2. MECE 4-SEVİYELİ OTONOM TETİKLEME TAKSONOMİSİ (L0 - L3)

```mermaid
flowchart TD
    IN["Konut / Pano / Tadilat / Arıza / Gizli Ayıp Girdisi"] --> Q0{"Aktif çarpma, kıvılcım, yanık kokusu<br>veya ıslak hacimde açık 230V var mı?"}
    Q0 -- EVET --> EM["KARAR-5: ACİL CAN GÜVENLİĞİ UYARISI<br>İlk satırda enerjiyi kes + yetkili elektrikçi"]
    Q0 -- HAYIR --> Q1{"Gizli ayıp davası, noter ihtarı, delil tespiti,<br>yangın/sigorta illiyeti veya resmi PDF/DOCX bilirkişi dosyası mı?"}
    Q1 -- EVET --> L3["L3: Bilirkişi Ön Raporu & Hukuki/PDF Domino<br>bilirkisi-rapor-sablonu.md -> OCR/Hukuk/PDF/UYAP/Spacefast"]
    Q1 -- HAYIR --> Q2{"Pano fotoğrafı, usta ölçümü, yük testi sonucu<br>veya satın alma/tadilat kabul kararı mı?"}
    Q2 -- EVET --> L2["L2: Tam Bağımsız Karar Motoru (Bölüm 5 Şablonu)<br>K1-K4 Kanıt -> 0-100 Skor -> KARAR-1..4 -> Son Test"]
    Q2 -- HAYIR --> Q3{"Tekil standart sorusu, cihaz ekleme (ocak/klima/wallbox)<br>veya emlakçıya sorulacak sorular mı?"}
    Q3 -- EVET --> L1["L1: Hızlı Teknik Triyaj & Standart Yanıtı<br>Tek kesin eşik + mevzuat dayanağı + saha linki"]
    Q3 -- HAYIR --> Q4{"Kullanıcı genel konut alımı, tadilat bütçesi veya<br>ev incelemesi konuşuyor ama elektriği sormadı mı?"}
    Q4 -- EVET --> L0["L0: Pasif Refleks (0 Ek Tur)<br>Tek satırda pano/RCD/topraklama kontrolünü hatırlat"]
    Q4 -- HAYIR --> NOOP["Tetikleme Gerekmez"]
```

---

## 3. 2x2 ÖNCELİKLENDİRME MATRİSİ (ETKİ x ACİLİYET)

| Çeyrek | Kapsam | Örnek Bulgular | Ajan Davranışı |
| :--- | :--- | :--- | :--- |
| **Çeyrek 1: Yüksek Risk / Acil (Derhal Durdur)** | Can güvenliği ve yangın veto kapıları | Aktif çarpma, sıfırlama + nötr kopukluğu, Banyo Zon 0/1/2 prizi, `>20 Ohm` topraklama, `<1 MΩ` Meger, 30 mA RCD testte atmaması | İlk satırda `KARAR-5` veya `KARAR-3 (RİSKLİ)` hükmü; alım/kullanım durdurma. |
| **Çeyrek 2: Yüksek Risk / Planlı (Pazarlık & Revizyon)** | Geri döndürülebilir ama maliyetli eksikler | `4 mm²` kolon, 30 mA RCD eksik/AC Tipi, 300 mA selektif RCD yok, asma tavan açık ek, renk kodu ihlali | `KARAR-2 (REVİZYON ŞART)`; kalem bazlı revizyon ve fiyat indirimi stratejisi. |
| **Çeyrek 3: Düşük Risk / Hızlı Çözüm** | Basit şalt ve mekanik düzenlemeler | `1.5 mm²` hatta `16A` sigorta (B10 değişimi), etiket eksikliği, gevşek priz/klemens | `KARAR-1` veya `KARAR-2` altında taşınma öncesi 1 günlük elektrikçi listesi. |
| **Çeyrek 4: Bilgi Boşluğu (Kanıtsız Beyan)** | Emlakçı/satıcı sözlü iddiaları | "Komple yenilendi", "hiç sorun çıkmadı", kapalı pano fotoğrafı | `KARAR-4 (ASKIDA)`; beyanı sıfır kanıt say, zorunlu K1/K2 testini emret. |

---

## 4. ÇAPRAZ YETENEK İLLİYET ZİNCİRİ VE RED-TEAM KONTROLÜ

* **Doğrulanmış İlliyet Zinciri:** `references/illiyet-bagi-ve-360-kapsam.md` içindeki 8 kullanım alanı ve doğrulanmış öncül (`macos-turkish-ocr`, `paddleocr-v3`, `ocr-and-documents`) + ardıl (`tuketici-uyusmazlik-ve-itiraz-uzmani`, `uyap-udf-converter`, `idare-hukuku-ve-yargilama-uzmani`, `executive-document-engine`, `pdf-official`, `docx-official`, `xlsx-official`, `spacefast`, `google-workspace`, isteğe bağlı `cad-ecad`/`gemcad-spice-power`) düğümleri.
* **10 Maddelik Red-Team Stres Matrisi:** `references/karar-motoru-ve-puanlama.md` Bölüm 4'te sabitlenmiştir; ajan her L2/L3 kararından önce ilgili tuzaklara (sıfırlama 230V yanılsaması, `1666 Ohm` teorik tuzak, Zon 2 içi IP44 yanılsaması, AC Tipi RCD körleşmesi, K4 beyan tuzağı, resmi bilirkişi imza sınırı) karşı kendi çıktısını denetler.
