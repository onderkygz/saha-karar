# Eskilik İspti — Arşivlenecek Klasörler

## Açıklama

Aşağıdaki klasörler F0 fazında `_arsiv/` altına taşınacaktır. Taşınmadan önce her klasör için esnekliği ispatlanıyor.

---

## Klasör 1: mobile-app/

| Kanıt | Sonuç |
|-------|-------|
| Son değişiklik tarihi (`stat`) | Dec 23 17:36:03 2026 (unix: 1798036563) |
| Aktif klasörler (`web-app/`, `android-app/`) ile tarih karşılaştırması | `web-app/` Dec 23 23:08:56 2026, `android-app/` Dec 24 17:20:30 2026 — `mobile-app/` en eski klasörlerden biri |
| Referans taraması (`grep -rn mobile-app` aktif kodda, `backend-oracle/app.py`, `Dockerfile`, `saha-karar.service`, CI'da) | [bul — sıfır] — sadece `URUN_TAMAMLAMA_PROMPTU.md:131` ve `ai-channels/antigravity-oracle-bridge.md:6` içinde; `backend-oracle/app.py`, `Dockerfile`, `saha-karar.service`, CI'da SIFIR referans |
| Sunucuda bulunup bulunmadığı (`/opt/saha-karar/` altında mı?) | Hayır — `/opt/saha-karar/` yerel olarak mevcut değil; `DURUM.md` satır 114'e göre sunucuda sadece `backend-oracle`, `plugin`, `web-app` klasörleri var |
| İşlev eşlemesi: `mobile-app/src/api/oracleClient.ts` -> aktif koddaki karşılığı | `oracleClient.ts` (`createMobileSession`, `uploadFieldPhoto`, `submitK1Measurement`, `fetchNarratedReport`) aynı Oracle API uç noktalarını (`/api/v1/sessions`, `/vision/upload`, `/evidence`, `/report`) çağırıyor; karşılığı `android-app/` içindeki `OracleRepository` (`DURUM.md` satır 141) — **Eşleşiyor** |
| `DURUM.md` 8.5 ("Tek Web kaynağı web-app") uyumu | Uygun — `DURUM.md` 5. bölüm satır 131: "Tek Web kaynağı | `web-app/`"; `mobile-app/` web arayüzü kaynağı değil |

**Karar: Arşivlenebilir (eski)**

---

## Klasör 2: tablet-app/

| Kanıt | Sonuç |
|-------|-------|
| Son değişiklik tarihi (`stat`) | Dec 23 17:36:32 2026 (unix: 1798036592) |
| Aktif klasörlerle tarih karşılaştırması | `web-app/` Dec 23 23:08:56 2026, `android-app/` Dec 24 17:20:30 2026 — `tablet-app/` en eski klasörlerden biri |
| Referans taraması (`grep -rn tablet-app`) | [bul — sıfır] — sadece `URUN_TAMAMLAMA_PROMPTU.md:131` ve `ai-channels/antigravity-oracle-bridge.md:6` içinde; aktif kodda SIFIR referans |
| Sunucuda bulunup bulunmadığı | Hayır — `/opt/saha-karar/` yerel olarak mevcut değil; `DURUM.md` satır 114'e göre sunucuda sadece `backend-oracle`, `plugin`, `web-app` var |
| İşlev eşlemesi | `tablet-app/App.tsx` (React Native prototip) — `android-app/` (Kotlin/Native) Android telefon+tablet kaynağı olarak devam ediyor (`DURUM.md` 5. bölüm satır 132: "Tek Android kaynağı"); doğrudan 1:1 kod eşleşmesi yok ama işlevsel kapsam `android-app/` tarafından kapsanıyor — **kısmen benzersiz işlev yok, kapsanmış** |
| `DURUM.md` 8.5 uyumu | Uygun — `tablet-app/` tek Android kaynağı değil; `android-app/` tek Android kaynağı |

**Karar: Arşivlenebilir (eski)**

---

## Klasör 3: web-saha-uygulamasi/

| Kanıt | Sonuç |
|-------|-------|
| Son değişiklik tarihi (`stat`) | Dec 23 19:24:57 2026 (unix: 1798043097) |
| Aktif klasörlerle tarih karşılaştırması | `web-app/` Dec 23 23:08:56 2026, `android-app/` Dec 24 17:20:30 2026 — `web-saha-uygulamasi/` iki aktif kaynaktan eski |
| Referans taraması (`grep -rn web-saha-uygulamasi`) | `DURUM.md` (satır 59, 60, 91, 92, 102, 114, 129), `PROJE_TEKNIK_DOKUMANI_VE_GELISTIRME_SAFHALARI.md:48`, `WEB_TASARIM_KURULUS_ANALIZI.md:67`, `URUN_TAMAMLAMA_PROMPTU.md:131,137`, kendi içindeki dosyalar — aktif kod (`backend-oracle/app.py`, `Dockerfile`, `saha-karar.service`, CI)'da SIFIR referans |
| Sunucuda bulunup bulunmadığı | Hayır — `DURUM.md` satır 114'e göre sunucuda sadece `backend-oracle`, `plugin`, `web-app` var |
| `web-saha-uygulamasi/.spacefast/space.json` yayındaki alana etkisi | `space.json` bir Spacefast Space'e bağlı (`spaceId: spc_9dfd56d623e34fe5ab1177dac2dfdc8c`, `slug: konut-elektrik-ekspertiz`, `liveUrl: https://konut-elektrik-ekspertiz.space.fast/`). Yerel klasörün `_arsiv/` altına taşınması yerel kaynak-kaynak ilişkisini bozabilir; yayındaki Space (space.fast) Spacefast tarafında barındırıldığından yerel klasör taşıması yayındaki canlı alanı doğrudan etkilemez |
| İşlev eşlemesi | Statik konsept HTML (`konseptler/01-premium-teknoloji-390.html`, `02-akilli-saha-390.html`, `03-modern-hizmet-390.html`) — canlı karşılığı `web-app/` (`index.html`, `styles.css`, `app.js`, `DURUM.md` satır 61). Karar "Akıllı Saha (02)" `web-app`'te canlılaşmış. İşlev eşlemesi var ancak `web-saha-uygulamasi` kendi statik kalıyor |
| `DURUM.md` 8.5 uyumu | Uygun — `DURUM.md` 5. bölüm satır 129: "Arşivle / Dondur | `web-saha-uygulamasi/` | Statik konsept, canlı ortam ayrı" |

**Karar: Arşivlenebilir (eski)**
