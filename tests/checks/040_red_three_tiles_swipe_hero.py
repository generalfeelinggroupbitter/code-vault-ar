TITLE = "Code Red page: three big tiles (Picks, Collectors, Did you know?) that can take a photo, a swipeable hero (Card of the Week, Collector of the week, Did you know?), no Editions"
# Owner, 8 Dec 2026 00:29.


def run(w):
    pg = w.alice.go("hub.html#red", 8000)
    pg.wait_for_timeout(2500)
    r = pg.evaluate("""(() => { const t = [...document.querySelectorAll('.cwpics .cwpic')].map(b => b.innerText.trim()), h = document.querySelector('.cwhero');
        const txt = document.querySelector('.cw') ? document.querySelector('.cw').innerText : '';
        return { tiles: t, h: t.length ? document.querySelector('.cwpics .cwpt').getBoundingClientRect().height : 0, slides: h ? [...h.children].map(s => s.innerText.toUpperCase()) : [], eds: /EDITIONS|BACK ISSUES|EDITION \\d/i.test(txt) }; })()""")
    assert r["tiles"] == ["Picks", "Collectors", "Did you know?"], "tiles: " + str(r["tiles"])
    assert r["h"] >= 90, "tiles must be big enough for a photo: " + str(r["h"])
    assert len(r["slides"]) == 3 and "CARD OF THE WEEK" in r["slides"][0] and "COLLECTOR OF THE WEEK" in r["slides"][1] and "DID YOU KNOW" in r["slides"][2], "hero slides: " + str([s[:40] for s in r["slides"]])
    assert not r["eds"], "Editions must not be on the Code Red page"
    # a photo set for a tile shows on it
    pg.route("**/db/red-tiles.json*", lambda route: route.fulfill(status=200, content_type="application/json", body='{"cards": "https://example.com/p.jpg"}'))
    pg.reload(); pg.wait_for_timeout(3000)
    bg = pg.evaluate("(() => { const b = document.querySelector('.cwpic[data-k=cards] .cwpt'); return b ? getComputedStyle(b).backgroundImage : ''; })()")
    assert "example.com/p.jpg" in bg, "tile photo not shown: " + bg[:80]
