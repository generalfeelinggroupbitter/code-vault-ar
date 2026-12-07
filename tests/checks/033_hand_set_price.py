TITLE = "Hand-set price: Disco Charizard CGC AU is about $23,100 with no recent sale; a real recent sale wins"
import datetime


def day(n): return (datetime.date.today() - datetime.timedelta(days=n)).isoformat()


def run(w):
    pg = w.alice.go("case.html", 3000)
    of = lambda d: pg.evaluate("(d) => { const m = CVMarket.of(d); return m && { kind: m.kind, v: Math.round(m.v), text: m.text }; }", d)
    name = 'Charizard 4/102 "Disco" Holo Test Print, Shadowless Base Set (1999)'
    old = [{"g": "CGC AU", "usd": 18500, "d": day(230), "v": "eBay (best offer)"}, {"g": "CGC AU", "usd": 11250, "d": day(250), "v": "Heritage"}]
    m = of({"name": name, "grader": "CGC", "grade": "AU", "sales": old})
    assert m and m["kind"] == "set" and m["v"] == 23100, "hand-set AU: " + str(m)
    m = of({"name": name, "grader": "CGC", "grade": "AU", "sales": old + [{"g": "CGC AU", "usd": 30000, "d": day(10), "v": "eBay"}]})
    assert m and m["kind"] == "last5" and m["v"] == 30000, "a real recent sale must win: " + str(m)
    m = of({"name": "Some other card", "grader": "CGC", "grade": "AU", "sales": old})
    assert m and m["kind"] != "set", "other cards untouched: " + str(m)
