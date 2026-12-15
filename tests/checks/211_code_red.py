TITLE = "Code Red: tiles with photos and words at the bottom, swipeable hero, Card of the Week, Picks, magazine editions, Did you know?"
# Owner, 15 Dec 2026 15:24 ("Just release"): replaces 208. 208 ran 082, whose parts 040 and 060 required the tiles to read just
# "Picks" / "Collectors" with the name under an icon. The owner redesigned the tiles: this week's collector cut out on red with
# "Collector of the week" and only the Instagram name at the bottom, and the Picks tile showing the Card of the Week slab.
# Every other part of 208 runs here unchanged; 053 (no Code Base / Code Name tabs) is run directly instead of through 082.
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from group import run_parts

PARTS = "053_red_no_codebase_tabs 019_card_of_week 063_picks_page_four_bands 020_magazine_editions 044_dyk_images_exist 045_red_no_bar_dyk_no_date 047_dyk_no_tiles 049_dyk_one_screen 050_dyk_no_fine_print 051_dyk_tap_image_no_scroll 052_dyk_tap_image_random 058_dyk_back_clear_tint 059_dyk_tile_peek 061_dyk_light_shade_everywhere".split()


def tiles(w):
    pg = w.alice.go("hub.html#red", 8000)
    pg.wait_for_timeout(3000)
    r = pg.evaluate("""(() => { const t = [...document.querySelectorAll('.cwpics .cwpic')], h = document.querySelector('.cwhero');
        const txt = document.querySelector('.cw') ? document.querySelector('.cw').innerText : '';
        const cr = document.querySelector('.cwpic[data-k=cr] .cwpt'), who = cr && cr.querySelector('.crwho');
        const cb = cr ? cr.getBoundingClientRect() : null, wb = who ? who.getBoundingClientRect() : null;
        return { keys: t.map(b => b.dataset.k), h: t.length ? t[0].querySelector('.cwpt').getBoundingClientRect().height : 0,
          slides: h ? [...h.children].map(s => s.innerText.toUpperCase()) : [], eds: /EDITIONS|BACK ISSUES|EDITION \\d/i.test(txt),
          crText: who ? who.innerText.toUpperCase() : (cr ? cr.innerText.toUpperCase() : ''), crImg: !!(cr && cr.querySelector('.crpk')),
          gapBottom: cb && wb ? cb.bottom - wb.bottom : -1, whoTop: cb && wb ? (wb.top - cb.top) / cb.height : -1 }; })()""")
    assert r["keys"] == ["cards", "cr", "facts"], "tiles: " + str(r["keys"])
    assert r["h"] >= 90, "tiles must be big enough for a photo: " + str(r["h"])
    assert len(r["slides"]) == 3 and "CARD OF THE WEEK" in r["slides"][0] and "COLLECTOR OF THE WEEK" in r["slides"][1] and "DID YOU KNOW" in r["slides"][2], "hero slides: " + str([s[:40] for s in r["slides"]])
    assert not r["eds"], "Editions must not be on the Code Red page"
    if r["crImg"]:   # a collector is on: photo, "Collector of the week" and the @name, all at the bottom
        assert "COLLECTOR OF THE WEEK" in r["crText"] and "@" in r["crText"], "Collectors tile words: " + r["crText"]
        assert 0 <= r["gapBottom"] <= 14 and r["whoTop"] >= 0.5, "Collectors tile words must sit at the bottom: " + str(r)
    # a photo set for a tile still shows on it
    pg.route("**/db/red-tiles.json*", lambda route: route.fulfill(status=200, content_type="application/json", body='{"cards": "https://example.com/p.jpg"}'))
    pg.reload(); pg.wait_for_timeout(3000)
    bg = pg.evaluate("(() => { const b = document.querySelector('.cwpic[data-k=cards] .cwpt'); return b ? getComputedStyle(b).backgroundImage : ''; })()")
    assert "example.com/p.jpg" in bg, "tile photo not shown: " + bg[:80]
    return "tiles ok"


def run(w):
    notes = run_parts(w, PARTS)
    return (notes or "") + "; " + tiles(w)
