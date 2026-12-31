# Veltor — 360° Marka Hikayesi ve Halüsinasyonsuz İçerik Metni

> **Durum:** Kilitli v1.0 (Faz D web lansmanı için tek doğruluk kaynağı)
> **Kural:** Bu belgedeki her iddia repoda çalışan kod, mevzuat veritabanı veya doğrulanan mimari ile sınırlıdır. Sahte müşteri logosu, uydurma doğruluk yüzdesi, kurgusal kullanıcı sayısı veya "resmi bilirkişi sertifikası yerine geçer" iddiası **kesinlikle yoktur**.

## 1. Marka Özü
- **Marka:** **Veltor** (`Volt` + `Vector` + `Auditor`)
- **Kategori:** Global, kanıt-öncelikli, deterministik elektrik tesisatı karar motoru.
- **Alt Başlık / Tagline:** *Göz görür. Hakem karar verir.*
- **Tek Cümlelik Değer Önermesi:** Fotoğraftan yalnızca görüneni çıkaran yapay zeka ile mevzuat eşiklerini kodla uygulayan deterministik karar motorunu ayırır; K1 cihaz ölçümü olmadan asla "güvenli" demez.

## 2. Çözdüğümüz 3 Gerçek Saha Problemi
1. **Halüsinasyonlu AI Tahminleri:** Genel sohbet botları sıva altı boruyu, kablo kesitini veya topraklama Ohm değerini fotoğraftan uydurabilir ve aynı görsele her seferinde farklı sonuç verebilir. Veltor'da **Göz** (görsel model) yalnızca gördüğünü `K2` JSON olarak yazar; göremediği her alanı `unreadable` bırakır.
2. **Sahte veya Başka Adrese Ait Kanıt Riski:** Veltor üretim modunda (`strict`) **100 m Haversine geofence** ve **30 dakikalık HMAC-SHA256 check-in bileti** uygular; her yüklenen fotoğraf `SHA-256` dijital parmak iziyle kaydedilir.
3. **K1 Ölçümü Olmadan Hatalı Onay:** **Hakem** (deterministik Python karar motoru) `K1` kalibrasyonlu cihaz ölçümleri (topraklama direnci Ohm, Meger izolasyon MΩ, RCD açma sonucu, `Zs` / `IMD`) girilmeden asla `KARAR-1 (GÜVENLİ)` üretmez.

## 3. Global ve Yerel Standart Çerçevesi
- **Türkiye ve Uluslararası Referans Tabanı (`standards_db.json`):** `TS HD 60364`, `TS 40`, Elektrik İç Tesisleri Yönetmeliği (EİT) maddeleri ve şebeke topolojisine (`TT` / `TN` / `IT`) göre koşullu doğrulama.
- **Yetki Sınırı (Her Sayfada Korunur):** Veltor belgesel ve teknik uzman karar destek aracıdır. Resmi mahkeme bilirkişi raporu, EMO/TMMOB periyodik kontrol belgesi, uygunluk sertifikası veya canlı çalışma yetkisi değildir. Sahadaki nihai ölçüm ve müdahale yetkili elektrik mühendisi veya lisanslı elektrikçi tarafından yapılır.

## 4. Sayfa Bazlı Metin Haritası
| Sayfa | Ana Mesaj (H1) | Birincil Aksiyon |
|---|---|---|
| `index.html` | **Tahmin etmeyen elektrik tesisatı karar motoru.** | `30 Günlük Beta'ya Katıl` (`/register.html`) |
| `mimari.html` | **Göz görür. Hakem karar verir.** | `Canlı Paneli Aç` (`/login.html`) |
| `roller.html` | **Her saha rolü için aynı kanıt, doğru derinlik.** | `Paketleri İncele` (`/pricing.html`) |
| `guvenlik-mevzuat.html` | **Konum kilitli, izlenebilir, KVKK rızalı mimari.** | `Beta Hesabı Oluştur` (`/register.html`) |
| `pricing.html` | **Ücretsiz beta ile başla. İhtiyacına göre ölçeklen.** | `Ücretsiz Başla` (`/register.html`) |

## 5. 6 Deterministik Karar Kodu
| Kod | Kısa Ad | Deterministik Kural Özeti |
|---|---|---|
| `KARAR-1` | Güvenli | Yalnızca yeterli `K1` cihaz ölçümü ve `K2` görsel kanıtıyla, kritik kusur yokken üretilir. |
| `KARAR-2` | Revizyon Şart | Tespit edilen eksikler giderilip yeniden doğrulama gerekir. |
| `KARAR-3` | Riskli | Yüksek can ve mal güvenliği riski; işlem/alım öncesi uzak durulmalıdır. |
| `KARAR-4` | Veri Yetersiz | Eksik `K1` ölçümü veya okunamayan `K2` alanları nedeniyle karar kilitlenir. |
| `KARAR-5` | Acil Enerji Kesme | Aktif çarpılma, yanık kokusu, kıvılcım veya ıslak hacimde açık 230V varsa akış anında durur. Ödeme duvarından muaftır. |
| `KARAR-6` | Kapsam Dışı / Sevk | Uzmanlık veya kapsam sınırı dışındaki vakalar yetkili kuruma sevk edilir; sayısal puan gizlenir. |

## 6. Bilinçli Olarak Hariç Tutulan İddialar (Sıfır Halüsinasyon)
- Uydurma "X bin kullanıcı", "X milyar pano", "%99.9 doğruluk" iddiaları yok.
- Uydurma kurumsal müşteri logoları yok.
- Canlı ödeme/POS veya resmi Google Play mağaza rozeti iddiası yok (`sandbox` / test durumu dürüstçe belirtilir).
