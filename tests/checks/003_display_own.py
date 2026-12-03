TITLE = "Display case: own old and new slabs show name, grade, comps, Story, population and the database holo"
import json


def run(w):
    for sid in (w.OLD, w.NEW):
        pg = w.alice.go("case.html?show=" + sid, 8000)
        x = pg.evaluate("window.__cvCaseData && window.__cvCaseData()")
        assert x and x["id"] == "app-" + sid, sid + ": display didn't open on this slab (showing %s)" % (x and x["id"])
        name = w.alice.text("#iName"); grade = (w.alice.text("#iGrader") + " " + w.alice.text("#iGrade")).strip()
        assert name and name != "Untitled slab", sid + ": no name on the display"
        assert grade, sid + ": no grader/grade on the display"
        d = x.get("data") or {}; exp = w.expect(sid)
        assert len(d.get("sales") or []) > 0, sid + ": no comps on the display"
        assert len(d.get("story") or []) == exp["story"], sid + ": Story missing on the display (%d of %d)" % (len(d.get("story") or []), exp["story"])
        assert len(d.get("pop") or []) == exp["pop"], sid + ": population missing on the display"
        assert x.get("front"), sid + ": no photo on the display"
        h = (x.get("holo") or {}).get("front") or {}
        assert h, sid + ": no holo on the display"
        if exp["foil"]:
            idx = pg.evaluate("(k) => (window.CVPatternKeys || []).indexOf(k)", exp["foil"])
            assert idx < 0 or h.get("pattern") == idx, sid + ": display holo is pattern %s, the database says %s (%s)" % (h.get("pattern"), exp["foil"], idx)
