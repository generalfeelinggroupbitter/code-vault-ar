// Code Vault app: pages and data open at once from the phone's copy and refresh in the background; live data asked fresh comes from the network; slab photos are kept.
const V = "cv-app-369", SHELL = ["./", "./index.html", "./case.html", "./hub.html", "./list.html", "./vlist.js", "./config.js", "./modfilter.js", "./sync.js", "./gallery.js", "./social.js", "./foil.js", "./market.js", "./plans.js", "./slabs.json", "./db/index.json", "./manifest.webmanifest", "./icons/code3-icon-192.png", "./icons/code3-apple-touch-icon.png"];
self.addEventListener("install", (e) => { e.waitUntil(caches.open(V).then((c) => c.addAll(SHELL.map((u) => new Request(u, { cache: "reload" })))).then(() => self.skipWaiting())); });   // 9 Dec 21:26 (owner: "I want it immediate"): the new version stores fresh files, never the browser's 10-minute-old copies
// 9 Dec 09:10 (owner: "laggy again"): a new version used to throw away the phone's whole copy (every slab photo and data file),
// so each release made every page download again. Now the new version carries the old copies over (they still refresh in the background).
async function carry() {
  const nc = await caches.open(V);
  for (const k of await caches.keys()) { if (k === V) continue;
    try { const oc = await caches.open(k); for (const req of await oc.keys()) { if (!(await nc.match(req))) { const r = await oc.match(req); if (r) await nc.put(req, r); } } } catch (e) {}
    await caches.delete(k); }
}
self.addEventListener("activate", (e) => { e.waitUntil(carry().catch(() => {}).then(() => self.clients.claim())); });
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
  // 12 Dec 2026 (owner: "updates are not showing", "clear its cache every now and then"): the app's own code (pages and scripts) now comes
  // from the network first, so every update shows the first time you open the app. If the network is slow (1.5 s) or off, the phone's copy is used.
  if (/\.(html|js|css)$|\/$/.test(u.pathname)) {
    e.respondWith((async () => { const net = fresh(); const t = new Promise((r) => setTimeout(r, 1500, null));
      const first = await Promise.race([net.catch(() => null), t]); if (first) return first;
      const hit = await caches.match(key); if (hit) { e.waitUntil(net.then(() => {}, () => {})); return hit; }
      return net.catch(() => caches.match("./index.html")); })()); return; }
  e.respondWith(caches.match(key).then((hit) => { const net = fresh().catch(() => hit || caches.match("./index.html")); if (hit) { e.waitUntil(net.then(() => {}, () => {})); return hit; } return net; }));
});
