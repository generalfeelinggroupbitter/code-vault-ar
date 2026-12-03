TITLE = "Scan & Check: 3 free scans shown; opening the camera doesn't use one; owner is unlimited"


def run(w):
    pg = w.bob.go("tests/blank.html", 300)
    pg.evaluate("localStorage.removeItem('cv.scansUsed')")
    pg = w.bob.go("index.html?go=scan", 5000)
    used = pg.evaluate("localStorage.getItem('cv.scansUsed') || '0'")
    assert used in ("0", None), "just opening Scan used a free scan (" + str(used) + ")"
    fl = pg.evaluate("(document.getElementById('freeLeft') || {}).textContent || ''")
    assert fl.startswith("3 free scans"), "the free-scans line on Scan says: " + repr(fl)
    pg = w.bob.go("case.html", 4000)
    badge = pg.query_selector("#scanLeft")
    assert badge and badge.is_visible() and badge.inner_text().strip() == "3", "the Scan tab badge doesn't show 3 (" + (badge.inner_text() if badge else "missing") + ")"
    pg = w.alice.go("index.html?go=scan", 4000)
    fl = pg.query_selector("#freeLeft")
    assert not (fl and fl.is_visible()), "the owner is shown a free-scan limit"
    pg = w.alice.go("case.html", 3000)
    b = pg.query_selector("#scanLeft")
    assert not (b and b.is_visible()), "the owner is shown a free-scan badge"
