
const CACHE_NAME = "meu-acervo-esmaltes-v3";

const APP_FILES = [
    "/",
    "/app/static/manifest.json",
    "/app/static/icons/icon-192.png",
    "/app/static/icons/icon-512.png"
];

// Instalação
self.addEventListener("install", (event) => {
    event.waitUntil(
        caches.open(CACHE_NAME).then(async (cache) => {
            for (const file of APP_FILES) {
                try {
                    await cache.add(file);
                } catch (error) {
                    console.warn("Não foi possível armazenar:", file);
                }
            }
        })
    );

    self.skipWaiting();
});

// Ativação
self.addEventListener("activate", (event) => {
    event.waitUntil(
        caches.keys().then((keys) => {
            return Promise.all(
                keys
                    .filter((key) => key.startsWith("meu-acervo-esmaltes-") && key !== CACHE_NAME)
                    .map((key) => caches.delete(key))
            );
        })
    );

    self.clients.claim();
});

// Requisições
self.addEventListener("fetch", (event) => {
    const url = new URL(event.request.url);

    if (
        url.origin === self.location.origin &&
        url.pathname.startsWith("/app/static/") &&
        event.request.method === "GET"
    ) {
        event.respondWith(
            caches.match(event.request).then((cachedResponse) => {
                return cachedResponse || fetch(event.request);
            })
        );
    }
});
