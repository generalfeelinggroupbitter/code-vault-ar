TITLE = "A plan given on the server (e.g. Creator by code) shows on Me › Subscription plans the first time you open it"
# Owner, 12 Dec 2026 02:26: "I can't see I'm on creator subscription" (the plan was fetched but the page had already drawn the old one).


def run(w):
    ph = w.bench.phone("planfirst")
    pg = ph.go("hub.html#none", 800)
    pg.evaluate("localStorage.removeItem('cv.plan'); localStorage.removeItem('cv.planUntil')")
    pg.route("**/rest/v1/rpc/my_plan", lambda route, req: route.fulfill(status=200, content_type="application/json", body='{"plan":"creator","until":"2036-12-08T18:11:43Z"}'))
    pg.goto("about:blank"); pg.goto(w.bench.base + "hub.html#me"); pg.wait_for_timeout(5000)
    txt = pg.inner_text("body")
    assert "Creator" in txt, "Me doesn't show the Creator plan the first time: " + txt[:200]
