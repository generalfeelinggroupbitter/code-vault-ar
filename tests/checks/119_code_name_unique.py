TITLE = "No two people can have the same Code Name: picking one someone else already has (checked on the server) says it's taken"
# Owner, 12 Dec 2026 02:56: "make it that no two users can have the same username".


def run(w):
    ph = w.bench.phone("uniq1")
    pg = ph.go("hub.html#none", 800)
    pg.evaluate("localStorage.setItem('cv.social.me', JSON.stringify({provider:'google'}))")
    pg.route("**/rest/v1/people?select=user_id&code=eq.*", lambda route, req: route.fulfill(status=200, content_type="application/json", body='[{"user_id":"someone-else-0000"}]'))
    pg = ph.go("case.html", 5000)
    pg.evaluate("window.__cvGate.onboard()"); pg.wait_for_timeout(800)
    box = pg.query_selector("#gCode")
    assert box, "the Code Name picker didn't open"
    box.fill("brandnewname"); box.dispatch_event("input"); pg.wait_for_timeout(300)
    pg.click("#gateBody button"); pg.wait_for_timeout(2500)
    assert "taken" in pg.inner_text("#gHint"), "a Code Name someone else has on the server wasn't refused: " + pg.inner_text("#gHint")
