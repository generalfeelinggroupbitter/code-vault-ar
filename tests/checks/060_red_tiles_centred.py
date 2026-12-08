TITLE = "Code Red: Picks, Collectors and Did you know? tiles are centred: picture or icon in the middle, the name centred under it"
# Owner, 8 Dec 2026 18:08: "center the format for picks collectors and did you know so it looks neater".


def run(w):
    pg = w.alice.go("hub.html#red", 5000)
    r = pg.evaluate("""[...document.querySelectorAll('.cwpic .cwpt')].map(t => { const a = t.getBoundingClientRect(), cx = a.left + a.width / 2;
      const top = t.querySelector('.cwpeek, .cwico'), sm = t.querySelector('small'), b = top.getBoundingClientRect(), c = sm.getBoundingClientRect();
      return { k: t.parentElement.dataset.k, icon: Math.abs(b.left + b.width / 2 - cx), name: Math.abs(c.left + c.width / 2 - cx), align: getComputedStyle(sm).textAlign, under: c.top - b.bottom }; })""")
    assert len(r) == 3, "expected 3 tiles: " + str(r)
    for x in r:
        assert x["icon"] <= 3 and x["name"] <= 3 and x["align"] == "center", x["k"] + " tile isn't centred: " + str(x)
        assert x["under"] >= 0, x["k"] + ": the name overlaps the picture/icon"
