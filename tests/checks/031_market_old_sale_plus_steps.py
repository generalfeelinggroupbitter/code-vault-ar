TITLE = "Market: a PSA 10 with only an old sale and a PSA 9 that has nothing near that date is the middle of the old sale and the PSA 9 stepped up, never just the PSA 9 price"
# Owner, 7 Dec 2026 (Torchic Gold Star PSA 10 showed ~$50.1K = the PSA 9 price).
import datetime


def day(n): return (datetime.date.today() - datetime.timedelta(days=n)).isoformat()


def sale(g, usd, n): return {"g": g, "usd": usd, "d": day(n), "v": "eBay (auction)"}


def run(w):
    pg = w.alice.go("case.html", 3000)
    of = lambda d: pg.evaluate("(d) => { const m = CVMarket.of(d); return m && { v: Math.round(m.v), br: m.br && m.br.kind, lvl: CVMarket.confidence(m).level }; }", d)
    m = of({"grader": "PSA", "grade": "10", "name": "2004 Pokemon Torchic Gold Star", "pop": [["PSA 10", 19]],
            "sales": [sale("PSA 10", 35000, 730), sale("PSA 9", 50000, 5)]})
    assert m and m["br"] == "stacked" and 100000 < m["v"] < 150000 and m["lvl"] == "Low", "stacked: " + str(m)
    assert m["v"] > 50000, "must be above the PSA 9 price: " + str(m)
