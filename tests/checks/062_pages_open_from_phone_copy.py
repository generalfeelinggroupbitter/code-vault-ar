TITLE = "Page to page: a page the phone already has opens at once from its copy (refreshed in the background); live data asked fresh still comes from the network"
# Owner, 9 Dec 2026 02:01: "the app is very very laggy when I load page to page" (every page and the 1 MB card list were downloaded again each time).
import os, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
JS = r"""
const fs = require("fs"); const src = fs.readFileSync(process.argv[2], "utf8");
const L = {}; const store = new Map(); let netCalls = 0;
const cache = { match: async (k) => store.get(typeof k === "string" ? k : k.url) || null, put: async (k, r) => { store.set(k, r); }, keys: async () => [] , delete: async () => true, addAll: async () => {} };
global.caches = { open: async () => cache, match: (k) => cache.match(k), keys: async () => [], delete: async () => true };
global.self = { addEventListener: (t, f) => { L[t] = f; }, skipWaiting: () => {}, clients: { claim: () => {} } };
global.location = { origin: "https://app.test" };
global.fetch = (req) => { netCalls++; return new Promise((res) => setTimeout(() => res({ ok: true, clone() { return this; }, tag: "net" }), 3000)); };
eval(src);
(async () => {
  store.set("https://app.test/hub.html", { ok: true, tag: "copy" });
  const ev = (url, cacheMode) => { let p; const e = { request: { url, method: "GET", cache: cacheMode || "default" }, respondWith: (x) => { p = x; }, waitUntil: () => {} }; L.fetch(e); return p; };
  const t0 = Date.now(); const r = await ev("https://app.test/hub.html"); const ms = Date.now() - t0;
  if (r.tag !== "copy" || ms > 500) { console.log("FAIL: hub.html waited for the network (" + ms + " ms, got " + r.tag + ")"); process.exit(1); }
  const r2 = await ev("https://app.test/hub.html", "no-cache");
  if (r2.tag !== "net") { console.log("FAIL: a no-cache request did not come from the network"); process.exit(1); }
  console.log("ok"); process.exit(0);
})();
"""


def run(w):
    open("/tmp/check062.js", "w").write(JS)
    r = subprocess.run(["node", "/tmp/check062.js", os.path.join(ROOT, "sw.js")], capture_output=True, text=True, timeout=30)
    assert r.returncode == 0 and "ok" in r.stdout, (r.stdout + r.stderr).strip()[:300]
