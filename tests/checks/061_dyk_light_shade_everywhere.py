TITLE = "Did you know? everywhere (tile, big swipe card, fact page) sits on the light shade of its picture's colour, with dark readable words"
# Owner, 8 Dec 2026 18:15: "for all did you know tab the background colour follows the one with the lighter shade change all".


def run(w):
    pg = w.alice.go("hub.html#red", 6000)
    js = """(sel) => { const e = document.querySelector(sel); if (!e) return null; const cs = getComputedStyle(e), m = cs.backgroundColor.match(/\\d+/g).map(Number);
      const t = e.querySelector('small, h3'); const c = t ? getComputedStyle(t).color.match(/\\d+/g).map(Number) : [0, 0, 0];
      return { tint: e.dataset.tint || '', light: (m[0] + m[1] + m[2]) / 3, ink: (c[0] + c[1] + c[2]) / 3 }; }"""
    for sel, name in ((".cwpic[data-k=facts] .cwpt", "tile"), (".cwslide.dyk", "big swipe card")):
        r = pg.evaluate(js, sel)
        assert r and r["tint"] == "1" and r["light"] > 200, name + " isn't on the light shade: " + str(r)
        assert r["ink"] < 140, name + ": words aren't dark enough to read on the light shade: " + str(r)
    pg.evaluate("[...document.querySelectorAll('.cwpic')].find(b => /Did you know/.test(b.innerText)).click()"); pg.wait_for_timeout(2000)
    r = pg.evaluate(js, ".dykv .cwdyk")
    assert r and r["tint"] == "1" and r["light"] > 200, "fact page isn't on the light shade: " + str(r)
