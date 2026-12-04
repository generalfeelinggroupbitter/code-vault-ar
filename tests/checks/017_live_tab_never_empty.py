TITLE = "Live tab: a card with no live auctions still shows a clear message, its last sold price, eBay / Alt / Goldin links and a solid panel (display and AR)"
# Owner's report, 4 Dec 2026: "live tab background is messy, doesn't show anything".


def look(pg, where):
    txt = pg.evaluate("window.__cvOpen('live')")
    assert "Nothing live on file" in txt, where + ": Live tab has no clear message: " + txt[:120]
    assert "Last sold" in txt, where + ": Live tab doesn't show the last sold price"
    links = pg.evaluate("[...document.querySelectorAll('.v2links a')].map((a) => a.textContent + '|' + a.href)")
    assert len(links) == 3 and any("ebay.com" in l for l in links) and any("alt.xyz" in l for l in links) and any("goldin.co" in l for l in links), where + ": links: " + str(links)
    bg = pg.evaluate("(() => { const e = document.querySelector('.cvd.v2.solid, .info.v2.solid'); return e ? getComputedStyle(e).backgroundColor : ''; })()")
    assert bg and float(bg.split(",")[3].strip(" )") or 1) >= 0.95, where + ": Live panel is see-through (messy over the camera): " + bg
    vis = pg.evaluate("[...document.querySelectorAll('.v2links a')].every((a) => { const r = a.getBoundingClientRect(); return r.width > 40 && r.height > 20 && getComputedStyle(a).position !== 'absolute'; })")
    assert vis, where + ": a link button is out of place"


def run(w):
    for sid in (w.OLD, w.NEW):
        look(w.alice.go("case.html?show=" + sid, 8000), "display " + sid)
        look(w.alice.go("index.html?go=vault&slab=" + sid, 7000), "vault " + sid)
    look(w.bob.go("case.html?vault=alice&show=" + w.NEW, 9000), "friend's display")
