// Code Vault app: pages and data open at once from the phone's copy and refresh in the background; live data asked fresh comes from the network; slab photos are kept.
const V = "cv-app-277", SHELL = ["./", "./index.html", "./case.html", "./hub.html", "./list.html", "./vlist.js", "./config.js", "./sync.js", "./gallery.js", "./social.js", "./foil.js", "./market.js", "./slabs.json", "./db/index.json", "./manifest.webmanifest", "./icons/code3-icon-192.png", "./icons/code3-apple-touch-icon.png"];
self.addEventListener("install", (e) => { e.waitUntil(caches.open(V).then((c) => c.addAll(SHELL)).then(() => self.skipWaiting())); });
self.addEventListener("activate", (e) => { e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== V).map((k) => caches.delete(k)))).then(() => self.clients.claim())); });
let trimming = false;
async function trim(c) {   // keep the newest 160 files; older ones are dropped so storage never piles up
  if (trimming) return; trimming = true;
  try { const ks = await c.keys(); for (let i = 0; i < ks.length - 160; i++) { const p = new URL(ks[i].url).pathname; if (!/\/(index|case|hub)\.html$|\/$|slabs\.json$|manifest/.test(p)) await c.delete(ks[i]); } } catch (e) {}
  trimming = false;
}
self.addEventListener("fetch", (e) => {
  const u = new URL(e.request.url); if (e.request.method !== "GET" || u.origin !== location.origin) return;   // the comps service and libraries go straight to the network
  const img = /\.(jpe?g|png|webp)$/i.test(u.pathname);
  const key = u.origin + u.pathname;   // one stored copy per file, whatever the ?query
  if (img) { e.respondWith(caches.open(V).then(async (c) => { const hit = await c.match(key); const net = fetch(e.request).then((r) => { if (r.ok) { c.put(key, r.clone()).then(() => trim(c)); } return r; }).catch(() => hit); return hit || net; })); return; }
  const fresh = () => fetch(e.request, { cache: "no-store" }).then((r) => { if (r.ok) { const cp = r.clone(); caches.open(V).then((c) => c.put(key, cp).then(() => trim(c))); } return r; });
  // 9 Dec 02:05 (owner: "laggy page to page"): pages and the card list open at once from the phone's copy and refresh in the background
  // for the next visit. Live data the page asks for fresh (cache no-cache / no-store, e.g. visitor profiles) still comes from the network first.
  if (e.request.cache === "no-cache" || e.request.cache === "no-store" || e.request.cache === "reload" || /[?&]t=\d{12,}/.test(u.search)) {
    e.respondWith(fresh().catch(() => caches.match(key).then((r) => r || caches.match("./index.html")))); return; }
  e.respondWith(caches.match(key).then((hit) => { const net = fresh().catch(() => hit || caches.match("./index.html")); if (hit) { e.waitUntil(net.then(() => {}, () => {})); return hit; } return net; }));
});
