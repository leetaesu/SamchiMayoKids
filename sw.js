const CACHE = 'samchimayo-kids-20270101-content-screen';
const ASSETS = ["./", "./index.html", "./manifest.json", "./privacy.html", "./icons/icon-192.png", "./icons/icon-512.png", "./icons/icon-maskable-192.png", "./icons/icon-maskable-512.png", "./assets/og-image.jpg", "./assets/sfx/back.mp3", "./assets/sfx/correct1.mp3", "./assets/sfx/correct2.mp3", "./assets/sfx/correct3.mp3", "./assets/sfx/drop.mp3", "./assets/sfx/fanfare1.mp3", "./assets/sfx/fanfare2.mp3", "./assets/sfx/fanfare3.mp3", "./assets/sfx/open.mp3", "./assets/sfx/pop1.mp3", "./assets/sfx/pop2.mp3", "./assets/sfx/soft1.mp3", "./assets/sfx/soft2.mp3", "./assets/sfx/sparkle.mp3", "./assets/sfx/tap1.mp3", "./assets/sfx/tap2.mp3", "./assets/sfx/toggle.mp3", "./assets/characters/bear.webp", "./assets/characters/cat.webp", "./assets/characters/fox.webp", "./assets/characters/panda.webp", "./assets/characters/penguin.webp", "./assets/characters/rabbit.webp", "./assets/icons/art.webp", "./assets/icons/coding.webp", "./assets/icons/english.webp", "./assets/icons/gift.webp", "./assets/icons/hangul.webp", "./assets/icons/hanja.webp", "./assets/icons/life.webp", "./assets/icons/math.webp", "./assets/icons/menu-decor.webp", "./assets/icons/menu-free.webp", "./assets/icons/menu-parent.webp", "./assets/icons/menu-sticker.webp", "./assets/icons/music.webp", "./assets/icons/science.webp", "./assets/icons/sprout.webp", "./assets/icons/star.webp", "./assets/icons/story.webp", "./assets/icons/sun.webp", "./assets/icons/think.webp", "./assets/icons/world.webp"];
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
