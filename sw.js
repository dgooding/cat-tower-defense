/* 9 Lives TD service worker — batch3-pwa-daily-endless
   Versioned cache: bump VERSION on deploy so old caches are dropped.
   HTML is network-first (fresh deploys win, cache is the offline fallback);
   static art/fonts/icons are cache-first. No tracking, no push. */
const VERSION = 'catTD-batch3-v1';
const SHELL = [
  '/',
  '/index.html',
  '/tower-defense-game.html',
  '/manifest.webmanifest',
  '/icon-192.png',
  '/icon-512.png',
  '/og.jpg',
  '/cats.webp',
  '/enemies.webp',
  '/fonts/atkinson-400.woff2',
  '/fonts/atkinson-700.woff2',
  '/fonts/lilita-one.woff2',
  '/rooms/room0.webp',
  '/rooms/room1.webp',
  '/rooms/room2.webp',
  '/rooms/room3.webp',
  '/rooms/room4.webp'
];
self.addEventListener('install', e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(SHELL)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k !== VERSION).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== location.origin) return; // counters etc. go straight out
  const isPage = req.mode === 'navigate' || url.pathname.endsWith('.html') || url.pathname === '/';
  if (isPage) {
    e.respondWith(
      fetch(req)
        .then(res => {
          const copy = res.clone();
          caches.open(VERSION).then(c => c.put(req, copy));
          return res;
        })
        .catch(() => caches.match(req, { ignoreSearch: true })
          .then(hit => hit || caches.match('/tower-defense-game.html')))
    );
    return;
  }
  e.respondWith(
    caches.match(req, { ignoreSearch: true }).then(hit =>
      hit || fetch(req).then(res => {
        if (res.ok) {
          const copy = res.clone();
          caches.open(VERSION).then(c => c.put(req, copy));
        }
        return res;
      })
    )
  );
});
