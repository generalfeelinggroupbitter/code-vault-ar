TITLE = "A new app version keeps the phone's copy of photos and data (it doesn't throw everything away and download it all again)"
# Owner, 9 Dec 2026 09:10: "Also the app is laggy again" (every release wiped the phone's copy, so every page and photo downloaded again).
import os, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
JS = r"""
const fs = require("fs"); const src = fs.readFileSync(process.argv[2], "utf8");
const L = {}; const C = new Map();
const mk = () => { const m = new Map(); return { m, match: async (k) => m.get(typeof k === "string" ? k : k.url) || null, put: async (k, r) => { m.set(typeof k === "string" ? k : k.url, r); }, keys: async () => [...m.keys()].map((url) => ({ url })), delete: async (k) => m.delete(k), addAll: async () => {} }; };
global.caches = { open: async (n) => { if (!C.has(n)) C.set(n, mk()); return C.get(n); }, keys: async () => [...C.keys()], delete: async (n) => C.delete(n), match: async () => null };
global.self = { addEventListener: (t, f) => { L[t] = f; }, skipWaiting: () => {}, clients: { claim: () => {} } };
global.location = { origin: "https://app.test" };
eval(src);
(async () => {
  const old = await caches.open("cv-app-old");
  await old.put("https://app.test/slabs/a.jpg", { tag: "photo" }); await old.put("https://app.test/db/cards/x.json", { tag: "data" });
  let p; L.activate({ waitUntil: (x) => { p = x; } }); await p;
  const keys = await caches.keys();
  if (keys.includes("cv-app-old")) { console.log("FAIL: the old copy wasn't tidied away"); process.exit(1); }
  const nc = C.get(keys[0]);
  if (!nc || !(await nc.match("https://app.test/slabs/a.jpg")) || !(await nc.match("https://app.test/db/cards/x.json"))) { console.log("FAIL: the new version threw away the phone's photos and data"); process.exit(1); }
  console.log("ok"); process.exit(0);
})();
"""


def run(w):
    open("/tmp/check069.js", "w").write(JS)
    r = subprocess.run(["node", "/tmp/check069.js", os.path.join(ROOT, "sw.js")], capture_output=True, text=True, timeout=30)
    assert r.returncode == 0 and "ok" in r.stdout, (r.stdout + r.stderr).strip()[:300]
