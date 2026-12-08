TITLE = "Display case: a friend's @name shows in full (type shrinks to fit, never cut off with ...)"
# Owner, 8 Dec 2026 16:59: "Why is his name covered".


def run(w):
    pg = w.bob.go("case.html?vault=alice", 8000)
    r = pg.evaluate("""(() => { const h = document.querySelector('.brand h1'); h.textContent = '@thorsanitycollects'; window.__fitBrand();
      return { over: h.scrollWidth - h.clientWidth, cut: getComputedStyle(h).textOverflow, fs: parseFloat(getComputedStyle(h).fontSize) }; })()""")
    assert r["cut"] != "ellipsis", "the friend's name is cut off with ..."
    assert r["over"] <= 1, "a long @name still doesn't fit (%spx over)" % r["over"]
    assert r["fs"] >= 11, "the @name shrank too small to read (%spx)" % r["fs"]
