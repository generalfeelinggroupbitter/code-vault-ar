TITLE = "The Scan tab's 'scans left' badge disappears when the server says you're a Creator, even if this phone still thought you were on Free"
# Owner, 12 Dec 2026 12:43: "Why still shows 1 scan left" (Creator on the server, badge still showing on the display).


def run(w):
    ph = w.bench.phone("badge1")
    pg = ph.go("tests/blank.html", 300)
    pg.evaluate("localStorage.setItem('cv.plan', 'free'); localStorage.removeItem('cv.planUntil'); localStorage.setItem('cv.scansUsed', '2')")
    ph.ctx.route("**/rest/v1/rpc/my_plan", lambda route, req: route.fulfill(status=200, content_type="application/json", body='{"plan":"creator","until":"2036-12-08T18:11:43Z"}'))
    pg = ph.go("case.html", 6000)
    assert pg.evaluate("localStorage.getItem('cv.plan')") == "creator", "the display didn't fetch the plan from the server: " + str(pg.evaluate("localStorage.getItem('cv.plan')"))
    b = pg.query_selector("#scanLeft")
    assert not (b and b.is_visible()), "a Creator still sees the scans-left badge: " + (b.inner_text() if b else "")
