# Owner, 17 Dec 2026 15:23: "change basic to free 10 scans and you can move up those tiers ... change it everywhere on the app" (Plus 50 scans and 50 slabs). Copy of 120_free_scans_and_creator.py with the new numbers.
TITLE = "Scan & Check: 10 free scans shown; opening the camera doesn't use one; Creator (plan from the server) has no scan limit"
# Owner, 12 Dec 2026 04:22: retire 008 (it tested the removed owner mode) and check Creator instead.


def run(w):
    pg = w.bob.go("tests/blank.html", 300)
    pg.evaluate("localStorage.removeItem('cv.scansUsed'); localStorage.removeItem('cv.plan')")
    pg = w.bob.go("index.html?go=scan", 5000)
    used = pg.evaluate("localStorage.getItem('cv.scansUsed') || '0'")
    assert used in ("0", None), "just opening Scan used a free scan (" + str(used) + ")"
    fl = pg.evaluate("(document.getElementById('freeLeft') || {}).textContent || ''")
    assert fl.startswith("10 free scans"), "the free-scans line on Scan says: " + repr(fl)
    ph = w.bench.phone("creator1")
    pg = ph.go("tests/blank.html", 300)
    pg.evaluate("localStorage.setItem('cv.plan', 'creator'); localStorage.setItem('cv.planUntil', '2036-12-08T18:11:43Z')")
    ph.ctx.route("**/rest/v1/rpc/my_plan", lambda route, req: route.fulfill(status=200, content_type="application/json", body='{"plan":"creator","until":"2036-12-08T18:11:43Z"}'))
    pg = ph.go("index.html?go=scan", 4000)
    fl = pg.query_selector("#freeLeft")
    assert not (fl and fl.is_visible()), "a Creator is shown a free-scan limit"
    pg = ph.go("case.html", 4000)
    b = pg.query_selector("#scanLeft")
    assert not (b and b.is_visible()), "a Creator is shown a free-scan badge"
