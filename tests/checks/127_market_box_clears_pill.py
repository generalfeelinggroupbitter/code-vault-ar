TITLE = "On a phone the open market box ends above the price pill and the bottom tabs, so nothing covers its buttons"
# Owner, 12 Dec 2026 13:02: "It overlaps the bottom tab" (the Market/Last sale/History pill sat on top of
# "Try it in AR" and "Add to vendor list", and the box ran under the tab bar).


def run(w):
    pg = w.alice.go("tests/blank.html", 300)
    pg.set_viewport_size({"width": 393, "height": 852})
    pg = w.alice.go("case.html?show=" + w.OLD, 8000)
    pg.set_viewport_size({"width": 393, "height": 852}); pg.wait_for_timeout(400)
    # like the iPhone app: the display runs to the bottom of the screen, under the tab bar
    pg.evaluate("(() => { const s = document.getElementById('stage'); s.style.height = innerHeight + 'px'; dispatchEvent(new Event('resize')); })()"); pg.wait_for_timeout(1500)
    pg.evaluate("window.__cvOpen('market')"); pg.wait_for_timeout(1500)
    r = pg.evaluate("""(() => {
      const d = document.querySelector('.cvd.v2'), tb = document.getElementById('tabbar');
      const b0 = document.querySelector('.cvbar'), bar = b0 && getComputedStyle(b0).display !== 'none' ? b0 : null;
      return { box: d && !d.hidden ? Math.round(d.getBoundingClientRect().bottom) : null,
               tab: Math.round(tb.getBoundingClientRect().top),
               bar: bar ? Math.round(bar.getBoundingClientRect().top) : null };
    })()""")
    assert r["box"] is not None, "couldn't open the market box"
    assert r["box"] <= r["tab"], "the market box runs under the bottom tabs (box ends at %d, tabs start at %d)" % (r["box"], r["tab"])
    if r["bar"] is not None:
        assert r["box"] <= r["bar"], "the price pill covers the bottom of the market box (box ends at %d, pill starts at %d)" % (r["box"], r["bar"])
