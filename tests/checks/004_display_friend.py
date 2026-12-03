TITLE = "Display case: a FRIEND sees the owner's old and new slabs with photo, name, comps, Story, population and holo"


def run(w):
    assert w.wait_published(), "the owner's added slabs never reached the shared vault"
    for sid in (w.OLD, w.NEW):
        pg = w.bob.go("case.html?vault=alice&show=" + sid, 9000)
        x = pg.evaluate("window.__cvCaseData && window.__cvCaseData()")
        assert x and x["id"] == "app-" + sid, sid + ": friend's display opened on %s, not the tapped slab" % (x and x["id"])
        assert x.get("front", "").startswith("http"), sid + ": friend sees no photo"
        assert w.bob.text("#iName"), sid + ": friend sees no name"
        d = x.get("data") or {}; exp = w.expect(sid)
        assert len(d.get("sales") or []) > 0, sid + ": friend sees no comps"
        assert len(d.get("story") or []) >= exp["story"], sid + ": friend sees no Story"
        assert len(d.get("pop") or []) == exp["pop"], sid + ": friend sees no population"
        h = (x.get("holo") or {}).get("front") or {}
        assert h, sid + ": friend sees no holo"
        if exp["foil"]:
            idx = pg.evaluate("(k) => (window.CVPatternKeys || []).indexOf(k)", exp["foil"])
            assert idx < 0 or h.get("pattern") == idx, sid + ": friend's holo is pattern %s, the database says %s" % (h.get("pattern"), exp["foil"])
        assert "✕" not in (w.bob.text(".brand") or ""), sid + ": the awkward ✕ is back on a friend's display"
