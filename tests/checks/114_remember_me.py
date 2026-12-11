TITLE = "The log-in page has 'Remember me on this phone' (ticked to start): ticked, a signed-in phone opens straight into the vault; unticked, it asks you to log in each time the app opens"
# Owner, 11 Dec 2026 19:47: "add a remember me while I'm log in".


def run(w):
    pg = w.alice.go("case.html", 6000)
    assert pg.evaluate("document.getElementById('gate').hidden"), "a remembered, signed-in phone doesn't open straight into the vault"
    pg.evaluate("window.__cvGate.showGate('login')"); pg.wait_for_timeout(400)
    box = pg.query_selector("#gRemember")
    assert box and "Remember me" in pg.inner_text("#gate"), "the log-in page has no Remember me"
    assert box.is_checked(), "Remember me isn't ticked to start"
    box.click(); pg.wait_for_timeout(200)
    assert pg.evaluate("localStorage.getItem('cv.remember')") == "0", "unticking Remember me isn't saved"
    pg = w.alice.ctx.new_page(); pg.goto(w.bench.base + "case.html"); pg.wait_for_timeout(6000)
    assert not pg.evaluate("document.getElementById('gate').hidden"), "with Remember me off, opening the app again doesn't ask to log in"
    pg.evaluate("localStorage.setItem('cv.remember', '1')"); pg.close()
