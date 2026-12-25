/**
 * Service Worker Kaydı (F2)
 */

export function registerServiceWorker() {
  if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => {
      navigator.serviceWorker
        .register('/sw.js')
        .then((registration) => {
          console.log('Service Worker kaydedildi:', registration.scope);

          // Güncelleme kontrolü
          registration.addEventListener('updatefound', () => {
            const newWorker = registration.installing;
            newWorker.addEventListener('statechange', () => {
              if (newWorker.state === 'installed' && navigator.serviceWorker.controller) {
                // Yeni sürüm hazır, kullanıcıya bildir
                if (confirm('Yeni sürüm mevcut. Yeniden yüklensin mi?')) {
                  newWorker.postMessage({ type: 'SKIP_WAITING' });
                  window.location.reload();
                }
              }
            });
          });
        })
        .catch((error) => {
          console.error('Service Worker kaydedilemedi:', error);
        });
    });
  }
}

/**
 * Çevrimdışı durum kontrolü
 */
export function initOfflineDetection() {
  const offlineBanner = document.getElementById('offlineBanner');

  function updateOnlineStatus() {
    if (offlineBanner) {
      offlineBanner.classList.toggle('hidden', navigator.onLine);
    }
  }

  window.addEventListener('online', updateOnlineStatus);
  window.addEventListener('offline', updateOnlineStatus);
  updateOnlineStatus();
}
