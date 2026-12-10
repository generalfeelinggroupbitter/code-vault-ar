TITLE = "Display case top: red 'Hold your slab' on top, settings and add in a row under it; no vendor-list button there"
# Owner, 10 Dec 2026 14:27: "Move this 3 black buttons to below the red one"; 14:32: "Remove vendor list from there".


def run(w):
    pg = w.alice.go("case.html", 6000)
    assert not pg.query_selector(".topacts #tbList, .topacts a[href='list.html']"), "the vendor list button is still at the top of the display case"
    r = pg.evaluate("""(() => { const b = (id) => document.getElementById(id).getBoundingClientRect(); const h = b('holdTop'), xs = ['tbSettings', 'addTop'].map(b);
      const t = document.querySelector('.stage, #stage'); return { h: [h.top, h.bottom], xs: xs.map(x => [x.top, x.bottom, x.left, x.right]), stage: t ? t.getBoundingClientRect().top : 9999 }; })()""")
    for x in r["xs"]:
        assert x[0] >= r["h"][1], "a black button isn't below the red one: %s" % r
    assert len({round(x[0]) for x in r["xs"]}) == 1 and r["xs"][0][3] <= r["xs"][1][2], "settings and add aren't side by side: %s" % r["xs"]
    assert max(x[1] for x in r["xs"]) <= r["stage"] + 1, "the buttons run into the display below"
