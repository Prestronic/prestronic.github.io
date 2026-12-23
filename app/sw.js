/* Simuverse Suburb service worker — cache the shell + suburb.json
   so the app opens offline after the first load. Version the cache name
   on every shell change. */
var CACHE = "simuverse-suburb-v1";
var CORE = [
  "./",
  "./index.html",
  "./logic.js",
  "./manifest.json",
  "./icons/icon-192.png",
  "./icons/icon-512.png",
  "../data/suburb.json"
];

self.addEventListener("install", function (event) {
  event.waitUntil(
    caches.open(CACHE).then(function (cache) { return cache.addAll(CORE); })
      .then(function () { return self.skipWaiting(); })
  );
});

self.addEventListener("activate", function (event) {
  event.waitUntil(
    caches.keys().then(function (keys) {
      return Promise.all(keys.filter(function (k) { return k !== CACHE; }).map(function (k) { return caches.delete(k); }));
    }).then(function () { return self.clients.claim(); })
  );
});

self.addEventListener("fetch", function (event) {
  if (event.request.method !== "GET") return;
  event.respondWith(
    caches.match(event.request).then(function (cached) {
      var network = fetch(event.request).then(function (response) {
        if (response && response.ok) {
          var copy = response.clone();
          caches.open(CACHE).then(function (cache) { cache.put(event.request, copy); });
        }
        return response;
      }).catch(function () { return cached; });
      // suburb.json: network first (fresh edits), fall back to cache offline.
      // Shell: cache first (fast), refresh in the background.
      if (event.request.url.indexOf("suburb.json") !== -1) return network;
      return cached || network;
    })
  );
});
