/* Offline-only shell: no customer data, PDF, app page, API or websocket cached. */
const CACHE = 'ontera-mobile-public-v5.0.0';
const OFFLINE = '/pwa/offline.html';
const PUBLIC = [OFFLINE, '/pwa/icon-192.png', '/pwa/icon-512.png', '/pwa/icon-maskable-512.png', '/pwa/apple-touch-icon.png'];
self.addEventListener('install', event => {
  event.waitUntil((async () => {
    const cache = await caches.open(CACHE);
    await cache.addAll(PUBLIC);
    await self.skipWaiting();
  })());
});
self.addEventListener('activate', event => {
  event.waitUntil((async () => {
    for (const key of await caches.keys()) {
      if (key.startsWith('ontera-mobile-public-') && key !== CACHE) await caches.delete(key);
    }
    await self.clients.claim();
  })());
});
self.addEventListener('fetch', event => {
  const request = event.request;
  const url = new URL(request.url);
  if (request.method === 'GET' && url.origin === self.location.origin &&
      PUBLIC.includes(url.pathname) && !url.search) {
    event.respondWith((async () => {
      const cache = await caches.open(CACHE);
      return (await cache.match(url.pathname)) || fetch(request);
    })());
    return;
  }
  // Never intercept POST requests, download URLs, websocket/Streamlit API
  // requests, external signers, or documents. Only a root page navigation
  // can fall back to a public offline notice. A successful response is never cached.
  if (request.method !== 'GET' || request.mode !== 'navigate' ||
      url.origin !== self.location.origin || url.pathname !== '/') return;
  event.respondWith((async () => {
    try { return await fetch(request, {cache: 'no-store'}); }
    catch {
      const page = await caches.match(OFFLINE);
      return page || new Response('ONTERA — SEM CONEXÃO. REABRA COM INTERNET.',
          {status:503,headers:{'Content-Type':'text/plain; charset=utf-8','Cache-Control':'no-store'}});
    }
  })());
});
