TITLE = "Display case top: the red 'Hold your slab' button sits on top, with the three black buttons (vendor list, settings, add) in a row under it, nothing overlapping"
# Owner, 10 Dec 2026 14:27: "Move this 3 black buttons to below the red one".


def run(w):
    pg = w.alice.go("case.html", 6000)
    r = pg.evaluate("""(() => { const b = (id) => document.getElementById(id).getBoundingClientRect(); const h = b('holdTop'), xs = ['tbList', 'tbSettings', 'addTop'].map(b);
      const t = document.querySelector('.stage, #stage'); return { h: [h.top, h.bottom, h.left, h.right], xs: xs.map(x => [x.top, x.bottom, x.left, x.right]), stage: t ? t.getBoundingClientRect().top : 9999 }; })()""")
    ht, hb, hl, hr = r["h"]
    for t, b, l, rr in r["xs"]:
        assert t >= hb, "a black button isn't below the red one: %s vs %s" % ([t, b, l, rr], r["h"])
    tops = {round(x[0]) for x in r["xs"]}
    assert len(tops) == 1, "the three black buttons aren't in one row: %s" % r["xs"]
    xs = sorted(r["xs"], key=lambda x: x[2])
    assert all(xs[i][3] <= xs[i + 1][2] for i in range(2)), "the black buttons overlap: %s" % xs
    assert max(x[1] for x in xs) <= r["stage"] + 1, "the buttons run into the display below"
