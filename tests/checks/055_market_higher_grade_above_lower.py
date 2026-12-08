TITLE = "Market rule: a higher grade is never estimated at (or below) the grade under it because of one far-away sale (No Rarity Machamp CGC 9 vs CGC 8)"
# Owner, 8 Dec 2026 16:59: "the cgc 8 pricing is 1200, why the market estimate is 1200 as well for cgc 9".


def run(w):
    pg = w.alice.go("case.html", 3000)
    r = pg.evaluate("""async () => { const d = await (await fetch('db/cards/machamp-japanese-base-set-no-rarity-68-holo.json')).json();
      const at = (g) => { const m = CVMarket.of({ ...d, grader: 'CGC', grade: g }); return m && Math.round(m.v); };
      return { c9: at('9'), c8: at('8') }; }""")
    assert r["c9"] and r["c8"], "no estimate: " + str(r)
    assert r["c9"] > r["c8"], "CGC 9 (%s) is not above CGC 8 (%s)" % (r["c9"], r["c8"])
