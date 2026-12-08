TITLE = "Code Red: the Did you know? tile shows a picture from one of the facts, a different one each time the page shows"
# Owner, 8 Dec 2026 17:56: "Can did you know have an example of what's inside" / "Can it change every single time it comes back to this page".


def run(w):
    seen = set()
    for i in range(6):
        pg = w.alice.go("hub.html#red", 4000)
        r = pg.evaluate("(() => { const t = document.querySelector('.cwpic[data-k=facts] .cwpt'); return t ? { peek: t.dataset.peek || '', bg: t.style.background || '' } : null; })()")
        assert r and r["peek"] and "db/dyk/" in r["bg"], "the Did you know? tile shows no picture from a fact: " + str(r)
        seen.add(r["peek"])
    assert len(seen) >= 2, "the Did you know? tile showed the same fact %d times in a row" % 6
