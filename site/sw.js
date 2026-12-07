// 圏外でも開けるように、最後に取れたページとポスターを残す
const C = 'movielog-3', P = 'movielog-posters-1';
self.addEventListener('install', e => e.waitUntil(caches.open(C).then(c => c.addAll(['./', 'movies.json', 'sync.json', 'theaters.json', 'icon-v3-180.png'])).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('movielog-') && k !== C && k !== P).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  const r = e.request, u = new URL(r.url);
  if (r.method !== 'GET') return;
  if (u.origin === location.origin) {
    e.respondWith(fetch(r).then(res => {
      if (res.ok) { const k = res.clone(); e.waitUntil(caches.open(C).then(c => c.put(r, k))); }
      return res;
    }).catch(async () => (await caches.match(r, { ignoreSearch: true })) || Response.error()));
  } else if (r.destination === 'image') {
    e.respondWith(caches.match(r).then(hit => hit || fetch(r).then(res => {
      if (res.ok || res.type === 'opaque') { const k = res.clone(); e.waitUntil(caches.open(P).then(c => c.put(r, k)).catch(() => {})); }
      return res;
    })));
  }
});
