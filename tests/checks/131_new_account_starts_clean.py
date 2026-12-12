TITLE = "A different account signing in on a phone starts clean (no last account's slabs, gallery photos, vendor list or settings, nothing uploaded to it), and gets its own back if it signs in again"
# Owner, 12 Dec 2026 18:17: "why are all this information still available on the new account? It should be all wiped away and only the user's information should be there."
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from harness import token

A = "aaaaclea-0000-0000-0000-000000000000"; B = "bbbbclea-0000-0000-0000-000000000000"
VAULT = "new Promise((ok) => { const r = indexedDB.open('codevault-ar', 1); r.onupgradeneeded = () => r.result.createObjectStore('slabs', { keyPath: 'id' }); r.onsuccess = () => { const q = r.result.transaction('slabs').objectStore('slabs').getAll(); q.onsuccess = () => ok(q.result.map((x) => x.id)); }; })"


def run(w):
    ph = w.bench.phone("cleana", uid=A)
    ph.add_slab("mine-a", {"name": "Mawile Crystal Guardians", "grader": "PSA", "grade": "8", "cert": "122719009"})
    pg = ph.go("hub.html#none", 800)
    pg.evaluate("const me = JSON.parse(localStorage.getItem('cv.social.me')); me.uid = '%s'; localStorage.setItem('cv.social.me', JSON.stringify(me)); localStorage.setItem('cv.vlist', JSON.stringify([{id:'v1', name:'A slab'}])); localStorage.setItem('cvar.hidden', '[\"x\"]')" % A)
    pg.evaluate("new Promise((ok) => { const r = indexedDB.open('codevault-gallery', 1); r.onupgradeneeded = () => r.result.createObjectStore('posts', { keyPath: 'id' }); r.onsuccess = () => { const t = r.result.transaction('posts', 'readwrite'); t.objectStore('posts').put({ id: 'photo-a', at: Date.now(), place: 'Home' }); t.oncomplete = ok; }; })")
    sent = []
    ph.ctx.route("**/rest/v1/slabs*", lambda route, req: (sent.append(req.post_data or "") if req.method in ("POST", "PATCH") else None, route.fallback()))
    # B signs in on the same phone (back from Google with B's session)
    pg = ph.go("case.html#access_token=%s&refresh_token=r&expires_in=3600" % token(B), 6000)
    ids = pg.evaluate(VAULT)
    assert "mine-a" not in ids, "the last account's slab is still in the new account's vault: " + str(ids)
    assert pg.evaluate("localStorage.getItem('cv.vlist')") in (None, "[]"), "the last account's vendor list is still on the phone"
    assert pg.evaluate("localStorage.getItem('cvar.hidden')") is None, "the last account's settings are still on the phone"
    gal = pg.evaluate("new Promise((ok) => { const r = indexedDB.open('codevault-gallery', 1); r.onupgradeneeded = () => r.result.createObjectStore('posts', { keyPath: 'id' }); r.onsuccess = () => { const q = r.result.transaction('posts').objectStore('posts').getAll(); q.onsuccess = () => ok(q.result.map((x) => x.id)); }; })")
    assert "photo-a" not in gal, "the last account's gallery photo is still on the phone: " + str(gal)
    assert not any("mine-a" in s for s in sent), "the last account's slab was uploaded to the new account"
    # A signs in again: its slab comes back from the phone's set-aside copy
    pg = ph.go("case.html#access_token=%s&refresh_token=r&expires_in=3600" % token(A), 6000)
    ids = pg.evaluate(VAULT)
    assert "mine-a" in ids, "signing back in didn't bring the account's own slab back: " + str(ids)
