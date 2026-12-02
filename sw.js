// Code Vault app: keeps the app working on a weak connection. Pages and data come fresh when online; slab photos are kept.
const V = "cv-app-68", SHELL = ["./", "./index.html", "./case.html", "./hub.html", "./slabs.json", "./db/index.json", "./manifest.webmanifest", "./icons/code2-icon-192.png", "./icons/code2-apple-touch-icon.png"];
self.addEventListener("install", (e) => { e.waitUntil(caches.open(V).then((c) => c.addAll(SHELL)).then(() => self.skipWaiting())); });
self.addEventListener("activate", (e) => { e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== V).map((k) => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener("fetch", (e) => {
  const u = new URL(e.request.url); if (e.request.method !== "GET" || u.origin !== location.origin) return;   // the comps service and libraries go straight to the network
  const img = /\.(jpe?g|png|webp)$/i.test(u.pathname);
  if (img) { e.respondWith(caches.open(V).then(async (c) => { const hit = await c.match(e.request); const net = fetch(e.request).then((r) => { if (r.ok) c.put(e.request, r.clone()); return r; }).catch(() => hit); return hit || net; })); return; }
  e.respondWith(fetch(e.request, { cache: "no-store" }).then((r) => { if (r.ok) { const cp = r.clone(); caches.open(V).then((c) => c.put(e.request, cp)); } return r; }).catch(() => caches.match(e.request, { ignoreSearch: true }).then((r) => r || caches.match("./index.html"))));
});
