TITLE = "Market rule 4 and 5: a neighbour grade with no sale in the last month is moved by 1.5x its own 6-month trend; a grade 10 with only a 9 nearby is 4x the 9 (pop under 20) or 3x (pop 20 or more)"
# Owner's rule, 4 Dec 2026. Added to the market rule in market.js; every page uses it.
import datetime


def day(n): return (datetime.date.today() - datetime.timedelta(days=n)).isoformat()


def sale(g, usd, n): return {"g": g, "usd": usd, "d": day(n), "v": "eBay (auction)"}


def run(w):
    pg = w.alice.go("case.html", 3000)
    of = lambda d: pg.evaluate("(d) => { const m = CVMarket.of(d); return m && { kind: m.kind, v: Math.round(m.v), text: m.text, basis: m.basis, br: !!m.br }; }", d)
    # rule 4: PSA 8 sold $80 (120 days ago) then $100 (60 days ago), nothing in the last month: trend +25%, x1.5 = +37.5% -> $137.5.
    # PSA 10 sold $400 two weeks ago, so PSA 9 sits between them (geometric): sqrt(137.5 * 400) = 234.5
    m = of({"grader": "PSA", "grade": "9", "sales": [sale("PSA 8", 80, 120), sale("PSA 8", 100, 60), sale("PSA 10", 400, 14)]})
    assert m and m["kind"] == "nearby" and abs(m["v"] - 235) <= 2, "rule 4 rise: " + str(m)
    assert "6-month trend" in m["basis"], "rule 4 not explained: " + str(m)
    # a falling neighbour is lowered: PSA 8 $100 -> $80 is -20%, x1.5 = -30% -> $56; PSA 10 $400 -> sqrt(56 * 400) = 149.7
    m = of({"grader": "PSA", "grade": "9", "sales": [sale("PSA 8", 100, 120), sale("PSA 8", 80, 60), sale("PSA 10", 400, 14)]})
    assert m and abs(m["v"] - 150) <= 2, "rule 4 fall: " + str(m)
    # a neighbour that sold within the last month is not moved: its plain 6-month average (80 and 100 = 90) -> sqrt(90 * 400) = 190
    m = of({"grader": "PSA", "grade": "9", "sales": [sale("PSA 8", 80, 120), sale("PSA 8", 100, 10), sale("PSA 10", 400, 14)]})
    assert m and abs(m["v"] - 190) <= 2 and "6-month trend" not in m["basis"], "fresh neighbour moved: " + str(m)
    # a single sale has no trend: left as it is
    m = of({"grader": "PSA", "grade": "9", "sales": [sale("PSA 8", 100, 90), sale("PSA 10", 400, 14)]})
    assert m and m["v"] == 200, "single sale moved: " + str(m)
    # rule 5: PSA 10 with only a PSA 9 nearby (sold last week): x4 when the PSA 10 pop is under 20, x3 when 20 or more
    base = [sale("PSA 9", 100, 7), sale("PSA 9", 100, 9)]
    m = of({"grader": "PSA", "grade": "10", "sales": base, "pop": [["PSA 10", 12], ["PSA 9", 300]]})
    assert m and m["kind"] == "nearby" and m["v"] == 400 and m["text"] == "~$400", "x4 under 20: " + str(m)
    m = of({"grader": "PSA", "grade": "10", "sales": base, "pop": [["PSA 10", 20], ["PSA 9", 300]]})
    assert m and m["v"] == 300, "x3 at 20: " + str(m)
    m = of({"grader": "PSA", "grade": "10", "sales": base, "pop": [["PSA 10", 3000]]})
    assert m and m["v"] == 300, "x3 above 20: " + str(m)
    # works for any grader's 10
    m = of({"grader": "CGC", "grade": "10", "sales": [sale("CGC 9", 100, 7)], "pop": [["CGC 10", 5]]})
    assert m and m["v"] == 400, "CGC 10: " + str(m)
    # no pop on file: no multiplier; the 9 stays a floor ("$100+")
    m = of({"grader": "PSA", "grade": "10", "sales": base})
    assert m and m["v"] == 100 and m["text"].endswith("+"), "no pop: " + str(m)
    # a real PSA 10 sale in 6 months always wins over the multiplier
    m = of({"grader": "PSA", "grade": "10", "sales": base + [sale("PSA 10", 900, 20)], "pop": [["PSA 10", 5]]})
    assert m and m["kind"] == "last5" and m["v"] == 900, "real sale lost: " + str(m)
    # the 9 plus a higher-than-9 neighbour does not use the multiplier (only for a 10 with just a 9)
    m = of({"grader": "PSA", "grade": "8", "sales": [sale("PSA 9", 100, 7)], "pop": [["PSA 8", 5]]})
    assert m and m["v"] != 400, "multiplier used on a grade 8: " + str(m)
