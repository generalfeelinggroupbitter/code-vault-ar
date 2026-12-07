TITLE = "Market rule everywhere (recency-weighted, 7 Dec 2026): last 5 sales of the grade in 6 months, else nearby grades, else older sales; vendor 70-95%; Sales tab shows pop report and transactions"
# Owner's rule, 4 Dec 2026. The same rule must drive the display case, the AR/vault pointers and the vault list.
import datetime


def day(n): return (datetime.date.today() - datetime.timedelta(days=n)).isoformat()


def sale(g, usd, n): return {"g": g, "usd": usd, "d": day(n), "v": "eBay (auction)"}


def run(w):
    pg = w.alice.go("case.html", 3000)
    of = lambda d: pg.evaluate("(d) => { const m = CVMarket.of(d); return m && { kind: m.kind, v: Math.round(m.v), n: m.n, text: m.text, label: m.label }; }", d)
    # 1. seven PSA 9 sales in 6 months: the newest five only (100..500 -> 300); the 600/700 and an old 9,999 don't count
    s = [sale("PSA 9", u, n) for u, n in ((100, 5), (200, 20), (300, 40), (400, 55), (500, 90), (600, 120), (700, 150), (9999, 300))]
    m = of({"grader": "PSA", "grade": "9", "sales": s})
    assert m and m["kind"] == "last5" and m["n"] == 5 and abs(m["v"] - 286) <= 1, "last 5 in 6 months: " + str(m)
    # fewer than five in 6 months: the average of the ones there are; sales older than 6 months are left out
    m = of({"grader": "PSA", "grade": "9", "sales": [sale("PSA 9", 100, 10), sale("PSA 9", 300, 100), sale("PSA 9", 5000, 200)]})
    assert m and m["kind"] == "last5" and m["n"] == 2 and m["v"] == 180, "fewer than 5 in 6 months: " + str(m)
    # thin (one sale) is blended 50/50 with the grades around it: 100 and sqrt(40*400)=126.5 -> 113
    m = of({"grader": "PSA", "grade": "9", "sales": [sale("PSA 9", 100, 10), sale("PSA 8", 40, 30), sale("PSA 10", 400, 30)]})
    assert m and m["kind"] == "last5" and abs(m["v"] - 113) <= 2, "thin blend: " + str(m)
    # 2. no PSA 9 sale in 6 months: priced between PSA 8 and PSA 10 from their 6-month sales, never from the old PSA 9 sale
    m = of({"grader": "PSA", "grade": "9", "sales": [sale("PSA 9", 50, 400), sale("PSA 8", 100, 30), sale("PSA 10", 400, 30)]})
    assert m and m["kind"] == "nearby" and m["v"] == 200 and m["text"].startswith("~"), "nearby grades: " + str(m)
    # 3. nothing in 6 months anywhere: the grade's older sales, marked as an estimate
    m = of({"grader": "PSA", "grade": "9", "sales": [sale("PSA 9", 500, 400), sale("PSA 9", 700, 420)]})
    assert m and m["kind"] == "older" and m["v"] == 600 and "Estimate" in m["label"], "older sales: " + str(m)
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
        assert "Vendor price" in mk, sid + ": no vendor switch in the display's Market tab"
        pg.evaluate("document.querySelector('.mksw').click()"); on = pg.evaluate("document.querySelector('.cvd').innerText")
        assert "70%" in on and "95%" in on and "% of market" in on, sid + ": vendor percentages missing on the display"
        pg.evaluate("document.querySelector('.mksw').click()")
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
        assert want in mk and "Vendor price" in mk, sid + ": vault/AR Market tab: " + mk[:60].replace("\n", " ")
        sales = pg.evaluate("window.__cvOpen('sales')")
        assert "Recent transactions" in sales and pg.evaluate("document.querySelectorAll('.mktx').length") > 0, sid + ": vault/AR Sales tab has no transactions"
    # a friend sees the same number on the owner's slab
    pg = w.bob.go("case.html?vault=alice&show=" + w.NEW, 9000)
    x = pg.evaluate("window.__cvCaseData()"); want = pg.evaluate("(d) => CVMarket.of(d).text", x["data"])
    assert want in pg.evaluate("window.__cvOpen('value')"), "friend's display shows a different market price"
