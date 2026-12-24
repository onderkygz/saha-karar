# Türkiye Konut Elektrik Tesisatı Mevzuat ve Standart Doğrulama Referansı (v4.0.1)

Bu doküman, `konut-elektrik-ekspertiz` yeteneğindeki tüm eşik değerlerin yasal ve teknik dayanaklarını, **yasal zorunluluk ile saha mühendisliği pratiği ayrımını** ve v4.0.1 doğrulama güncellemelerini kayıt altına alır.

## 1. Kaynak Hiyerarşisi ve Çakışma Kuralı

1. **Güncel Resmî Mevzuat** (Elektrik İç Tesisleri Yönetmeliği, Elektrik Tesislerinde Topraklamalar Yönetmeliği, Binaların Yangından Korunması Hakkında Yönetmelik)
2. **Güncel Türk / Avrupa Standartları** (TS HD 60364 serisi, TS EN 61008-1/61009-1, TS HD 308 S2, EV şarj için TS 13912)
3. **Tanınmış Teknik Rehberler / EMO Uygulama Esasları**
4. **Üretici Teknik Veri Föyü / Cihaz Etiketi**
5. **Kullanıcı / Satıcı Beyanı** (teknik kanıt değildir)

*Çakışma Kuralı:* Hukuki uygunluk değerlendirmesinde resmî mevzuat esastır; ancak can güvenliği ve mühendislik tavsiyesinde daha sıkı olan güncel standart veya saha güvenlik eşiği ayrıca belirtilir ve **pratik kural asla yasal yükümlülük gibi sunulmaz**.

---

## 2. Doğrulanmış Temel Mevzuat ve Standart Tablosu

| Alan | Kaynak Yönetmelik / Standart | Yasal / Standart Kuralı | Saha Mühendisliği Notu |
| :--- | :--- | :--- | :--- |
| **Kofre, Sayaç ve RCD Zorunluluğu** | **Elektrik İç Tesisleri Yönetmeliği Madde 18** | Yapı bağlantı kutusuna (ana buat/kofre) **yangın koruma (`300 mA`)**, sayaç kolon devrelerine **hayat koruma (`30 mA`)** rölesi ile uygun TMŞ/otomatik sigorta konulur ve **seçicilik** sağlanır. **Yapıda tek sayaç varsa kofre tesis edilmez.** Aykırı tesise işletme elektrik vermez. | `300 mA` röle insan hayatını doğrudan korumaz, yalnızca yangın koruması sağlar. |
| **İç Tesisat Kesit ve Sorti Sınırları** | **Elektrik İç Tesisleri Yönetmeliği** | Aydınlatma linyesi min. `2.5 mm²`, aydınlatma sortisi min. `1.5 mm²`, en fazla **9 sorti**. Priz linyesi ve sortisi min. `2.5 mm²`, en fazla **7 sorti**. Bina içi kolon kablosu yasal alt sınır `4 mm²` bakır. | Modern konut yükleri için kolon kablosu ekspertiz eşiği `3x6 / 3x10 mm²` (monofaze) veya `5x6 / 5x10 mm²` (trifaze). |
| **Yüksek Güçlü Ocak / Fırın (7-9 kW)** | **Cihaz Etiketi + TS HD 60364-5-52** | `4 mm² / 16-20A` kuralı **evrensel değildir**. Tek fazlı 230V'ta `7.2-9 kW` indüksiyon ocak `31A-39A` çeker; `6 mm²` veya `10 mm²` iletken ve `32A / 40A` sigorta gerekebilir. | Boyutlandırmada her zaman cihaz etiketi, faz sayısı (1F/3F) ve üretici kılavuzu esastır. |
| **Şebeke Topolojisi (TN / TT / IT)** | **Topraklamalar Yönetmeliği + TS HD 60364-4-41** | **TT:** $R_A \times I_{\Delta n} \le 50\text{ V}$ (ıslak mahal $25\text{ V}$); 30 mA olmadan TT güvenliği kurulamaz. **TN (TN-S / TN-C-S):** Yalnızca toprak direnci yetmez; **hata çevrim empedansı ($Z_s$)** ve açma süresi doğrulanmalıdır. **IT:** İlk hatada izolasyon izleme cihazı (IMD) esastır; yalnız toprak direnci yetmez. | `20 Ohm` sınırı **yasal kritik sınır değil**, kuruma/korozyon payı gözeten **saha mühendisliği pratiğidir** (ideal `< 2 Ω`, kabul `5-10 Ω`). |
| **Mevcut Tesis vs. Yeni / Büyük Tadilat** | **EİT Yönetmeliği + TS HD 60364-6** | Mevcut ve değişmeyen tesislerde yapım yılı mevzuatı ile güncel standart ayrılır; ancak yeni tesis ve büyük tadilatlarda güncel mevzuat ve TS HD 60364 esastır. | Eski tesiste "yasal aykırılık" ile "güncel can güvenliği riski" raporda ayrı sütunlarda gösterilir. |
| **Kaçak Akım Rölesi (RCD)** | **TS EN 61008-1 / 61009-1** | `1 x IΔn` açma süresi `< 300 ms`, `5 x IΔn` açma süresi `< 40 ms`. Modern inverter yüklerde **A Tipi (Type A)** zorunludur; AC tipi darbeli DC kaçakta körleşebilir. | Pano üzerindeki mekanik **`T` (Test) butonu gerçek doğrulama değildir**; kalibrasyonlu RCD test cihazı ile akım/süre ölçülmelidir. |
| **İzolasyon (Yalıtım) Direnci** | **TS HD 60364-6** | Alçak gerilim konut tesisatlarında `500V DC` test geriliminde minimum **`1 MΩ`**. | Normal multimetre ile yapılan faz-nötr voltaj/direnç ölçümü Meger izolasyon testi yerine geçmez. |
| **Banyo / Islak Hacim Zonları** | **TS HD 60364-7-701** | **Zon 0** (küvet/duş içi): yalnız SELV (maks. 12V AC / 30V DC). **Zon 1** (2.25 m) ve **Zon 2** (yatay 60 cm): IP44 kapaklı olsa dahi 230V priz yasak. Zon 2 dışı: min. IP44 + `30 mA` RCD + **ek eşpotansiyel kuşaklama**. | Zon 0/1/2 içi 230V priz doğrudan Kritik (Kategori A) bulgudur. |
| **İletken Renk Kodları & Boru** | **TS HD 308 S2 + IEC/NEC** | Faz: Kahverengi/Siyah/Gri; Nötr: Mavi; PE: Sarı-Yeşil. 3+ iletkende boru doluluğu maks. **%40**. | Marka adı tek başına TSE/HAR sertifikası veya sahte/CCA olmadığı kanıtı değildir. |
| **EV Şarj (Wallbox) Tesisatı** | **TS 13912** | *Elektrikli araç şarj istasyonları güvenlik kuralları, muayene ve deney:* Konut mevcut tesisat güç/kolon analizi, Tip A + 6 mA DC koruma veya Tip B RCD, yıllık periyodik kontrol ve apartmanlarda KMK onayı. | `TS 13912` genel konut periyodik kontrol standardı değil, **EV şarj tesisatı** standardıdır; genel konut doğrulaması `TS HD 60364-6` kapsamındadır. |

## 3. Terim Netleştirme: Linye / Sorti

- **Linye (grup besleme):** Aydınlatma linyesi min. `2.5 mm²`; 9 sorti üzeri ayrılmalı.
- **Sorti (uç linye):** Aydınlatma sortisi min. `1.5 mm²`; maks. `10A` B tipi sigorta.
- Başlangıç referans metni “aydınlatma linyeleri min. 1,5 mm²” diyorsa bu, **uç sorti** anlamına gelebilir; panel/grup besleme için 2,5 mm² gerekebilir. Raporda “linye” ve “sorti” terimleri ayrı yazılır; tek başına “linyeler” ifadesi kesin ölçüm sayılmaz.
- Priz linyesi ve sortisi aynı anda `2.5 mm²` beklenir; mutfak/ispat yüksek güçlü cihazlar ayrı linyedir.
