/* Offline copy. The app and the race data: newest from the network first, saved copy when offline or when the
   network takes more than 4 seconds. Pictures and fonts: saved copy first, they rarely change. */
const APP = 'apex-app', PICS = 'PICTURES', FONTS = 'apex-fonts';
const SHELL = ['./', 'app.js', 'app.css', 'manifest.webmanifest', 'data/f1.json', 'data/maps.json', 'data/faces.json', 'icons/icon-192.png'];

self.addEventListener('install', (e) => {
  self.skipWaiting();
  e.waitUntil(caches.open(APP).then((c) => c.addAll(SHELL)));
});
self.addEventListener('activate', (e) => e.waitUntil((async () => {
  for (const k of await caches.keys()) if (k.startsWith('apex-') && ![APP, PICS, FONTS].includes(k)) await caches.delete(k);
  await self.clients.claim();
  // All pictures (about 5 MB), so that every driver shows up offline too.
  const c = await caches.open(PICS);
  for (const u of ['PICTURE_LIST']) if (!await c.match(u)) await c.add(new Request(u, { cache: 'no-cache' })).catch(() => {});
})()));

async function savedFirst(name, req) {
  const c = await caches.open(name), hit = await c.match(req);
  if (hit) return hit;
  const res = await fetch(req, { cache: 'no-cache' });
  if (res.ok) c.put(req, res.clone());
  return res;
}
async function newestFirst(req) {
  const c = await caches.open(APP);
  const net = fetch(req).then((res) => { if (res.ok) c.put(req, res.clone()); return res; });
  const late = new Promise((ok) => setTimeout(ok, 4000));
  const res = await Promise.race([net, late]).catch(() => null);
  if (res && res.ok) return res;
  return await c.match(req, { ignoreSearch: true }) || net;
}
self.addEventListener('fetch', (e) => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET') return;
  if (/^fonts\.(googleapis|gstatic)\.com$/.test(u.hostname)) return e.respondWith(savedFirst(FONTS, e.request));
  if (u.origin !== location.origin) return;
  e.respondWith(u.pathname.includes('/img/') ? savedFirst(PICS, e.request) : newestFirst(e.request));
});
