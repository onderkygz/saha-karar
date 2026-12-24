# 360 Derece Uygulama Kapsamı ve İlliyet Bağı Sinir Ağı (Causal-Domain Mesh)

Bu doküman, `konut-elektrik-ekspertiz` yeteneğinin hangi gerçek hayat senaryolarında (360 derece) devreye gireceğini ve yerel ekosistemdeki **yalnızca gerçek nedensellik (illiyet bağı) taşıyan** uzman yeteneklerle nasıl domino zinciri kuracağını tanımlar.

---

## 1. 360 Derece Uygulama Senaryoları (8 MECE Kullanım Alanı)

| # | Kullanım Alanı | Tipik Kullanıcı Sinyali | Karar Motoru Modu | Çıktı Türü |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Konut Satın Alma Öncesi Teknik Ekspertiz** | Pano fotoğrafı, ilan bilgisi, usta ölçümü, "bu ev alınır mı?" | L2 Tam Teknik Analiz + Alım Karar Kapısı | 0-100 Risk Skoru, Kat A/B/C, Pazarlık/İptal Kararı |
| **2** | **Tadilat Kabul, Hak Ediş ve Müteahhit Denetimi** | "Elektrikçi işi bitirdi, teslim almadan neye bakayım?", tadilat faturası/fotoğrafı | L2 Kabul Denetimi | Eksik/Kusur Listesi + Ödeme Tutma (Retention) Şartları |
| **3** | **Kiracı / Ev Sahibi Ayıp ve Güvenlik Tespiti** | "Kaçak akım sürekli atıyor", "duşta elektrik çarpıyor", "priz ısınıyor" | L1 Acil Güvenlik Triyajı -> L2 | Acil Enerji Kesme Uyarısı + Sorumluluk Ayrımı (Esaslı Tamirat vs Kullanım) |
| **4** | **Gizli Ayıp ve Tüketici / Hukuki Bilirkişi Ön Raporu** | "Yeni sıfır dairede topraklama/sıfırlama çıktı, müteahhite ihtar/dava açacağım" | L3 Bilirkişi Dosyası | HMK m. 266-287 / TBK m. 219-231 / TKHK m. 8-12 uyumlu teknik ön rapor + UYAP/İhtar devri |
| **5** | **Emlakçı / Satıcı Yazılı Sorgulama ve Pazarlık Dosyası** | "Emlakçıya ne sorayım?", "Revizyon maliyetini fiyattan düşmek istiyorum" | L1/L2 Pazarlık Paketi | 5 Maddelik Yazılı Soru Seti + Kırım/Revizyon Maliyet Kalemleri |
| **6** | **Yangın, Kısa Devre ve Sigorta Hasar Teknik Ön Değerlendirmesi** | "Panodan duman çıktı", "sigorta eksperi geldi", "elektrik kaynaklı yangın" | L3 Teknik İlliyet Analizi | Kök Neden Hipotezi (Sigorta Uyumsuzluğu, CCA, Gevşek Klemens, 300 mA Eksikliği) |
| **7** | **Apartman / Site Yönetimi Ortak Alan ve Sayaç Panosu Denetimi** | "Bina ana panosunda topraklama barası boş", "300 mA yok", "şantiye elektriği" | L2 Bina/Ortak Tesisat Denetimi | Kat Malikleri Kurulu (KMK) Karar ve Revizyon Öncelik Tablosu |
| **8** | **Periyodik Konut Güvenliği ve Yüksek Güçlü Cihaz Hazırlığı** | "İndüksiyon ocak / kurutma / elektrikli araç şarjı (wallbox) bağlatacağım" | L1/L2 Yük Kapasitesi Analizi | Kolon Kesiti, Ana Sigorta, A Tipi RCD ve Bağımsız Linye Uygunluk Kararı |

---

## 2. İlliyet Bağı Sinir Ağı (Domino Zinciri — Diskte Doğrulanmış)

`KR-ILLİYET` kuralı gereği yalnızca doğrudan teknik, hukuki, belge veya teslimat nedenselliği olan yetenekler bağlanır:

```mermaid
flowchart LR
    subgraph G["1. Girdi ve Belge Çıkarımı (Öncül)"]
        O1["macos-turkish-ocr / paddleocr-v3<br>ocr-and-documents"]
        O2["pdf-official / docx-official / xlsx-official"]
    end

    subgraph C["2. Çekirdek Karar Motoru"]
        M["konut-elektrik-ekspertiz (v3.0)<br>Bağımsız Bilirkişi Karar Motoru<br>KEE-ITP v1.0"]
    end

    subgraph A["3. Ardıl Uzman Domino Düğümleri"]
        H1["Hukuki Uyuşmazlık & İhtar<br>tuketici-uyusmazlik-ve-itiraz-uzmani<br>uyap-udf-converter<br>idare-hukuku-ve-yargilama-uzmani"]
        D1["Resmi Rapor & Dosya Üretimi<br>executive-document-engine<br>pdf-official / docx-official / xlsx-official"]
        S1["Canlı Saha Aracı & Gizli Paylaşım<br>spacefast (Dijital-Abi private)<br>google-workspace (gdocs/gsheets/gdrive)"]
        E1["İleri Şema / Devre Analizi (Yalnızca Gerekirse)<br>cad-ecad / gemcad-spice-power"]
    end

    O1 --> M
    O2 --> M
    M --> H1
    M --> D1
    M --> S1
    M -.-> E1
```

### Doğrulanmış Çapraz Yetenek Eşleme Tablosu

| Domino Rolü | Yetenek Adı | Doğrulanmış Disk Yolu | İlliyet Bağı (Ne Zaman Tetiklenir?) |
| :--- | :--- | :--- | :--- |
| **Öncül (OCR)** | `macos-turkish-ocr` / `paddleocr-v3` / `ocr-and-documents` | `~/.gemini/config/skills/macos-turkish-ocr/SKILL.md` | Kullanıcı taranmış topraklama ölçüm raporu, elektrik projesi, EMO periyodik kontrol belgesi veya müteahhit faturası/WhatsApp ekran görüntüsü paylaştığında. |
| **Ardıl (Tüketici/Gizli Ayıp)** | `tuketici-uyusmazlik-ve-itiraz-uzmani` | `~/.gemini/config/skills/tuketici-uyusmazlik-ve-itiraz-uzmani/SKILL.md` | Sıfır veya tadilatlı konutta tespit edilen Kategori A gizli ayıp için müteahhide/satıcıya TKHK/TBK ihtarı, bedel indirimi veya Tüketici Hakem Heyeti/Mahkemesi başvurusu gerektiğinde. |
| **Ardıl (UYAP Dilekçe)** | `uyap-udf-converter` | `~/.gemini/config/skills/uyap-udf-converter/SKILL.md` | Bilirkişi ön raporunun veya delil tespiti dilekçesinin UYAP `.udf` formatına dönüştürülmesi istendiğinde. |
| **Ardıl (İdari Başvuru)** | `idare-hukuku-ve-yargilama-uzmani` | `~/.gemini/config/skills/idare-hukuku-ve-yargilama-uzmani/SKILL.md` | İskan, yapı denetim ihmal şikayeti veya belediye/EDAŞ idari denetim başvurusu gerektiğinde. |
| **Ardıl (Bilirkişi PDF/DOCX)** | `executive-document-engine` / `pdf-official` / `docx-official` / `xlsx-official` | `~/.gemini/config/skills/executive-document-engine/SKILL.md` | Mahkeme, noter ihtarı, alım komitesi veya site yönetimi için görsel kanıtlı resmi PDF/DOCX bilirkişi raporu veya revizyon metraj/maliyet Excel tablosu üretildiğinde. |
| **Ardıl (Canlı Saha Aracı)** | `spacefast` | `~/.agents/skills/spacefast/SKILL.md` | Saha kontrol listesinin veya gizli ekspertiz raporunun port açmadan `Dijital-Abi` altında `private` web linkiyle paylaşılması gerektiğinde. |
| **Ardıl (Bulut Arşiv)** | `google-workspace` | `~/.agents/skills/google-workspace/SKILL.md` | Raporların veya daire karşılaştırma tablosunun Google Drive/Docs/Sheets üzerinde saklanması istendiğinde (`AGY_ACCOUNT` izolasyonu ile). |
| **İsteğe Bağlı (İleri Devre)** | `cad-ecad` / `gemcad-spice-power` | `~/.gemini/config/plugins/cad/skills/cad-ecad` | Yalnızca tek-hat şeması, pano yerleşim çizimi veya arıza/gerilim düşümü simülasyonu talep edildiğinde. |

---

## 3. Kesin Hariç Tutma Sınırı (Anti-Domino / Yasak Bağlantılar)

İlliyet bağı bulunmayan aşağıdaki alanlar **asla** bu yetenekle ilişkilendirilmez:
* Video kurgu, müzik üretimi, 3B oyun/shader, biyoinformatik, kripto/polymarket, sosyal medya pazarlaması, araç kasko sigortası (`kasko-police-analisti` yalnızca motorlu taşıt poliçeleri içindir; konut/DASK poliçesi yerine kullanılmaz).
