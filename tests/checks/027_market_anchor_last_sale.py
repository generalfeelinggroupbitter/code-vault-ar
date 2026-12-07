TITLE = "Market rule 6: no sale in 6 months but an older sale: anchor on it, take the ratio to the neighbour grade around that date, apply to the neighbour's price now"
# Owner's rule, 7 Dec 2026 (No Rarity Charizard example).
import datetime


def day(n): return (datetime.date.today() - datetime.timedelta(days=n)).isoformat()


def sale(g, usd, n): return {"g": g, "usd": usd, "d": day(n), "v": "eBay (auction)"}


def run(w):
    pg = w.alice.go("case.html", 3000)
    of = lambda d: pg.evaluate("(d) => { const m = CVMarket.of(d); return m && { kind: m.kind, v: Math.round(m.v), basis: m.basis, br: m.br && m.br.kind }; }", d)
    # PSA 10 sold $600 400 days ago, PSA 9 sold $60 then (10x); PSA 9 now $120 (last week) -> PSA 10 ~ $1200
    m = of({"grader": "PSA", "grade": "10", "sales": [sale("PSA 10", 600, 400), sale("PSA 9", 60, 395), sale("PSA 9", 120, 7)]})
    assert m and m["br"] == "anchored" and abs(m["v"] - 1200) <= 5, "anchored: " + str(m)
    # no PSA 9 sale near that date: use the PSA 9 either side (interpolated), still above the old sale when the 9 has grown
    m = of({"grader": "PSA", "grade": "10", "sales": [sale("PSA 10", 600, 300), sale("PSA 9", 50, 420), sale("PSA 9", 200, 120), sale("PSA 9", 200, 10)]})
    assert m and m["br"] == "anchored" and m["v"] > 600, "interpolated: " + str(m)
    # nothing to compare with: falls back to the plain older-sale rule
    m = of({"grader": "PSA", "grade": "10", "sales": [sale("PSA 10", 600, 400), sale("PSA 9", 120, 7)]})
    assert m and m["br"] != "anchored", "should not anchor without a PSA 9 near that time: " + str(m)
