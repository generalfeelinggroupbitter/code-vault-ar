TITLE = "Display case shortcuts include 'Add slab' (on by default, also for people who already chose their shortcuts) and it opens Add a slab"
# Owner, 11 Dec 2026 13:41: "I'm missing the add a slab button in the option tabs for the display".


def run(w):
    pg = w.alice.go("case.html", 6000)
    pg.evaluate("localStorage.setItem('cv.shortcuts', JSON.stringify(['hold','base'])); localStorage.removeItem('cv.sc.add')"); pg.reload(); pg.wait_for_timeout(5000)
    pg.click("#scToggle"); pg.wait_for_timeout(300)
    a = pg.query_selector("#scAdd")
    assert a and a.is_visible() and "Add slab" in a.inner_text(), "Add slab isn't in the shortcuts for someone who already chose theirs"
    assert "go=add" in (a.get_attribute("href") or ""), "Add slab doesn't open Add a slab"
    pg.click("#scEdit"); pg.wait_for_timeout(300)
    assert "Add a slab" in pg.inner_text("#scSheet"), "Add a slab can't be chosen in Edit"
    pg.evaluate("localStorage.removeItem('cv.shortcuts'); localStorage.removeItem('cv.sc.add')")
