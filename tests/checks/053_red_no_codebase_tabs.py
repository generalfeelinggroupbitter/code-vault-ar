TITLE = "Code Red: no Code Base / Code Name tabs at the top (they stay on Code Base and Code Name)"
# Owner, 8 Dec 2026 10:09: "Remove the code base and code name tabs as well".


def run(w):
    pg = w.alice.go("hub.html#red", 5000)
    vis = pg.evaluate("(() => { const t = document.querySelector('.top .tabs'); return !!t && getComputedStyle(t).display !== 'none' && t.getBoundingClientRect().height > 0; })()")
    assert not vis, "Code Red still shows the Code Base / Code Name tabs"
    pg.evaluate("[...document.querySelectorAll('.cwpic')].find(b => /Did you know/.test(b.innerText)).click()"); pg.wait_for_timeout(1500)
    vis = pg.evaluate("(() => { const t = document.querySelector('.top .tabs'); return !!t && getComputedStyle(t).display !== 'none' && t.getBoundingClientRect().height > 0; })()")
    assert not vis, "Did you know? still shows the Code Base / Code Name tabs"
    pg = w.alice.go("hub.html#me", 3000)
    vis = pg.evaluate("(() => { const t = document.querySelector('.top .tabs'); return !!t && getComputedStyle(t).display !== 'none'; })()")
    assert vis, "Code Name lost its tabs"
