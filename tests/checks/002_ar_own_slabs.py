TITLE = "AR (hold your slab): own old and new slabs get comps, History and the database holo"


def run(w):
    for sid in (w.OLD, w.NEW):
        pg = w.alice.go("index.html?go=hold&slab=" + sid, 8000)
        pts = [e.inner_text().replace("\n", " | ") for e in pg.query_selector_all(".co")]
        assert any(p.upper().startswith("HISTORY") for p in pts), sid + ": History pointer missing in AR " + str(pts)
        assert not any("NO COMPS" in p.upper() for p in pts), sid + ": No comps in AR " + str(pts)
        s = pg.evaluate("(id) => window.__cvSlab(id)", sid)
        f = (s.get("foil") or {}).get("front") or {}
        exp = w.expect(sid)["foil"]
        assert f, sid + ": no holo at all in AR"
        if exp: assert f.get("pattern") == exp, sid + ": AR holo is %s, the database says %s" % (f.get("pattern"), exp)
