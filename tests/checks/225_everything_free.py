# Owner, 19 Dec 2026 01:25: "make everything free until i say so, hide the subscription page" (config.js CV_ALL_FREE = true).
TITLE = "Everything free: no scan limit after 10 scans, no free-scan line or badge, no Subscription plans row, #me/plans goes to Code Name, no Try Unlimited pop-up"


def run(w):
    ph = w.bench.phone("freeall")
    ph.ctx.add_init_script("window.__CV_TEST_PLANS = false;")
    pg = ph.go("tests/blank.html", 300)
    pg.evaluate("localStorage.setItem('cv.scansUsed', '25'); localStorage.removeItem('cv.plan')")
    pg = ph.go("index.html?go=scan", 4000)
    assert pg.evaluate("window.CV_ALL_FREE === true"), "the app isn't in free-for-everyone mode"
    fl = pg.query_selector("#freeLeft")
    assert not (fl and fl.is_visible()), "the free-scans line still shows"
    gs = pg.query_selector("#goScan")
    if gs and gs.is_visible(): gs.click(); pg.wait_for_timeout(800)
    sl = pg.query_selector("#scanLimit")
    assert not (sl and sl.is_visible()), "the 'used your free scans' sheet showed"
    pg = ph.go("case.html", 4000)
    b = pg.query_selector("#scanLeft")
    assert not (b and b.is_visible()), "the free-scan badge still shows on the Scan tab"
    pg = ph.go("hub.html#me", 4000)
    assert not pg.query_selector(".planrow"), "the Subscription plans row still shows under Code Name"
    pg = ph.go("hub.html#me/plans", 4000)
    pg.wait_for_timeout(800)
    assert "#me/plans" not in pg.url, "the Subscription plans page still opens: " + pg.url
    assert not pg.query_selector(".yourplan"), "the Subscription plans page still shows"
    assert "CV_ALL_FREE ||" in open("index.html").read() and "if (window.CV_ALL_FREE || t !== \"free\"" in open("index.html").read(), "the Try Unlimited pop-up isn't switched off"
