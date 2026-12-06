const CACHE_NAME = 'bhagavad-gita-slokas-v3.0-sattva-1';
const ASSETS_TO_CACHE = [
  './',
  './index.html',
  './styles.css',
  './app.js',
  './memory.js',
  './studio.js',
  './shlokas-data.js',
  './manifest.json',
  './icons/icon-192.png',
  './icons/icon-512.png',
  './icons/apple-touch-icon.png',
  './icons/icon.svg',
  './fonts/noto-sans-devanagari-devanagari-400-normal.woff2',
  './fonts/noto-sans-devanagari-devanagari-600-normal.woff2',
  './fonts/noto-serif-devanagari-devanagari-600-normal.woff2'
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => {
      return cache.addAll(ASSETS_TO_CACHE);
    })
  );
  self.skipWaiting();
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(
        keys.filter((key) => key.startsWith('bhagavad-gita-slokas-') && key !== CACHE_NAME).map((key) => caches.delete(key))
      )
    )
  );
  self.clients.claim();
});

self.addEventListener('fetch', (event) => {
  if (event.request.method !== 'GET' || !event.request.url.startsWith(self.registration.scope)) return;

  event.respondWith((async () => {
    const cache = await caches.open(CACHE_NAME);
    const cached = await cache.match(event.request);
    if (cached) return cached;
    try {
      return await fetch(event.request);
    } catch (error) {
      if (event.request.mode === 'navigate') {
        const url = new URL(event.request.url);
        const scope = new URL(self.registration.scope);
        if (url.pathname === scope.pathname || url.pathname === scope.pathname + 'index.html') {
          const shell = await cache.match('./index.html');
          if (shell) return shell;
        }
      }
      throw error;
    }
  })());
});
