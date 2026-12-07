TITLE = "Market tab shows only the top, no 'By grade' list; vendor price only in Scan & Check; the display opens on the newest added slab"
# Owner's rules, 4 Dec 2026.


def no_ladder(pg, where, vendor=False):
    txt = pg.evaluate("window.__cvOpen('value')")
    assert "BY GRADE" not in txt.upper(), where + ": the Market tab still has the 'By grade' list"
    assert pg.evaluate("document.querySelectorAll('.v2row.slim').length") == 0, where + ": grade rows still drawn under the Market tab"
    assert ("Vendor price" in txt) == vendor, where + (": vendor price missing in Scan & Check" if vendor else ": vendor price must only be in Scan & Check")


def run(w):
    a = w.alice
    for sid in (w.OLD, w.NEW):
        no_ladder(a.go("case.html?show=" + sid, 8000), "display " + sid)
        no_ladder(a.go("index.html?go=vault&slab=" + sid, 7000), "vault " + sid)
        no_ladder(a.go("index.html?go=hold&slab=" + sid, 7000), "AR " + sid)
    no_ladder(w.bob.go("case.html?vault=alice&show=" + w.NEW, 9000), "friend's display")
    # Scan & Check: a scanned slab's result card
    pg = a.go("index.html?go=scan", 5000)
    pg.evaluate("window.__cvGo({ name: '2005 Pokemon Dragon Frontiers Milotic Rev.Foil', grader: 'PSA', grade: '9', cert: '' })")
    pg.wait_for_timeout(5000)
    no_ladder(pg, "Scan & Check", vendor=True)

    # newest first: a slab added now is the one the display opens on
    a.add_slab("tmp15", {"name": "Newest Upload Test", "grader": "PSA", "grade": "8", "cert": ""}, None)
    try:
        pg = a.go("tests/blank.html", 300)
        pg.evaluate("""() => new Promise((ok) => { const r = indexedDB.open('codevault-ar', 1); r.onsuccess = () => { const t = r.result.transaction('slabs', 'readwrite'), st = t.objectStore('slabs'), q = st.get('tmp15');
            q.onsuccess = () => { const s = q.result; s.created = Date.now() + 1000; st.put(s); }; t.oncomplete = ok; }; })""")
        pg = a.go("case.html", 7000)
        cur = pg.evaluate("(window.__cvCaseData() || {}).id")
        assert cur == "app-tmp15", "the display opened on " + str(cur) + ", not the slab just added"
    finally:
        pg = a.go("tests/blank.html", 300)
        pg.evaluate("""() => new Promise((ok) => { const r = indexedDB.open('codevault-ar', 1); r.onsuccess = () => { const t = r.result.transaction('slabs', 'readwrite'); t.objectStore('slabs').delete('tmp15'); t.oncomplete = ok; }; })""")
