TITLE = "Display case shortcuts stay hidden behind a round button by the logo; tapping it opens the row (Settings first, then the chosen shortcuts and Edit) and tapping again closes it; the choice of shortcuts sticks"
# Owner, 10 Dec 2026 14:40: shortcuts people choose, Settings first and fixed; 11 Dec 01:49: "This tab I want it to open only when I expand".

VIS = "[...document.querySelectorAll('#shortBar .sc')].filter(b => !b.hidden && b.offsetParent !== null).map(b => b.dataset.sc)"


def run(w):
    pg = w.alice.go("case.html", 6000)
    pg.evaluate("localStorage.removeItem('cv.shortcuts')"); pg.reload(); pg.wait_for_timeout(5000)
    assert pg.evaluate(VIS) == [], "the shortcuts show before being opened"
    pg.click("#scToggle"); pg.wait_for_timeout(300)
    v = pg.evaluate(VIS)
    assert v and v[0] == "settings" and v[-1] == "edit", "opening doesn't show Settings first and Edit last: " + str(v)
    under = pg.evaluate("(() => { const b = document.getElementById('shortBar').getBoundingClientRect(), t = document.querySelector('.stage, #stage'); return [b.bottom, t ? t.getBoundingClientRect().top : 9999]; })()")
    assert under[0] <= under[1] + 1, "the open row runs into the display below: " + str(under)
    pg.click("#scEdit"); pg.wait_for_timeout(300)
    assert not pg.query_selector("#scSheet input[data-k=settings]"), "Settings can be switched off"
    pg.check("#scSheet input[data-k=crew]"); pg.click("#scDone"); pg.wait_for_timeout(200)
    assert "crew" in pg.evaluate(VIS), "a chosen shortcut doesn't show"
    pg.click("#scToggle"); pg.wait_for_timeout(300)
    assert pg.evaluate(VIS) == [], "tapping the button again doesn't close the row"
    pg.reload(); pg.wait_for_timeout(5000); pg.click("#scToggle"); pg.wait_for_timeout(300)
    assert "crew" in pg.evaluate(VIS), "the chosen shortcuts didn't stick"
    pg.evaluate("localStorage.removeItem('cv.shortcuts')")
