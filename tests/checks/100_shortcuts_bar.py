TITLE = "Display case shortcuts: one tidy row with Settings always first (can't be removed), then the chosen shortcuts and Edit; Edit lets people pick Hold your AR, Code Base, Code Red, Vault, Scans, Crew and Messages, and the choice sticks"
# Owner, 10 Dec 2026 14:40: "Clean this up it looks a bit messy, it can be a short cuts tab then people can choose to add categories
# 1) code base 2) code red 3) hold your ar 4) vault 5) scans 6) settings (non removable) put it first 7) crew 8) messages".

VIS = "[...document.querySelectorAll('#shortBar .sc')].filter(b => !b.hidden && getComputedStyle(b).display !== 'none').map(b => b.dataset.sc)"


def run(w):
    pg = w.alice.go("case.html", 6000)
    pg.evaluate("localStorage.removeItem('cv.shortcuts')"); pg.reload(); pg.wait_for_timeout(5000)
    v = pg.evaluate(VIS)
    assert v[0] == "settings" and v[-1] == "edit", "Settings isn't first or Edit isn't last: " + str(v)
    tops = pg.evaluate("[...document.querySelectorAll('#shortBar .sc')].filter(b => !b.hidden).map(b => Math.round(b.getBoundingClientRect().top))")
    assert len(set(tops)) == 1, "the shortcuts aren't in one row: " + str(tops)
    under = pg.evaluate("(() => { const b = document.getElementById('shortBar').getBoundingClientRect(), t = document.querySelector('.stage, #stage'); return [b.bottom, t ? t.getBoundingClientRect().top : 9999]; })()")
    assert under[0] <= under[1] + 1, "the shortcuts run into the display below: " + str(under)
    pg.click("#scEdit"); pg.wait_for_timeout(400)
    txt = pg.inner_text("#scSheet")
    for need in ("Settings", "always on", "Hold your AR", "Code Base", "Code Red", "Vault", "Scans", "Crew", "Messages"):
        assert need in txt, "the shortcut chooser is missing " + repr(need)
    assert not pg.query_selector("#scSheet input[data-k=settings]"), "Settings can be switched off"
    for k in ("crew", "msgs"):
        pg.check("#scSheet input[data-k=%s]" % k)
    pg.uncheck("#scSheet input[data-k=red]"); pg.click("#scDone"); pg.wait_for_timeout(300)
    v = pg.evaluate(VIS)
    assert "crew" in v and "msgs" in v and "red" not in v and v[0] == "settings", "the chosen shortcuts don't show: " + str(v)
    pg.reload(); pg.wait_for_timeout(5000)
    assert pg.evaluate(VIS) == v, "the choice didn't stick after reopening"
    href = pg.evaluate("[document.getElementById('scCrew').getAttribute('href'), document.getElementById('scMsgs').getAttribute('href')]")
    assert "crew" in href[0] and "messages" in href[1], "Crew or Messages go to the wrong place: " + str(href)
    pg.evaluate("localStorage.removeItem('cv.shortcuts')")
