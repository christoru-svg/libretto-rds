// Service worker du livret : rend le site installable et l'ouvre même sans réseau.
// - Fichiers du site : réseau d'abord (on a toujours la dernière version), sinon la copie en cache.
// - SDK Firebase et polices : cache d'abord, mis à jour en arrière-plan.
// - Firestore et la connexion Google ne passent pas par ici : Firestore garde sa propre copie hors ligne.
const V = 'livret-v1';
const SHELL = ['./', 'index.html', 'firebase-config.js', 'firebase-adapter.js', 'icon.png', 'icon-512.png', 'manifest.webmanifest'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(V).then(c => c.addAll(SHELL)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== V).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});

const STATIC = /^https:\/\/(www\.gstatic\.com\/firebasejs\/|fonts\.googleapis\.com\/|fonts\.gstatic\.com\/)/;

self.addEventListener('fetch', e => {
  const r = e.request;
  if (r.method !== 'GET') return;
  const u = new URL(r.url);
  if (u.origin === location.origin) {
    if (u.pathname.endsWith('/import.html') || u.pathname.endsWith('/import.js')) return;
    e.respondWith(fetch(r).then(res => {
      if (res.ok) { const copy = res.clone(); caches.open(V).then(c => c.put(r.mode === 'navigate' ? './' : r, copy)); }
      return res;
    }).catch(() => caches.match(r.mode === 'navigate' ? './' : r, { ignoreSearch: true }).then(m => m || caches.match('./'))));
    return;
  }
  if (STATIC.test(r.url)) {
    e.respondWith(caches.open(V).then(c => c.match(r).then(m => {
      const net = fetch(r).then(res => { if (res.ok || res.type === 'opaque') c.put(r, res.clone()); return res; }).catch(() => m);
      return m || net;
    })));
  }
});
