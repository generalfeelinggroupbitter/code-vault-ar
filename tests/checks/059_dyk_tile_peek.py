TITLE = "Code Red: the Did you know? tile shows the whole picture from one of the facts (words under it, not on it, on a colour different from the picture), a different one each time the page shows"
# Owner, 8 Dec 2026 17:56: "Can did you know have an example of what's inside" / "Can it change every single time it comes back to this page".


def run(w):
    seen = set()
    for i in range(6):
        pg = w.alice.go("hub.html#red", 4000)
        r = pg.evaluate("""(() => { const t = document.querySelector('.cwpic[data-k=facts] .cwpt'); const im = t && t.querySelector('img.cwpeek'), sm = t && t.querySelector('small'); if (!t || !im) return t ? { peek: '' } : null; const a = im.getBoundingClientRect(), b = sm.getBoundingClientRect();
          return { peek: t.dataset.peek || '', src: im.src, fit: getComputedStyle(im).objectFit, over: a.bottom - b.top, tile: getComputedStyle(t).backgroundColor, tint: t.dataset.tint || '', pic: (() => { const h = (t.dataset.pbg || '').replace('#', ''); return h.length === 6 ? 'rgb(' + [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)).join(', ') + ')' : ''; })() }; })()""")
        assert r and r["peek"] and "db/dyk/" in r["src"], "the Did you know? tile shows no picture from a fact: " + str(r)
        assert r["fit"] == "contain", "the tile crops the fact's picture (the whole photo must show)"
        assert r["over"] <= 0, "the picture overlaps the words on the tile"
        assert r["tint"] == "1" and (not r["pic"] or r["pic"] != r["tile"]), "the tile's background is the same colour as the picture: " + str(r)
        pg.wait_for_timeout(300)
        seen.add(r["peek"])
    assert len(seen) >= 2, "the Did you know? tile showed the same fact %d times in a row" % 6
