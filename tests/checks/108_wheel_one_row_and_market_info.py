TITLE = "Poké Ball wheel shows every slab in ONE row (no second row, even with many slabs); the price has an 'i' that opens 'How we price a slab' in plain words"
# Owner, 11 Dec 2026 13:53: the wheel "is going to have more layers and more layers ... condensed so that it doesn't go to a second row";
# 13:54: "put an i logo and when people click on it, it shows our market rule ... make it look readable to users".


def run(w):
    w.alice.add_slab("s-price", {"name": "Lapras", "grader": "PSA", "grade": "10", "cert": "49999999"},
                     {"sales": [{"g": "PSA 10", "usd": 120, "d": "2026-12-01", "v": "eBay"}]})
    for k in range(22):
        w.alice.add_slab("s-row%02d" % k, {"name": "Row test %d" % k, "grader": "PSA", "grade": "9", "cert": str(50000000 + k)})
    pg = w.alice.go("case.html", 7000)
    pg.click("#ballBtn"); pg.wait_for_timeout(1500)
    ys = pg.evaluate("[...new Set([...document.querySelectorAll('#wheelItems .w-item')].map(b => getComputedStyle(b).getPropertyValue('--y').trim()))]")
    n = pg.evaluate("document.querySelectorAll('#wheelItems .w-item').length")
    assert n >= 22, "not every slab is on the wheel: %d" % n
    assert len(ys) == 1, "the wheel has more than one row: " + str(ys)
    pg.evaluate("[...document.querySelectorAll('#wheelItems .w-item')].find(b => (b._name || '').includes('Lapras')).focus()")
    pg.keyboard.press("Enter"); pg.wait_for_timeout(1500)
    pg.evaluate("window.__cvOpen('value')"); pg.wait_for_timeout(400)
    i = pg.query_selector(".cvrulei")
    assert i, "there's no 'i' by the price"
    i.click(); pg.wait_for_timeout(300)
    t = pg.inner_text("#cvRule")
    for need in ("How we price a slab", "Sold prices only", "last 5 sales", "Estimate"):
        assert need in t, "the market rule sheet is missing " + repr(need)
    pg.click("#cvRule button"); pg.wait_for_timeout(200)
    assert not pg.query_selector("#cvRule"), "'Got it' doesn't close it"
