TITLE = "Poké Ball wheel on the display: every slab shows its photo (old, new, and one whose front photo can't load)"
# Owner's report, 4 Dec 2026: "my Charizard is not showing up on pokeball again".


def run(w):
    a = w.alice
    # a slab whose front photo is unreadable but whose back is fine: the tile must still show a real photo
    pg = a.go("tests/blank.html", 300)
    pg.evaluate("""async () => { const good = await (await fetch('/slabs/dark-charizard-back.jpg')).blob(), bad = new Blob([new Uint8Array([1,2,3,4,5])], { type: 'image/jpeg' });
        await new Promise((ok) => { const r = indexedDB.open('codevault-ar', 1); r.onsuccess = () => { const t = r.result.transaction('slabs', 'readwrite');
          t.objectStore('slabs').put({ id: 'tmp14', name: 'Broken Front Test', front: bad, back: good, created: Date.now(), info: { grader: 'PSA', grade: '8', cert: '' } }); t.oncomplete = ok; }; }); }""")
    try:
        pg = a.go("case.html", 6000)
        pg.click("#ballBtn"); pg.wait_for_timeout(3000)
        tiles = pg.evaluate("[...document.querySelectorAll('#wheelItems .w-item')].map(b => ({ id: b.dataset.id || '', w: (b.querySelector('img') || {}).naturalWidth || 0, src: ((b.querySelector('img') || {}).src || '').slice(0, 5) }))")
        ids = [t["id"] for t in tiles]
        for sid in (w.OLD, w.NEW, "tmp14"):
            assert "app-" + sid in ids, sid + " is missing from the Poké Ball wheel: " + str(ids)
        blank = [t["id"] for t in tiles if not t["w"]]
        assert not blank, "blank tiles in the Poké Ball wheel: " + str(blank)
        for sid in (w.OLD, w.NEW, "tmp14"):
            t = next(t for t in tiles if t["id"] == "app-" + sid)
            assert t["src"] == "blob:", sid + ": the wheel shows a drawn stand-in instead of the slab's own photo"
    finally:
        pg = a.go("tests/blank.html", 300)
        pg.evaluate("""() => new Promise((ok) => { const r = indexedDB.open('codevault-ar', 1); r.onsuccess = () => { const t = r.result.transaction('slabs', 'readwrite'); t.objectStore('slabs').delete('tmp14'); t.oncomplete = ok; }; })""")
