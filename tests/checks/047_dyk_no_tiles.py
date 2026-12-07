TITLE = "Did you know? page has no Picks / Collectors / Did you know? tiles at the top (front page only)"
# Owner, 8 Dec 2026 03:26: "Remove these in did you know".


def run(w):
    pg = w.alice.go("hub.html#red", 8000)
    assert pg.evaluate("document.querySelectorAll('.cwpics .cwpic').length") == 3, "the front page keeps its three tiles"
    pg.evaluate("[...document.querySelectorAll('.cwpic')].find(b => /Did you know/.test(b.innerText)).click()"); pg.wait_for_timeout(2000)
    assert pg.evaluate("document.querySelectorAll('.cwpics').length") == 0, "the tiles must not show on the Did you know? page"
