TITLE = "A new app version shows at once: it stores fresh files (not the browser's old copies), every page reloads itself onto it, and the app checks for one each time it comes back on screen"
# Owner, 9 Dec 2026 21:26 (after having to close and reopen twice to see updates): "I want it immediate though".
import os, re, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
JS = r"""
const fs = require("fs"); const src = fs.readFileSync(process.argv[1], "utf8"); const L = {}; const got = [];
global.Request = function (u, o) { this.url = u; this.cache = (o || {}).cache; };
global.caches = { open: async () => ({ addAll: async (a) => { got.push(...a); } }), keys: async () => [] };
global.self = { addEventListener: (t, f) => { L[t] = f; }, skipWaiting: () => {}, clients: { claim: () => {} } };
global.location = { origin: "https://app.test" };
eval(src);
let p; L.install({ waitUntil: (x) => (p = x) });
p.then(() => console.log(JSON.stringify(got.map((r) => (typeof r === "string" ? "plain" : r.cache)))));
"""


def run(w):
    out = subprocess.run(["node", "-e", JS, os.path.join(ROOT, "sw.js")], capture_output=True, text=True, timeout=30)
    modes = __import__("json").loads(out.stdout.strip() or "[]")
    assert modes and all(m == "reload" for m in modes), "a new version stores files the browser already had (may be 10 minutes old): " + str(modes[:5]) + out.stderr[:200]
    for page in ("index.html", "case.html", "hub.html", "list.html"):
        s = open(os.path.join(ROOT, page)).read()
        assert 'serviceWorker.register("sw.js"' in s, page + " doesn't register the app's offline copy"
        assert re.search(r"controllerchange[\s\S]{0,120}location\.reload\(\)", s), page + " doesn't reload itself onto a new version"
        assert re.search(r"visibilitychange[\s\S]{0,80}\.update\(\)", s), page + " doesn't check for a new version when the app comes back on screen"
