TITLE = "Poké Ball wheel: a long card name in the white name box wraps inside the box and never runs off the screen"
# Owner, 11 Dec 2026 14:30 (screenshot): "2004 Pokémon Japanese Clash Of The Blue Sky Gold Star R..." ran out of the box.


def run(w):
    w.alice.add_slab("s-long", {"name": "2004 Pokemon Japanese Clash Of The Blue Sky Gold Star Rayquaza Holo Extra Long Name", "grader": "PSA", "grade": "9", "cert": "127912786"})
    pg = w.alice.go("case.html", 7000)
    pg.click("#ballBtn"); pg.wait_for_timeout(1500)
    pg.evaluate("""() => { const t = document.getElementById('wheelTip'); t.textContent = '2004 Pokémon Japanese Clash Of The Blue Sky Gold Star Rayquaza Holo · PSA 9 · tap again to show · hold to move'; t.hidden = false; }""")
    pg.wait_for_timeout(200)
    r = pg.evaluate("""() => { const t = document.getElementById('wheelTip'), b = t.getBoundingClientRect(); return [b.left, b.right, innerWidth, t.scrollWidth, t.clientWidth, b.height]; }""")
    left, right, W, sw, cw, h = r
    assert left >= 0 and right <= W, "the name box runs off the screen: %r" % (r,)
    assert sw <= cw + 1, "the words run out of the box: %r" % (r,)
    assert h > 30, "the long name didn't wrap onto a second line: %r" % (r,)
