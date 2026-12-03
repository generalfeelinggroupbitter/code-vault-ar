TITLE = "AR on a FRIEND's slab: starts (no hang), shows comps, History and the database holo"


def run(w):
    assert w.wait_published(), "the owner's added slabs never reached the shared vault"
    for sid in (w.OLD, w.NEW):
        pg = w.bob.go("index.html?vault=alice&slab=" + sid + "&go=hold", 10000)
        s = pg.evaluate("(id) => window.__cvSlab(id)", sid)
        assert s, sid + ": friend's slab didn't load in AR"
        pts = [e.inner_text().replace("\n", " | ") for e in pg.query_selector_all(".co")]
        assert any(p.upper().startswith("HISTORY") for p in pts), sid + ": no History pointer in a friend's AR " + str(pts)
        assert not any("NO COMPS" in p.upper() for p in pts), sid + ": No comps in a friend's AR " + str(pts)
        f = (s.get("foil") or {}).get("front") or {}; exp = w.expect(sid)["foil"]
        assert f, sid + ": no holo in a friend's AR"
        if exp: assert f.get("pattern") == exp or f.get("patternIndex") == pg.evaluate("(k) => (window.CVPatternKeys || []).indexOf(k)", exp), sid + ": friend's AR holo is %s, database says %s" % (f.get("pattern"), exp)
        start = pg.query_selector("#start")
        assert not (start and start.is_visible() and "Hold" in (start.inner_text() or "") and pg.query_selector("#start .spin")), sid + ": AR stuck on the start screen"
