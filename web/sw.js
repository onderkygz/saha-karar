/**
 * Veltor Service Worker (F2 + Faz D2)
 * PWA çevrimdışı destek, önbellek yönetimi.
 */

const CACHE_NAME = 'veltor-v4';
const RUNTIME_CACHE = 'veltor-runtime-v4';

// Önbelleğe alınacak statik dosyalar
const STATIC_ASSETS = [
  '/',
  '/index.html',
  '/mimari.html',
  '/roller.html',
  '/guvenlik-mevzuat.html',
  '/pricing.html',
  '/login.html',
  '/register.html',
  '/dashboard.html',
  '/landing.css',
  '/styles.css',
  '/assets/veltor-logo.svg',
  '/assets/veltor-logo-512.png',
  '/assets/images/hero-panel-3d.jpg',
  '/assets/images/geofence-dome-3d.jpg',
  '/assets/images/saha-mobile-scan.jpg',
  '/icons/icon-192.png',
  '/icons/icon-512.png',
  '/js/landing-sim.js',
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

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(STATIC_ASSETS))
  );
  self.skipWaiting();
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((cacheNames) =>
      Promise.all(
        cacheNames.map((cacheName) => {
          if (cacheName !== CACHE_NAME && cacheName !== RUNTIME_CACHE) {
            return caches.delete(cacheName);
          }
          return undefined;
        })
      )
    )
  );
  self.clients.claim();
});

self.addEventListener('fetch', (event) => {
  const url = new URL(event.request.url);
  if (NEVER_CACHE.some((path) => url.pathname.startsWith(path))) {
    return;
  }
  if (event.request.method !== 'GET') {
    return;
  }
  event.respondWith(handleFetch(event.request));
});

async function handleFetch(request) {
  const url = new URL(request.url);
  if (url.pathname.startsWith('/api/')) {
    try {
      const networkResponse = await fetch(request);
      if (networkResponse.ok) {
        const cache = await caches.open(RUNTIME_CACHE);
        cache.put(request, networkResponse.clone());
      }
      return networkResponse;
    } catch (error) {
      const isMutableDoc =
    request.mode === 'navigate' ||
    url.pathname.endsWith('.html') ||
    url.pathname.endsWith('.css') ||
    url.pathname.endsWith('.js');

  if (isMutableDoc) {
    try {
      const networkResponse = await fetch(request);
      if (networkResponse.ok) {
        const cache = await caches.open(CACHE_NAME);
        cache.put(request, networkResponse.clone());
      }
      return networkResponse;
    } catch (error) {
      const cachedResponse = await caches.match(request);
      if (cachedResponse) {
        return cachedResponse;
      }
      return new Response('Çevrimdışı', { status: 503 });
    }
  }

  const cachedResponse = await caches.match(request);
      if (cachedResponse) {
        return cachedResponse;
      }
      return new Response(
        JSON.stringify({ error: 'Çevrimdışı. Lütfen bağlantınızı kontrol edin.' }),
        { status: 503, headers: { 'Content-Type': 'application/json' } }
      );
    }
  }

  const isMutableDoc =
    request.mode === 'navigate' ||
    url.pathname.endsWith('.html') ||
    url.pathname.endsWith('.css') ||
    url.pathname.endsWith('.js');

  if (isMutableDoc) {
    try {
      const networkResponse = await fetch(request);
      if (networkResponse.ok) {
        const cache = await caches.open(CACHE_NAME);
        cache.put(request, networkResponse.clone());
      }
      return networkResponse;
    } catch (error) {
      const cachedResponse = await caches.match(request);
      if (cachedResponse) {
        return cachedResponse;
      }
      return new Response('Çevrimdışı', { status: 503 });
    }
  }

  const cachedResponse = await caches.match(request);
  if (cachedResponse) {
    return cachedResponse;
  }

  try {
    const networkResponse = await fetch(request);
    if (networkResponse.ok) {
      const cache = await caches.open(RUNTIME_CACHE);
      cache.put(request, networkResponse.clone());
    }
    return networkResponse;
  } catch (error) {
    return new Response('Çevrimdışı', { status: 503 });
  }
}

self.addEventListener('message', (event) => {
  if (event.data && event.data.type === 'SKIP_WAITING') {
    self.skipWaiting();
  }
  if (event.data && event.data.type === 'CLEAR_CACHE') {
    caches.keys().then((cacheNames) =>
      Promise.all(cacheNames.map((cacheName) => caches.delete(cacheName)))
    ).then(() => {
      event.ports[0].postMessage({ success: true });
    });
  }
});
