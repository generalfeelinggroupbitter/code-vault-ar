TITLE = "Vault slab page: old saved slab AND new slab show name, comps and History"
# Owner's rule (3 Dec 2026): History went missing on an old saved slab. Never again.


def run(w):
    notes = []
    for sid in (w.OLD, w.NEW):
        pg = w.alice.go("index.html?go=vault&slab=" + sid, 6000)
        pts = [e.inner_text().replace("\n", " | ") for e in pg.query_selector_all(".co")]
        s = pg.evaluate("(id) => window.__cvSlab(id)", sid)
        assert s, sid + ": slab missing from the vault"
        assert any(p.upper().startswith(("MARKET", "EST. VALUE", "VALUE")) for p in pts), sid + ": no value pointer " + str(pts)
        assert not any("NO COMPS" in p.upper() for p in pts), sid + ": says No comps though the database has sales " + str(pts)
        assert any(p.upper().startswith("HISTORY") for p in pts), sid + ": History pointer missing " + str(pts)
        exp = w.expect(sid)
        assert len((s["info"] or {}).get("story") or []) == exp["story"], sid + ": story not taken from the database"
        assert len((s["info"] or {}).get("pop") or []) == exp["pop"], sid + ": population not taken from the database"
        notes.append(sid + " ok")
    return ", ".join(notes)
