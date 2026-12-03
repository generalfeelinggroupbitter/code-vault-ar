TITLE = "While comps are loading the app says Checking…, never No comps"


def run(w):
    ctx = w.alice.ctx; base = w.bench.base
    def slow(route, req):
        import time; time.sleep(5); route.continue_()
    ctx.route(base + "db/**", slow)
    try:
        w.alice.add_slab("tmp2", {"name": "2005 Pokémon Dragon Frontiers Milotic Reverse Foil", "grader": "PSA", "grade": "9", "cert": "98869850"}, None)
        pg = w.alice.go("index.html?go=vault&slab=tmp2", 1500)
        pts = [e.inner_text().upper() for e in pg.query_selector_all(".co")]
        assert not any("NO COMPS" in p for p in pts), "says No comps while still loading: " + str(pts)
        pg = w.alice.go("case.html?show=tmp2", 2500)
        assert "No comps" not in pg.inner_text("body"), "display says No comps while still loading"
    finally:
        ctx.unroute(base + "db/**", slow)
        pg = w.alice.go("tests/blank.html", 300)
        pg.evaluate("""() => new Promise((ok) => { const r = indexedDB.open('codevault-ar', 1); r.onsuccess = () => { const t = r.result.transaction('slabs', 'readwrite'); t.objectStore('slabs').delete('tmp2'); t.oncomplete = ok; }; })""")
