TITLE = "Last-month market rule (owner, 8 Dec 2026): last 5 in the last month, lone sale stands, neighbours with steps, the latest sale when nobody sold, matching grades; same price everywhere; vendor price only in Scan & Check"
# Owner: agreed 8 Dec 2026 12:42, step 4 set 17:23 ("we use the latest sale ... with the step multiplier"), switched on 17:24. The same rule must drive the display case, the AR/vault pointers and the vault list.
import datetime


def day(n): return (datetime.date.today() - datetime.timedelta(days=n)).isoformat()


def sale(g, usd, n): return {"g": g, "usd": usd, "d": day(n), "v": "eBay (auction)"}


def run(w):
    pg = w.alice.go("case.html", 3000)
    of = lambda d: pg.evaluate("(d) => { const m = CVMarket.of(d); return m && { kind: m.kind, v: Math.round(m.v), n: m.n, text: m.text, label: m.label }; }", d)
    def ck(name, d, kind, v, tol=1, lab=None):
        m = of(d); assert m and m["kind"] == kind and abs(m["v"] - v) <= tol and (lab is None or lab in (m["label"] or "")), name + ": " + str(m)
    P = lambda *s: {"grader": "PSA", "grade": "9", "sales": [sale(*x) for x in s]}
    # 1. the last 5 sales in the LAST MONTH, newest counting most (5,4,3,2,1); older sales don't count
    ck("last month weighted", P(("PSA 9", 100, 5), ("PSA 9", 200, 20), ("PSA 9", 300, 28), ("PSA 9", 9999, 60), ("PSA 9", 9999, 300)), "last5", 183)
    # 2. one sale in the last month stands alone
    ck("lone sale stands", P(("PSA 9", 100, 10), ("PSA 8", 40, 12), ("PSA 10", 400, 12)), "last5", 100)
    # 3. no sale in the last month: both neighbours sold in the last month -> between them; the old PSA 9 sale is not used
    ck("between neighbours", P(("PSA 9", 50, 200), ("PSA 8", 100, 10), ("PSA 10", 400, 10)), "nearby", 200)
    # 3. one neighbour sold in the last month -> stepped with the multiplier (vintage 8 -> 9 = 1 / .52)
    ck("one neighbour stepped", P(("PSA 8", 100, 10)), "nearby", 192, 3, "PSA 8")
    # 4. nobody sold in the last month: THE LATEST sale among this grade and its neighbours (owner, 8 Dec 2026 17:23)
    ck("own sale is the latest", P(("PSA 9", 500, 60), ("PSA 8", 100, 200)), "older", 500)
    ck("neighbour's sale is the latest, stepped", P(("PSA 9", 500, 200), ("PSA 8", 100, 60)), "nearby", 192, 3, "PSA 8")
    # 2b. matching grades: a CGC 10 with no sale, priced from a PSA 9 sale with the vintage ratio 1.57
    ck("matching grade", {"grader": "CGC", "grade": "10", "sales": [sale("PSA 9", 1000, 5)]}, "nearby", 1570, 2)
    # outliers and sister cards never count; no sales at all gives nothing
    m = of({"grader": "PSA", "grade": "9", "sales": [sale("PSA 9", 100, 5), {**sale("PSA 9", 9000, 6), "x": "outlier"}, sale("Sister · PSA 9", 9000, 7)]})
    assert m and m["v"] == 100, "outliers/sisters counted: " + str(m)
    assert of({"grader": "PSA", "grade": "9", "sales": []}) is None
    # vendor price: 70 to 95 percent only
    pcts = pg.evaluate("(() => { CVMarket.setVendor({ on: true, pct: 80 }); const h = CVMarket.vendorHead({ v: 1000, text: '$1,000' }); CVMarket.setVendor({ on: true, pct: 50 }); const bad = CVMarket.vendor().pct; CVMarket.setVendor({ on: false, pct: 80 }); return [h.big, bad, CVMarket.vendorHead({ v: 1000, text: '$1,000' })]; })()")
    assert pcts[0] == "$800" and pcts[1] == 80 and pcts[2] is None, "vendor price: " + str(pcts)

    # the same number in every place, for the old slab and the new one
    for sid in (w.OLD, w.NEW):
        pg = w.alice.go("case.html?show=" + sid, 8000)
        x = pg.evaluate("window.__cvCaseData()"); want = pg.evaluate("(d) => CVMarket.of(d).text", x["data"])
        mk = pg.evaluate("window.__cvOpen('value')")
        assert want in mk, sid + ": display Market tab shows " + mk[:60].replace("\n", " ") + ", rule says " + want
        assert "Vendor price" not in mk, sid + ": the display's Market tab must not have the vendor price switch"
        sales = pg.evaluate("window.__cvOpen('sales')")
        assert "Recent transactions" in sales and ("POP REPORT" in sales.upper()), sid + ": display Sales tab has no pop report / transactions"
        assert pg.evaluate("document.querySelectorAll('.mktx').length") > 0, sid + ": no transactions listed on the display"
        # tapping a grade in the pop report filters the transactions to that grade
        g = pg.evaluate("(() => { const b = [...document.querySelectorAll('.mkpop button')].find(e => e.dataset.g !== 'all' && e.getAttribute('aria-pressed') !== 'true'); b.click(); return b.dataset.g; })()")
        rows = pg.evaluate("[...document.querySelectorAll('.mktx .mkp small')].map(e => e.textContent.toLowerCase())")
        assert all(r == g for r in rows), sid + ": picking " + g + " still lists " + str(rows[:3])

        pg = w.alice.go("index.html?go=vault&slab=" + sid, 7000)
        pts = [e.inner_text().replace("\n", " | ") for e in pg.query_selector_all(".co")]
        assert any(want in p for p in pts[:1]), sid + ": pointer shows " + str(pts[:1]) + ", rule says " + want
        tile = pg.evaluate("(() => { const t = document.querySelector('.vt.active .val'); return t ? t.textContent : ''; })()")
        assert tile == want, sid + ": vault list shows " + tile + ", rule says " + want
        mk = pg.evaluate("window.__cvOpen('value')")
        assert want in mk and "Vendor price" not in mk, sid + ": vault/AR Market tab: " + mk[:60].replace("\n", " ")
        sales = pg.evaluate("window.__cvOpen('sales')")
        assert "Recent transactions" in sales and pg.evaluate("document.querySelectorAll('.mktx').length") > 0, sid + ": vault/AR Sales tab has no transactions"
    # a friend sees the same number on the owner's slab
    pg = w.bob.go("case.html?vault=alice&show=" + w.NEW, 9000)
    x = pg.evaluate("window.__cvCaseData()"); want = pg.evaluate("(d) => CVMarket.of(d).text", x["data"])
    assert want in pg.evaluate("window.__cvOpen('value')"), "friend's display shows a different market price"
