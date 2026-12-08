TITLE = "Did you know?: no 'Updated ... not financial advice' fine print, and the Code Red fine print never says it twice"
# Owner, 8 Dec 2026 09:16: screenshot of the doubled line, "Remove from did you know".
def fine(pg):
    return pg.evaluate("[...document.querySelectorAll('.cwfine')].map(e => e.innerText).join(' | ')")


def run(w):
    pg = w.alice.go("hub.html#red", 6000)
    f = fine(pg)
    assert f.lower().count("financial advice") <= 1, "the fine print repeats itself: " + f
    pg.evaluate("[...document.querySelectorAll('.cwpic')].find(b => /Did you know/.test(b.innerText)).click()"); pg.wait_for_timeout(2000)
    f = fine(pg)
    assert "financial advice" not in f.lower(), "Did you know? still shows the fine print: " + f
