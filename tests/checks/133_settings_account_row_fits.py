TITLE = "Settings › Account: with a long email, the name and both buttons (Log out, Refresh app) fit inside the sheet on a phone"
# Owner, 12 Dec 2026 19:34: "Alignment of refresh" (Refresh app hung off the right edge and the sheet slid left).


def run(w):
    pg = w.alice.go("tests/blank.html", 300)
    pg.set_viewport_size({"width": 393, "height": 852})
    pg.evaluate("const me = JSON.parse(localStorage.getItem('cv.social.me') || '{}'); me.code = 'applereview'; me.email = 'codevaultreview@gmail.com'; localStorage.setItem('cv.social.me', JSON.stringify(me))")
    pg = w.alice.go("case.html", 6000)
    pg.set_viewport_size({"width": 393, "height": 852}); pg.wait_for_timeout(300)
    pg.evaluate("document.getElementById('tbSettings').click()"); pg.wait_for_timeout(800)
    r = pg.evaluate("""(() => { const a = document.querySelector('.acct'); const bs = [...a.querySelectorAll('button')].map((b) => { const r = b.getBoundingClientRect(); return [b.textContent, Math.round(r.left), Math.round(r.right)]; });
      const s = a.getBoundingClientRect(); return { left: Math.round(s.left), right: Math.round(s.right), bs, sw: document.scrollingElement.scrollWidth, inner: innerWidth }; })()""")
    for t, l, rt in r["bs"]:
        assert l >= 0 and rt <= r["inner"], "the %s button sticks out of the screen: %s" % (t, r)
    assert r["left"] >= 0 and r["right"] <= r["inner"], "the account row is wider than the screen: %s" % r
