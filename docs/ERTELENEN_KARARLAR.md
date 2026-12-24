# Ertelenen Kararlar

| ID | Konu | Test aşaması (ücretsiz) | Üretimde gereken | Tetikleyici |
|:---|:---|:---|:---|:---|
| EK-01 | Alan adı | `sslip.io` | Kurumsal `.com.tr` / `.com` alan adı | İlk gerçek müşteri öncesi |
| EK-02 | E-posta gönderimi | Ücretsiz katman işlemsel e-posta sağlayıcısı (tek gönderici doğrulamalı) veya test SMTP; yerelde Mailpit | Kendi alan adıyla SPF/DKIM/DMARC doğrulanmış gönderim | EK-01 ile birlikte |
| EK-03 | Ödeme | iyzico sandbox (veya eşdeğer test modu) | Canlı üye işyeri sözleşmesi, canlı anahtarlar, fatura/e-arşiv entegrasyonu | Ücretli satış başlamadan |
| EK-04 | Google Play | APK doğrudan dağıtım | Play Console hesabı (tek seferlik ücret, kimlik doğrulama, yeni kişisel hesaplarda kapalı test şartı; güncel kurallar yayın öncesi doğrulanacak) | Genel kullanıcıya açılış |
| EK-05 | Android uygulama içi ödeme | Ödeme yalnız web'de, Android'de mevcut aboneliğin kullanımı | Google Play ödeme politikasına uygun model (Play Billing veya politikanın izin verdiği alternatif); yayın öncesi güncel politika doğrulanacak | EK-04 ile birlikte |
| EK-06 | iOS | Mobil web | Native iOS veya çapraz platform uygulama + Apple Developer hesabı | Talep doğrulanınca |
| EK-07 | Veritabanı ve yedek | VM içi PostgreSQL + günlük yerel/Object Storage yedek | Yönetilen veritabanı veya replikasyonlu kurulum, felaket kurtarma | Kullanıcı sayısı veya veri hacmi eşiği |
| EK-08 | Dosya saklama | OCI Object Storage Always Free kotası | Ücretli kota ve yaşam döngüsü kuralları | Kota %70 dolduğunda |
| EK-09 | Vision API | Ücretsiz/deneme kotaları | Ücretli kota, maliyet izleme | Kota uyarısı |
| EK-10 | Hukuki metinler | Taslak KVKK, mesafeli satış, üyelik sözleşmesi | Avukat onaylı metinler, VERBİS değerlendirmesi | Ücretli satış başlamadan |
| EK-11 | Mesleki belge doğrulama | Admin manuel inceleme | Kurum/oda doğrulama entegrasyonu (varsa) | Başvuru hacmi artınca |
