/* ============================================================
   Meme Codex — service worker
   ------------------------------------------------------------
   Caching policy, and the reasoning behind each choice:

   · APP SHELL (html/css/js) — precached, then network-first.
     A reference site whose shell is stale is still readable, but
     a stale shell that breaks the new app.js is not. Network
     first means a deploy reaches the reader on the next load.

   · DATA (/data/*.json) — NETWORK ONLY, never cached.
     This is the important one. The corpus, the taxonomy and the
     per-meme records change whenever a new meme is added or a
     correction lands. A cache sitting in front of the data would
     quietly serve old numbers — and on a reference site, a stale
     "first seen: 2013" is a factual error, not a cosmetic one.

   · IMAGES — cache-first, they never change at a given URL.

   Bump CACHE_VERSION on every deploy. The activate handler
   deletes every older cache.
   ============================================================ */

const CACHE_VERSION = 'mc-v3';
const SHELL_CACHE = CACHE_VERSION + '-shell';
const IMAGE_CACHE = CACHE_VERSION + '-img';
const PAGE_CACHE = CACHE_VERSION + '-pages';

const SHELL = [
  '/',
  '/offline.html',
  '/app.js?v=2',
  '/style.css?v=2',
  '/i18n.js?v=1',
  '/manifest.webmanifest'
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(SHELL_CACHE)
      // addAll is atomic: one 404 aborts the whole install. Add
      // individually so a missing optional file cannot brick the SW.
      .then((cache) => Promise.all(
        SHELL.map((url) => cache.add(url).catch(() => null))
      ))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(
        keys
          .filter((k) => k.startsWith('mc-') && k !== SHELL_CACHE && k !== IMAGE_CACHE && k !== PAGE_CACHE)
          .map((k) => caches.delete(k))
      ))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;

  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;   // third-party assets untouched

  // Data is never cached.
  if (url.pathname.startsWith('/data/') || url.pathname.startsWith('/api/')) {
    return;
  }

  // Images: cache-first.
  if (req.destination === 'image' || /\.(png|jpe?g|gif|webp|svg|ico)$/i.test(url.pathname)) {
    event.respondWith(cacheFirst(req, IMAGE_CACHE));
    return;
  }

  // HTML: network-first, cache as fallback, then the offline page.
  if (req.mode === 'navigate' || req.destination === 'document' ||
      url.pathname.endsWith('/') || url.pathname.endsWith('.html')) {
    event.respondWith(networkFirst(req, PAGE_CACHE, '/offline.html'));
    return;
  }

  // Everything else (css, js): stale-while-revalidate.
  event.respondWith(staleWhileRevalidate(req, SHELL_CACHE));
});

async function cacheFirst(req, cacheName) {
  const cache = await caches.open(cacheName);
  const hit = await cache.match(req);
  if (hit) return hit;
  try {
    const res = await fetch(req);
    if (res && res.ok) cache.put(req, res.clone());
    return res;
  } catch (err) {
    const fallback = await cache.match(req);
    if (fallback) return fallback;
    return new Response('', { status: 504, statusText: 'Offline' });
  }
}

async function networkFirst(req, cacheName, offlinePath) {
  const cache = await caches.open(cacheName);
  try {
    const res = await fetch(req);
    if (res && res.ok) cache.put(req, res.clone());
    return res;
  } catch (err) {
    const hit = await cache.match(req);
    if (hit) return hit;
    if (offlinePath) {
      const offline = await caches.match(offlinePath);
      if (offline) return offline;
    }
    return new Response('Offline', { status: 503, statusText: 'Offline' });
  }
}

async function staleWhileRevalidate(req, cacheName) {
  const cache = await caches.open(cacheName);
  const hit = await cache.match(req);
  const network = fetch(req).then((res) => {
    if (res && res.ok) cache.put(req, res.clone());
    return res;
  }).catch(() => null);
  return hit || (await network) || new Response('', { status: 504 });
}
