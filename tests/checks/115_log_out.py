TITLE = "Log out really logs you out: from Code Base (Me › Log out) or the vault's settings, opening the app again shows the log-in page, not your vault"
# Owner, 12 Dec 2026 02:13: "I can't log out" (Code Base's Log out only went back to the vault, and the saved Google session signed him straight back in).


def run(w):
    ph = w.bench.phone("logout1"); pg = ph.go("case.html", 6000)
    assert pg.evaluate("document.getElementById('gate').hidden"), "a signed-in phone doesn't open into the vault"
    pg.goto("about:blank"); pg.goto(w.bench.base + "case.html#logout"); pg.wait_for_timeout(5000)   # what Code Base's Log out opens
    assert not pg.evaluate("document.getElementById('gate').hidden"), "Code Base's Log out didn't show the log-in page"
    assert not pg.evaluate("localStorage.getItem('cv.auth')"), "Code Base's Log out left the Google session on the phone"
    pg2 = ph.ctx.new_page(); pg2.goto(w.bench.base + "case.html"); pg2.wait_for_timeout(6000)
    assert not pg2.evaluate("document.getElementById('gate').hidden"), "after logging out, opening the app again went straight back into the vault"
    pg2.close()
