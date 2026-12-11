TITLE = "Log-in page always offers 'Log in with Face ID' (above Google); before it's set up it explains how; Settings (behind the shortcuts) has a 'Face ID log-in' On/Off switch"
# Owner, 12 Dec 2026 04:22: replaces 103, which tapped the old Settings button that now sits behind the shortcuts.


def run(w):
    pg = w.alice.go("case.html", 6000)
    pg.evaluate("localStorage.removeItem('cv.passkey')")
    pg.evaluate("window.__cvGate.showGate('login')"); pg.wait_for_timeout(400)
    f, g = pg.query_selector("#gFace"), pg.query_selector("#gGoogle")
    assert f and "Face ID" in f.inner_text(), "the log-in page has no 'Log in with Face ID'"
    assert f.bounding_box()["y"] < g.bounding_box()["y"], "Face ID isn't above Google"
    f.click(); pg.wait_for_timeout(300)
    assert "Log in with Google once, then turn it on in Settings" in pg.inner_text("#gate"), "tapping Face ID before setup doesn't explain how to set it up"
    pg.evaluate("document.getElementById('gate').hidden = true")
    pg.evaluate("document.getElementById('tbSettings').click()"); pg.wait_for_timeout(600)
    assert "Face ID log-in" in pg.inner_text("#setSheet"), "Settings has no Face ID log-in switch"
