# Önizleme denetimi

CDNM · L6_DEPLOY_QA  
En kısa kanal · `level_1_mcp`

1. **Bilgi yükleme ve durum analizi.** Bu projeye ait 01–04 kayıtlarını oku, hedefi ve yetkiyi sınırla. netlify-project-services-reader ile proje kimliğini, netlify-deploy-services-reader ile mevcut önizlemeyi doğrula.
2. **Orkestrasyon ve uzman yürütme.** netlify-open-deployments üzerinden doğru önizlemeyi incele. Önce ana rotayı, sonra alt rotaları denetle. Canlı yayın için ayrı açık yetki gerekir.
3. **Çok katmanlı doğrulama.** netlify-observability-services-reader bulgularını rota yanıtı ve iki genişlikteki görüntüyle karşılaştır.
4. **Öğrenim seti güncellemesi.** Yetki varsa tarih, sürüm ve tekrarlanabilir kanıtla ilgili kaydı güncelle. Sınanmayan çözümü öneri olarak tut.

## Estetik Tercüme · design-master

Kompozisyonu, ritmi, kontrastı ve tipografiyi ölç. Etkileşimin odağı nasıl yönlendirdiğini açıkla. Bağlama uygun ilkeyi yüzeyi kopyalamadan soyutla. Kendi proje diline uyarla ve şu iki soruyla sına.

- Mobilde ana eylem görünür mü?
- Yazı yüklenince düzen kayıyor mu?
