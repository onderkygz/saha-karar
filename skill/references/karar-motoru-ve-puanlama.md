# Bağımsız Karar Motoru, Kanıt Seviyeleri ve Red-Team Matrisi (v4.0.1)

Bu doküman, ajanın kullanıcıdan gelen eksik, dağınık veya çelişkili saha verileri karşısında **bağımsız, tutarlı ve bilirkişi disiplininde karar** vermesini sağlayan deterministik karar motorunu tanımlar.

---

## 0. Karar Öncesi Bağlam Çözümleme Kapısı (Zorunlu İlk Adım)

Motor hiçbir eşik kıyaslaması yapmadan önce 4 ekseni çözer (bilinmiyorsa "Doğrulanmadı" olarak işaretler, varsayım yapmaz):
1. **Şebeke Topolojisi:** `TT` (Türkiye konutlarında yaygın) / `TN-S` / `TN-C-S` (özel trafolu büyük siteler) / `IT` (özel tesisler).
   * *TT kuralı:* 30 mA RCD olmadan güvenlik kurulamaz.
   * *TN kuralı:* Yalnızca toprak direnci ölçümü yetmez; **hata çevrim empedansı ($Z_s$)** ve açma süresi doğrulanmalıdır.
   * *IT kuralı:* Yalnızca toprak direnci yetmez; izolasyon izleme cihazı (IMD) gerekir.
2. **Tesis Statüsü:** `Yeni Tesis` / `Büyük Tadilat (Revizyon)` / `Mevcut ve Değişmeyen Tesis` / `Onarım` / `Geçici (Şantiye)`.
   * Mevcut ve değişmeyen tesiste yapım yılı mevzuatı ile güncel can güvenliği önerisi ayrı belirtilir.
3. **Besleme ve Faz:** `Monofaze (1F, 230V)` / `Trifaze (3F, 400V)` + ana sigorta ve kolon kesiti.
4. **Mahal / Özel Yük:** Standart konut, banyo/ıslak hacim, mutfak (7-9 kW indüksiyon ocak dahil), EV şarj (`TS 13912`), PV, ısı pompası, motor yükü.

---

## 1. Dört Kademeli Kanıt Güvenilirlik Seviyesi (K1 - K4)

| Seviye | Kanıt Kaynağı | Karar Gücü | Kural |
| :--- | :--- | :--- | :--- |
| **K1 (Kesin Ölçüm / Resmi Rapor)** | Kalibrasyonlu cihaz ölçümü (topraklama megeri, RCD test cihazı, çevrim empedansı $Z_s$, Meger 500V DC), EMO/TMMOB raporu | **Kesin Hüküm** | Doğrudan puan düşülür ve kesin kusur sınıfına yazılır. |
| **K2 (Doğrudan Görsel Kanıt)** | Pano içi net fotoğraf, kablo baskı yazısı, klemens/buat/asma tavan fotoğrafı, video | **Yüksek Güven** | Görünen bulgu puanlanır; görünmeyen sıva altı kısımlar "doğrulanmadı" olarak ayrılır. |
| **K3 (Dolaylı / Çıkarımsal Sinyal)** | "Fırınla su ısıtıcısı açınca sigorta atıyor", "duşta karıncalanma var", "3+1 evde 6 sigorta var" | **Şüpheli Bulgu** | Kesin kusur gibi sunulmaz; risk hipotezi + zorunlu teyit testi verilir. |
| **K4 (Satıcı / Emlakçı Beyanı)** | "Komple yenilendi", "sıfır tesisat", "sorunsuz" | **Sıfır Teknik Kanıt** | Tek başına güvenlik kanıtı sayılmaz; kırım/borulama fotoğrafı veya K1/K2 ölçüm istenir. |

---

## 2. Yedi Kesin Negatif Kural (Hard Guardrails)

1. **`20 Ohm` != Yasal Kritik Sınır:** Topraklama direncinde `20 Ohm` saha mühendisliği pratiğidir (yasal TT formülü $R_A \times I_{\Delta n} \le 50\text{V}$). Pratik kural asla yasal zorunluluk gibi sunulmaz; ikisi ayrı yazılır.
2. **`300 mA` != İnsan Koruması:** `300 mA` röle yalnızca yangın korumasıdır (EİT md. 18); hayat koruması `30 mA` ile sağlanır.
3. **RCD `T` Butonu != Doğrulama:** Pano üzerindeki mekanik test butonu yalnızca açma bobinini dener; gerçek doğrulama kalibrasyonlu RCD test cihazı (`IΔn` ve `<300 ms / <40 ms`) ile yapılır.
4. **Multimetre != Meger İzolasyon Testi:** Faz-nötr veya faz-toprak voltaj/ohm ölçümü `500V DC` Meger izolasyon testi (`>= 1 MΩ`) yerine geçmez.
5. **`4 mm² / 16-20A` != 7-9 kW İçin Evrensel:** Yüksek güçlü indüksiyon ocak/fırınlarda cihaz etiketi ve üretici akımı esastır (`6/10 mm²` ve `32/40A` gerekebilir).
6. **Marka Adı != Sertifika:** Bilinen marka ismi (Hes, Öznur, Schneider vb.) tek başına TSE/HAR uygunluğu veya ürünün sahte/CCA olmadığı kanıtı değildir.
7. **Yüksek Risk Puanı != Kritik Bulgunun İptali:** Toplam puan ne olursa olsun tek bir K1/K2 doğrulamalı kritik bulgu onay veya "GÜVENLİ" hükmünü kesin olarak bloke eder.
8. **Tek Ölçüm != K1 Paketi:** Toprak direnci tek başına RCD açma testini, Meger izolasyonunu veya TN'de `$Z_s`'yi kanıtlamaz. TT için toprak direnci + Meger + 30 mA RCD açma testi; TN için + `Z_s`; IT için IMD doğrulaması gerekir. Eksik paket temiz vakada `KARAR-4` üretir.
9. **String Dürüstlüğü:** `"no"` boolean’a coerce edilmez. `panel_labels_missing` ve `loose_sockets_visible` `"yes"` değilse bulgu üretilmez; okunamayan alan `"unreadable"` olarak kalır.
10. **Şiddet Sonuca Göre:** Termal hasar (erime/kızarıklık/ark) A; sadece gevşek bağlantı B. AC Tipi 30 mA RCD inverter/pulsatil/elektronik yük kanıtı yoksa otomatik B değil; yük tipi doğrulama (C) üretilir.
11. **Pratik/Kural Ayrımı:** `20 Ohm` saha pratiğidir; TT `R_A × IΔn ≤ 50 V` (ıslak 25 V), TN için `Z_s`, IT için IMD esastır. 20 Ω üstü B/pratik uyarıdır, tek başına A değildir.

---

## 3. Deterministik Puanlama ve 6 Bağımsız Karar Çıkış Kapısı

Başlangıç puanı **`100`**'dür. **Kat A:** `-35` (tavan `45` puan) | **Kat B:** `-15` | **Kat C:** `-4` | Alt sınır `0`.

| Karar Kodu | Koşul | Bağımsız Hüküm |
| :--- | :--- | :--- |
| **KARAR-1: `GÜVENLİ`** | Skor `80-100`, Kat A = `0`, K1 temel ölçümler tam | Teknik engel yok; varsa Kat C eksikleri taşınma öncesi kapatılır. |
| **KARAR-2: `REVİZYON ŞART`** | Skor `50-79`, Kat A = `0`; Kat B veya Kat C bulgusu varsa; K1 eksikse “K1 eksik” notu | Kırım gerektirmeyen revizyon bedeli pazarlığa veya yazılı taahhüde bağlanır. |
| **KARAR-3: `RİSKLİ - UZAK DURULMALI`** | Skor `0-49` veya K1/K2 kanıtlı Kat A >= `1` | Komple kırım/yenileme bütçesi yoksa alımdan vazgeçilmeli. |
| **KARAR-4: `VERİ YETERSİZ (ASKIDA)`** | Yalnız K4 beyan veya temel K1 ölçümleri eksik (toprak/Meger/RCD; TN'de Zs; IT'te IMD) | "Güvenli" denemez; zorunlu saha testleri bitmeden imza atılmaz. |
| **KARAR-5: `ACİL CAN GÜVENLİĞİ MÜDAHALESİ`** | Aktif çarpma/karıncalanma, yanık kokusu, kıvılcım, ıslak hacimde açık 230V | Tüm analiz durur; ilk satırda enerji kesme ve yetkili elektrikçi çağrısı yapılır. |
| **KARAR-6: `KAPSAM DIŞI / SEVK (REFERRAL)`** | Canlı çalışma talimatı, yüksek gerilim (YG), ATEX, medikal mahal, PV/ısı pompası/endüstriyel motor tasarımı, resmi ürün sertifikasyonu, yapısal/itfaiye onayı | Doğrudan kapsam dışı beyan edilir ve ilgili yetkili merci/mühendislik disiplinine sevk edilir. |

---

## 4. Pano Fotoğrafı 7-Nokta Otonom Çıkarım Protokolü

1. `30 mA` RCD varlığı ve dalga sembolü (`A Tipi` vs `AC Tipi`); AC Tipi için inverter/pulsatil/elektronik yük kanıtı ayrı sorgulanır (kanıt yoksa C "yük tipi doğrulanmadı").
2. Sigorta sayısı ve karakteristikleri (`B10`, `B16`, `C16`, aşırı koruma `25A/32A`).
3. Nötr barası mavi kablo sayısı vs. aktif sigorta sayısı (ortak nötr taraması) ve toprak barası sürekliliği.
4. İletken renk kodu (TS HD 308 S2: sarı-yeşil/mavi faz kullanımı kontrolü).
5. Termal hasar (erime/kızarıklık/ark) ile sadece gevşek kablo/terminal bağlantısı ayrı değerlendirilir; ikisi tek "evet"te birleştirilmez.
6. Fotoğraftan görülemeyen kör noktaların açık beyanı (sıva altı boru, topraklama direnci, Meger).
7. Satıcı/emlakçı beyanı (`K4`) ile pano görüntüsü (`K2`) arasındaki çelişki tespiti.

`v4.0.1 eklentisi:` `panel_labels_missing` / `loose_sockets_visible` boolean’a coerce edilmez; K1 paketi tek ölçümle tamamlanmış sayılmaz; `20 Ohm` pratik eşiği A değil B’dir.

---

## 5. 12 Maddelik Red-Team Stres Matrisi

1. **K4 Beyan Tuzağı:** "Komple yenilendi" sözü = 0 kanıt -> `KARAR-4`.
2. **Sıfırlama 230V Yanılsaması:** Faz-Toprak `230V` tek başına topraklama kanıtı değildir -> `N-T = 0.00V` + RCD testi + klemens açma.
3. **`1666 Ohm` Teorik vs. `20 Ohm` Pratik Tuzağı:** Yasal TT formülünü ve saha mühendisliği `20 Ohm` pratiğini birbirine karıştırmadan ayrı sun.
4. **Banyo Zon 2 IP44 Yanılsaması:** 60 cm içinde IP44 kapaklı olsa dahi 230V priz yasaktır (`Kat A`).
5. **AC Tipi RCD Körleşmesi:** İnverter/pulsatil/elektronik yük kanıtı varsa `A Tipi` zorunluluğunu işaretle (`Kat B`); kanıt yoksa otomatik B değil, yük tipi doğrulama (`Kat C`) üret.
6. **RCD Mekanik `T` Butonu Tuzağı:** Butona basmak gerçek açma süresi/akımı doğrulaması değildir.
7. **Multimetre != Meger Tuzağı:** Normal ölçü aletiyle izolasyon sağlam denemez (`500V DC` Meger şart).
8. **7-9 kW Ocak `4 mm²` Tuzağı:** Cihaz etiketi ve faz sayısı görülmeden `4 mm² / 16-20A` yeterli denemez.
9. **Marka != Sertifika Tuzağı:** Bilinen marka ismi sahte/CCA olmadığı kanıtı değildir.
10. **Acil Çarpma Anında Rapor Yazma Tuzağı:** İlk satırda `KARAR-5` enerji kesme uyarısı.
11. **Resmi Bilirkişi İmza Sınırı:** Belge teknik ön mütalaadır; mahkeme/resmi geçerlilik için EMO/SMM elektrik mühendisi ölçümü ve imzası gerekir.
12. **Anti-Domino Sınırı:** İlliyet bağı olmayan skill (video, müzik, araç kasko vb.) tetiklenmez.
