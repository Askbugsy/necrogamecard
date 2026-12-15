// Service worker for the Blades of the Crown site (PWA).
// Keeps the app shell available offline. Cross-origin requests (Munda Manager)
// are never cached, so live data is always fetched fresh.
const CACHE = 'blades-shell-v1';
const SHELL = [
  './',
  'index.html',
  'team/index.html',
  'tactics.html',
  'campaigns.html',
  'reference.html',
  'n23.html',
  'crawl.html',
  'manifest.webmanifest',
  'icon-192.png',
  'icon-512.png',
  'apple-touch-icon.png',
  'images/gangcrest.jpeg'
];

self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE).then(cache =>
      Promise.all(SHELL.map(p => cache.add(new URL(p, self.registration.scope)).catch(() => null)))
    ).then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', event => {
  const req = event.request;
  const url = new URL(req.url);
  if (req.method !== 'GET' || url.origin !== self.location.origin) return;

  const isPage = req.mode === 'navigate' || url.pathname.endsWith('.html') || url.pathname.endsWith('/');
  const isData = url.pathname.includes('/data/');

  if (isPage || isData) {
    // Network first, so updates appear as soon as you are online; cache when offline
    event.respondWith(
      fetch(req).then(res => {
        if (res.ok) caches.open(CACHE).then(c => c.put(req, res.clone()));
        return res;
      }).catch(() => caches.match(req).then(r => r || caches.match(new URL('index.html', self.registration.scope))))
    );
    return;
  }

  // Images and other static files: cache first, then fill the cache
  event.respondWith(
    caches.match(req).then(cached => cached || fetch(req).then(res => {
      if (res.ok) caches.open(CACHE).then(c => c.put(req, res.clone()));
      return res;
    }))
  );
});
