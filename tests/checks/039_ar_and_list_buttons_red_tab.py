TITLE = "Display Market tab: Try it in AR and Add to vendor list side by side at the bottom; bottom tab says Red in red"
# Owner, 8 Dec 2026: "Put add to vendor list at the bottom with try it in AR" and "Code red to be just red and in red colour".


def run(w):
    pg = w.alice.go("case.html?show=" + w.NEW, 8000)
    pg.evaluate("window.__cvOpen('value')")
    r = pg.evaluate("""(() => { const a = document.querySelector('.v2acts'); if (!a) return null; const bd = a.parentElement, kids = [...bd.children];
        return { last: kids[kids.length - 1] === a || kids.indexOf(a) >= kids.length - 2, txt: a.innerText, n: a.children.length }; })()""")
    assert r, "no button row at the bottom of the display's Market tab"
    assert "Try it in AR" in r["txt"] and "vendor list" in r["txt"], "buttons missing: " + str(r)
    assert r["last"], "the buttons are not at the bottom of the Market tab"
    t = pg.evaluate("(() => { const b = document.getElementById('tbRed'); return b ? { t: b.innerText.trim(), c: getComputedStyle(b.querySelector('span')).color } : null; })()")
    assert t and t["t"] == "Red" and t["c"] == "rgb(232, 0, 18)", "bottom tab should say Red in red: " + str(t)
