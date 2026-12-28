const CACHE_NAME = 'bhagavad-gita-slokas-v4.5-sattva-1';
const ASSETS_TO_CACHE = [
  './',
  './index.html',
  './styles.css',
  './app.js',
  './memory.js',
  './pada.js',
  './pacer.js',
  './studio.js',
  './audio/tanpura-flute.mp3',
  './audio/tanpura.mp3',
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
  event.waitUntil((async () => {
    const cache = await caches.open(CACHE_NAME);
    await cache.addAll(ASSETS_TO_CACHE.map(path => new Request(path, { cache: 'reload' })));
    await self.skipWaiting();
  })());
});

self.addEventListener('activate', (event) => {
  event.waitUntil((async () => {
    const keys = await caches.keys();
    await Promise.all(keys
      .filter(key => key.startsWith('bhagavad-gita-slokas-') && key !== CACHE_NAME)
      .map(key => caches.delete(key)));
    await self.clients.claim();
  })());
});

self.addEventListener('fetch', (event) => {
  if (event.request.method !== 'GET' || !event.request.url.startsWith(self.registration.scope)) return;

  event.respondWith((async () => {
    const cache = await caches.open(CACHE_NAME);
    const cached = await cache.match(event.request);
    const range = /^bytes=(\d+)-(\d*)$/.exec(event.request.headers.get('range') || '');
    if (cached && range) {
      // Safari plays sound only from a server that answers with the part it asked for.
      const data = await cached.arrayBuffer();
      const first = Number(range[1]);
      const last = range[2] ? Math.min(Number(range[2]), data.byteLength - 1) : data.byteLength - 1;
      if (first > last) return new Response(null, { status: 416, headers: { 'Content-Range': `bytes */${data.byteLength}` } });
      return new Response(data.slice(first, last + 1), {
        status: 206,
        headers: {
          'Content-Type': cached.headers.get('Content-Type') || 'audio/mpeg',
          'Content-Range': `bytes ${first}-${last}/${data.byteLength}`,
          'Content-Length': String(last - first + 1),
          'Accept-Ranges': 'bytes'
        }
      });
    }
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
