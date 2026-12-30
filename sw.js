/* 9 Lives TD service worker — batch4-merged-audit-fixes
   VERSION is stamped by deploy.py from the payload hash (__BUILD_HASH__
   placeholder in source) so every deploy drops old caches automatically.
   Pages: network-first with a 2.5s timeout to cache (a hanging connection
   must not hang the game), error responses are never cached, and the
   fallback always returns a real Response.
   Core shell precaches atomically; art/fonts/rooms are best-effort so one
   failed asset can't silently kill offline play. No tracking, no push. */
const VERSION = 'catTD-__BUILD_HASH__';
const CORE = [
  '/tower-defense-game.html',
  '/manifest.webmanifest',
  '/icon-192.png',
  '/icon-512.png',
  '/cats.webp',
  '/enemies.webp'
];
const BEST_EFFORT = [
  '/',
  '/fonts/atkinson-400.woff2',
  '/fonts/atkinson-700.woff2',
  '/fonts/lilita-one.woff2',
  '/rooms/room0.webp',
  '/rooms/room1.webp',
  '/rooms/room2.webp',
  '/rooms/room3.webp',
  '/rooms/room4.webp'
];
const PAGE_TIMEOUT_MS = 2500;

self.addEventListener('install', e => {
  e.waitUntil(
    caches.open(VERSION)
      .then(async c => {
        // cache:'reload' bypasses any stale immutable HTTP cache entries
        await c.addAll(CORE.map(u => new Request(u, { cache: 'reload' })));
        await Promise.all(BEST_EFFORT.map(u =>
          c.add(new Request(u, { cache: 'reload' })).catch(() => {})));
      })
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k !== VERSION).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

function offlinePage() {
  return new Response(
    '<!doctype html><html lang=en><head><meta charset=utf-8>' +
    '<meta name=viewport content="width=device-width,initial-scale=1">' +
    '<title>Offline — 9 Lives</title></head><body style="font-family:sans-serif;text-align:center;padding:3rem">' +
    '<h1>🐱 The cats are offline</h1><p>No connection and no cached game yet. ' +
    'Reconnect once and 9 Lives will play offline after that.</p></body></html>',
    { status: 503, headers: { 'content-type': 'text/html; charset=utf-8' } });
}

async function pageFetch(req) {
  const cache = await caches.open(VERSION);
  const network = fetch(req).then(res => {
    if (res.ok) cache.put(req, res.clone()).catch(() => {});
    return res;
  });
  const timed = Promise.race([
    network,
    new Promise((_, reject) => setTimeout(() => reject(new Error('timeout')), PAGE_TIMEOUT_MS))
  ]);
  try {
    return await timed;
  } catch (err) {
    const hit = await cache.match(req, { ignoreSearch: true })
      || await cache.match('/tower-defense-game.html')
      || await cache.match('/');
    if (hit) return hit;
    try {
      return await network; // slow but real beats a fake offline page
    } catch (err2) {
      return offlinePage();
    }
  }
}

async function assetFetch(req) {
  const cache = await caches.open(VERSION);
  const hit = await cache.match(req, { ignoreSearch: true });
  if (hit) return hit;
  try {
    const res = await fetch(req, { cache: 'reload' });
    if (res.ok) cache.put(req, res.clone()).catch(() => {});
    return res;
  } catch (err) {
    return new Response('', { status: 503, statusText: 'Offline' });
  }
}

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== location.origin) return; // cross-origin goes straight out
  if (url.pathname.startsWith('/api/')) return; // counter API: never cache
  const isPage = req.mode === 'navigate' || url.pathname.endsWith('.html') || url.pathname === '/';
  e.respondWith(isPage ? pageFetch(req) : assetFetch(req));
});
