TITLE = "Code Red redesign: three big numbered cards that wiggle (no tiles, no swipe, no Open button) open Picks, Collector and Did you know; Picks has a cover and four price-range rows"
# Owner, 16 Dec 2026 00:09-00:16: "it looks pretty inhorent", "I want it classy and easy to understand and click", "can we make it wiggle
# without the open tab", "I only want to apply page 1 and 2" (the canvas's Code Red home and Picks page).


def run(w):
    pg = w.alice.go("hub.html#red", 6000)
    st = pg.evaluate("""() => ({ cards: [...document.querySelectorAll('.crc')].map(b => ({ t: b.innerText, anim: getComputedStyle(b).animationName, bg: getComputedStyle(b).backgroundColor, h: b.getBoundingClientRect().height })),
      tiles: document.querySelectorAll('.cwpics, .cwhero').length, open: /\\bOpen\\b/.test(document.querySelector('.crcs').innerText), bg: getComputedStyle(document.body).backgroundColor })""")
    c = st["cards"]
    assert len(c) == 3, "the front doesn't have exactly three cards: %d" % len(c)
    assert c[0]["t"].startswith("01") and "PICKS" in c[0]["t"].upper() and c[1]["t"].startswith("02") and c[2]["t"].startswith("03"), "cards aren't numbered 01 Picks, 02 Collector, 03 Did you know: " + str([x["t"][:20] for x in c])
    assert all(x["anim"] == "crwig" for x in c), "the cards don't wiggle"
    assert len({x["bg"] for x in c}) == 3, "two cards share a colour"
    assert all(x["h"] >= 150 for x in c), "the cards are too small to be easy to tap"
    assert st["tiles"] == 0, "the old tiles or swipe strip are still on the front"
    assert not st["open"], "the cards still have an Open button"
    assert st["bg"] in ("rgb(247, 241, 234)",), "the page isn't on the warm paper background: " + st["bg"]
    pg.click(".crc.c1"); pg.wait_for_timeout(2500)
    pk = pg.evaluate("() => ({ cover: !!document.querySelector('.crpc'), rows: [...document.querySelectorAll('.crt')].map(r => r.innerText) })")
    assert pk["cover"], "the Picks page has no cover"
    assert len(pk["rows"]) == 4 and "UNDER $1,000" in pk["rows"][0].upper() and "$10,000 AND MORE" in pk["rows"][3].upper(), "the Picks page doesn't list the four price ranges: " + str(pk["rows"])
    pg.click(".cwback"); pg.wait_for_timeout(800)
    pg.click(".crc.c2"); pg.wait_for_timeout(2500)
    assert pg.evaluate("!!document.querySelector('.kfiss, .kfpage, .kfv')"), "the Collector card didn't open the collector issue"
