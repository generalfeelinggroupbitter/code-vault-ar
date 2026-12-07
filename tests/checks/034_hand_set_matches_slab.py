TITLE = "Hand-set Disco Charizard CGC AU price also matches the real slab (named just Charizard, label and cert)"
import datetime


def day(n): return (datetime.date.today() - datetime.timedelta(days=n)).isoformat()


def run(w):
    pg = w.alice.go("case.html", 3000)
    of = lambda d: pg.evaluate("(d) => { const m = CVMarket.of(d); return m && { kind: m.kind, v: Math.round(m.v), text: m.text }; }", d)
    old = [{"g": "CGC AU", "usd": 18500, "d": day(230), "v": "eBay (best offer)"}, {"g": "CGC AU", "usd": 11250, "d": day(250), "v": "Heritage"}]
    # the slab on the phone is just named "Charizard", the rest is in its label and cert
    m = of({"name": "Charizard", "label": ["Charizard", "Pokémon (1999)", "\"Disco\" Holo Test Print - 4/102", "Shadowless Base Set"], "grader": "CGC", "grade": "AU", "sales": old})
    assert m and m["kind"] == "set" and m["v"] == 23100, "slab label match: " + str(m)
    m = of({"name": "Charizard", "cert": "6089193004", "grader": "CGC", "grade": "AU", "sales": old})
    assert m and m["kind"] == "set", "cert match: " + str(m)
