TITLE = "Display case: the slab's set line (e.g. a friend's Dark Charizard test print) wraps in full, never cut off at the edge"
# Found in the owner's 9 Dec 2026 16:58 check ("no overlapping lines"): the set line showed "... Test Prints - 4 // 16 · UV C" cut at the screen edge.


def run(w):
    pg = w.bob.go("case.html?vault=alice", 5000); pg.wait_for_timeout(2500)
    cut = pg.evaluate("""[...document.querySelectorAll('.label-lines')].filter(e => e.offsetParent && e.scrollWidth > e.clientWidth + 2).map(e => e.textContent.trim().slice(0, 60))""")
    assert not cut, "a set line is cut off: " + "; ".join(cut)
