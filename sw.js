const CACHE = 'samchimayo-kids-20261231';
const ASSETS = ["./", "./index.html", "./manifest.json", "./privacy.html", "./icons/icon-192.png", "./icons/icon-512.png", "./icons/icon-maskable-192.png", "./icons/icon-maskable-512.png", "./assets/og-image.jpg", "./assets/sfx/back.mp3", "./assets/sfx/correct1.mp3", "./assets/sfx/correct2.mp3", "./assets/sfx/correct3.mp3", "./assets/sfx/drop.mp3", "./assets/sfx/fanfare1.mp3", "./assets/sfx/fanfare2.mp3", "./assets/sfx/fanfare3.mp3", "./assets/sfx/open.mp3", "./assets/sfx/pop1.mp3", "./assets/sfx/pop2.mp3", "./assets/sfx/soft1.mp3", "./assets/sfx/soft2.mp3", "./assets/sfx/sparkle.mp3", "./assets/sfx/tap1.mp3", "./assets/sfx/tap2.mp3", "./assets/sfx/toggle.mp3"];
self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(ASSETS)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', (e) => {
  e.waitUntil(caches.keys().then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', (e) => {
  if (e.request.method !== 'GET') return;
  e.respondWith(
    fetch(e.request).then((res) => {
      const copy = res.clone();
      caches.open(CACHE).then((c) => c.put(e.request, copy)).catch(() => {});
      return res;
    }).catch(() => caches.match(e.request).then((r) => r || caches.match('./index.html')))
  );
});
