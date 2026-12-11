TITLE = "The guide (from Settings) walks through everything on the main screen as it is now: vault, shortcuts button, Settings, Hold your AR, Add a slab, picking shortcuts, Poké Ball, Code Base, Code Red, Scan & Check, Vault and Code Name; each shortcut step highlights a visible button"
# Owner, 11 Dec 2026 13:44: "because we edited some stuff on the app, can we have a look at the tutorials ... I want everything to be included."

WANT = ["This is your vault", "Your shortcuts", "Settings", "Hold your AR", "Add a slab", "Pick your shortcuts", "Switch slabs", "Code Base", "Code Red", "Scan & Check", "Your Vault", "Code Name"]


def run(w):
    pg = w.alice.go("case.html", 6000)
    pg.evaluate("window.__cvGate.startTour()"); pg.wait_for_timeout(500)
    seen = []
    for i in range(len(WANT) + 2):
        c = pg.query_selector(".tcard")
        if not c: break
        t = c.query_selector("h3").inner_text(); seen.append(t)
        if t in ("Settings", "Hold your AR", "Add a slab", "Pick your shortcuts"):
            ring = pg.evaluate("(() => { const r = document.querySelector('.tring'); return r && getComputedStyle(r).display !== 'none' ? r.getBoundingClientRect().width : 0; })()")
            assert ring > 0, "the guide step '" + t + "' doesn't highlight a visible button (shortcuts closed?)"
        nx = c.query_selector(".tnext")
        if nx.inner_text() == "Done": nx.click(); break
        nx.click(); pg.wait_for_timeout(250)
    assert seen == WANT, "the guide's steps are " + str(seen)
    assert not pg.query_selector(".tcard"), "Done doesn't close the guide"
