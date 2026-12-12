TITLE = "Leftovers from another account that reached a phone before the account-switch fix are put aside on opening (vault slab, gallery photo, vendor history), never uploaded, and the account's own vault comes back"
# Owner, 12 Dec 2026 19:45 (screenshots of @applereview still showing the old Mawile, its gallery photo and two vendor deals): "All these are still there"
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

B = "bbbbleft-0000-0000-0000-000000000000"
VAULT = "new Promise((ok) => { const r = indexedDB.open('codevault-ar', 1); r.onupgradeneeded = () => r.result.createObjectStore('slabs', { keyPath: 'id' }); r.onsuccess = () => { const q = r.result.transaction('slabs').objectStore('slabs').getAll(); q.onsuccess = () => ok(q.result.map((x) => x.id)); }; })"
GAL = "new Promise((ok) => { const r = indexedDB.open('codevault-gallery', 1); r.onupgradeneeded = () => r.result.createObjectStore('posts', { keyPath: 'id' }); r.onsuccess = () => { const q = r.result.transaction('posts').objectStore('posts').getAll(); q.onsuccess = () => ok(q.result.map((x) => x.id)); }; })"
GPUT = "new Promise((ok) => { const r = indexedDB.open('codevault-gallery', 1); r.onupgradeneeded = () => r.result.createObjectStore('posts', { keyPath: 'id' }); r.onsuccess = () => { const t = r.result.transaction('posts', 'readwrite'); t.objectStore('posts').put({ id: 'photo-old', at: Date.now(), place: 'Home' }); t.oncomplete = ok; }; })"


def run(w):
    ph = w.bench.phone("leftb", uid=B)
    ph.add_slab("old-mawile", {"name": "Mawile Crystal Guardians", "grader": "PSA", "grade": "8", "cert": "122719009"})
    pg = ph.go("hub.html#none", 600)
    pg.evaluate(GPUT)
    # the phone as it was before today's fix: the leftovers carry no account stamp
    pg.evaluate("localStorage.removeItem('cv.data.owner'); localStorage.setItem('cv.vlist.history', JSON.stringify([{id:'d1', kind:'buy', at: Date.now(), seller:'Bev', items:[], total: 383162}]))")
    sent = []
    ph.ctx.route("**/rest/v1/slabs*", lambda route, req: (sent.append(req.post_data or "") if req.method in ("POST", "PATCH") else None, route.fallback()))
    pg = ph.go("index.html", 7000)
    ids = pg.evaluate(VAULT)
    assert "old-mawile" not in ids, "the leftover slab is still in this account's vault: " + str(ids)
    assert "photo-old" not in pg.evaluate(GAL), "the leftover gallery photo is still on the phone"
    assert pg.evaluate("localStorage.getItem('cv.vlist.history')") in (None, "[]"), "the leftover vendor deals are still on the phone"
    assert pg.evaluate("localStorage.getItem('cv.data.owner')") == B, "the phone's copy wasn't stamped with this account"
    assert not any("old-mawile" in s for s in sent), "the leftover slab was uploaded to this account"
    # opening again changes nothing (no loop, no second clean-up)
    pg = ph.go("hub.html#none", 2500)
    assert pg.evaluate("localStorage.getItem('cv.data.owner')") == B
