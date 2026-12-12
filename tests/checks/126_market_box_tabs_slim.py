TITLE = "The market box's tabs (Market / Sales / Live / History) are one slim row of pills on a phone, not a giant pill"
# Owner, 12 Dec 2026 12:55: "??? The format" (the tabs had grown into a huge white pill filling the box).


def run(w):
    pg = w.alice.go("tests/blank.html", 300)
    pg.set_viewport_size({"width": 393, "height": 852})
    pg = w.alice.go("case.html?show=" + w.OLD, 8000)
    pg.set_viewport_size({"width": 393, "height": 852}); pg.wait_for_timeout(400)
    pg.evaluate("window.__cvOpen('sales')"); pg.wait_for_timeout(800)
    t = pg.query_selector(".cvd.v2 .v2tabs")
    assert t, "couldn't open the market box"
    h = t.bounding_box()["height"]
    assert h < 60, "the market box tabs are %d px tall (should be one slim row)" % h
    ys = pg.evaluate("[...document.querySelectorAll('.cvd.v2 .v2tabs button')].map(b => Math.round(b.getBoundingClientRect().top))")
    assert len(set(ys)) == 1, "the tabs aren't on one line: " + str(ys)
