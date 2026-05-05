// Guardie Anti Usura — Service Worker v1.0
// Offline-first strategy: cache critical pages and assets

const CACHE_NAME = 'guardie-anti-usura-v1';
const OFFLINE_URL = '/guardie-anti-usura.html';

const PRECACHE_URLS = [
  '/guardie-anti-usura.html',
  '/manifest.json',
];

// Install: precache critical resources
self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then(cache => cache.addAll(PRECACHE_URLS))
      .then(() => self.skipWaiting())
  );
});

// Activate: clean old caches
self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys()
      .then(cacheNames => Promise.all(
        cacheNames
          .filter(name => name !== CACHE_NAME)
          .map(name => caches.delete(name))
      ))
      .then(() => self.clients.claim())
  );
});

// Fetch: network-first with offline fallback
self.addEventListener('fetch', event => {
  if (event.request.method !== 'GET') return;

  // Don't cache Unsplash images (too large, external)
  if (event.request.url.includes('unsplash.com')) return;

  event.respondWith(
    fetch(event.request)
      .then(response => {
        // Cache successful responses
        if (response && response.status === 200) {
          const responseToCache = response.clone();
          caches.open(CACHE_NAME)
            .then(cache => cache.put(event.request, responseToCache));
        }
        return response;
      })
      .catch(() => {
        // Offline: return cached version
        return caches.match(event.request)
          || caches.match(OFFLINE_URL);
      })
  );
});

// Background sync: queue form submissions when offline
self.addEventListener('sync', event => {
  if (event.tag === 'sync-report') {
    event.waitUntil(syncOfflineReports());
  }
});

async function syncOfflineReports() {
  const db = await openDB();
  const reports = await db.getAll('offline-reports');
  for (const report of reports) {
    try {
      await fetch('/api/reports', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(report),
      });
      await db.delete('offline-reports', report.id);
    } catch (e) {
      console.log('Sync failed, will retry:', e);
    }
  }
}

// Push notifications: emergency alerts
self.addEventListener('push', event => {
  const data = event.data?.json() || {};
  const options = {
    body: data.body || 'Aggiornamento da Guardie Anti Usura',
    icon: '/icons/icon-192.png',
    badge: '/icons/icon-72.png',
    tag: 'guardie-notification',
    renotify: true,
    actions: [
      { action: 'call',   title: '📞 Chiama', icon: '/icons/icon-72.png' },
      { action: 'open',   title: '🌐 Apri',   icon: '/icons/icon-72.png' },
    ],
    data: { url: data.url || '/guardie-anti-usura.html' },
  };
  event.waitUntil(
    self.registration.showNotification(
      data.title || '🚨 Guardie Anti Usura',
      options
    )
  );
});

self.addEventListener('notificationclick', event => {
  event.notification.close();
  if (event.action === 'call') {
    clients.openWindow('tel:800000000');
  } else {
    clients.openWindow(event.notification.data.url);
  }
});
