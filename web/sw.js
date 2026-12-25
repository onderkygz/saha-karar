/**
 * Saha Karar Service Worker (F2)
 * PWA çevrimdışı destek, önbellek yönetimi.
 */

const CACHE_NAME = 'saha-karar-v1';
const RUNTIME_CACHE = 'saha-karar-runtime-v1';

// Önbelleğe alınacak statik dosyalar
const STATIC_ASSETS = [
  '/',
  '/index.html',
  '/login.html',
  '/register.html',
  '/dashboard.html',
  '/styles.css',
  '/js/api.js',
  '/js/auth.js',
  '/js/billing.js',
  '/js/documents.js',
  '/js/dashboard.js',
  '/manifest.json'
];

// Çevrimdışı önbelleğe alınmayacak yollar
const NEVER_CACHE = [
  '/api/v1/auth/',
  '/api/v1/kvkk/',
  '/checkout',
  '/payment'
];

/**
 * Kurulum olayı: statik dosyaları önbelleğe al
 */
self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => {
      return cache.addAll(STATIC_ASSETS);
    })
  );
  self.skipWaiting();
});

/**
 * Aktivasyon olayı: eski önbellekleri temizle
 */
self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((cacheNames) => {
      return Promise.all(
        cacheNames.map((cacheName) => {
          if (cacheName !== CACHE_NAME && cacheName !== RUNTIME_CACHE) {
            return caches.delete(cacheName);
          }
        })
      );
    })
  );
  self.clients.claim();
});

/**
 * Fetch olayı: istekleri yakala, stratejiye göre yanıtlla
 */
self.addEventListener('fetch', (event) => {
  const url = new URL(event.request.url);

  // Çevrimdışı önbelleğe alınmayacak yollar
  if (NEVER_CACHE.some(path => url.pathname.startsWith(path))) {
    return; // Doğrudan ağa git
  }

  // Sadece GET isteklerini işle
  if (event.request.method !== 'GET') {
    return;
  }

  event.respondWith(handleFetch(event.request));
});

/**
 * Fetch stratejisi:
 * - Statik dosyalar: Cache First
 * - API istekleri: Network First (çevrimdışıysa cache)
 * - Diğerleri: Stale While Revalidate
 */
async function handleFetch(request) {
  const url = new URL(request.url);

  // API istekleri: Network First
  if (url.pathname.startsWith('/api/')) {
    try {
      const networkResponse = await fetch(request);
      // Başarılı yanıtı önbelleğe al
      if (networkResponse.ok) {
        const cache = await caches.open(RUNTIME_CACHE);
        cache.put(request, networkResponse.clone());
      }
      return networkResponse;
    } catch (error) {
      // Ağ hatası: önbellekten dene
      const cachedResponse = await caches.match(request);
      if (cachedResponse) {
        return cachedResponse;
      }
      // Önbellekte yok: çevrimdışı mesajı
      return new Response(
        JSON.stringify({ error: 'Çevrimdışı. Lütfen bağlantınızı kontrol edin.' }),
        { status: 503, headers: { 'Content-Type': 'application/json' } }
      );
    }
  }

  // Statik dosyalar: Cache First
  const cachedResponse = await caches.match(request);
  if (cachedResponse) {
    return cachedResponse;
  }

  // Önbellekte yok: ağdan al ve önbelleğe ekle
  try {
    const networkResponse = await fetch(request);
    if (networkResponse.ok) {
      const cache = await caches.open(RUNTIME_CACHE);
      cache.put(request, networkResponse.clone());
    }
    return networkResponse;
  } catch (error) {
    // Çevrimdışı ve önbellekte yok
    return new Response('Çevrimdışı', { status: 503 });
  }
}

/**
 * Mesajlaşma: service worker'a komut gönder
 */
self.addEventListener('message', (event) => {
  if (event.data && event.data.type === 'SKIP_WAITING') {
    self.skipWaiting();
  }

  if (event.data && event.data.type === 'CLEAR_CACHE') {
    caches.keys().then((cacheNames) => {
      return Promise.all(
        cacheNames.map((cacheName) => caches.delete(cacheName))
      );
    }).then(() => {
      event.ports[0].postMessage({ success: true });
    });
  }
});
