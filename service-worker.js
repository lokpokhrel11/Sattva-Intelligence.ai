const CACHE_PREFIX = "sattva-intelligence-";
const CACHE_NAME = CACHE_PREFIX + "v4-home-manuscript";
const GITA_APP_URL = new URL("bhagavad-gita-slokas/", self.registration.scope);

const CORE_FILES = [
  "./",
  "./index.html",
  "./episodes.html",
  "./about.html",
  "./method.html",
  "./styles.css",
  "./site.js"
];

self.addEventListener("install", event => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then(cache => cache.addAll(CORE_FILES))
  );

  self.skipWaiting();
});

self.addEventListener("activate", event => {
  event.waitUntil(
    caches.keys().then(keys =>
      Promise.all(
        keys
          .filter(key => key.startsWith(CACHE_PREFIX) && key !== CACHE_NAME)
          .map(key => caches.delete(key))
      )
    )
  );

  self.clients.claim();
});

self.addEventListener("fetch", event => {
  const url = new URL(event.request.url);
  if (event.request.method !== "GET" || url.origin !== self.location.origin) return;
  if (url.pathname === GITA_APP_URL.pathname.slice(0, -1) || url.pathname.startsWith(GITA_APP_URL.pathname)) return;

  event.respondWith(
    fetch(event.request)
      .then(response => {
        if (response.ok && response.type === "basic") {
          const copy = response.clone();
          caches.open(CACHE_NAME)
            .then(cache => cache.put(event.request, copy))
            .catch(() => {});
        }

        return response;
      })
      .catch(async () => (await caches.open(CACHE_NAME)).match(event.request))
  );
});
