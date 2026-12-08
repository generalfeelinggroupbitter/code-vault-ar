TITLE = "Picks page: the pick date and one card under each of the 4 price categories (under $1,000 added), no edition wording"
# Owner, 8 Dec 2026 02:15: "Under picks it should just be the date and cards we have picked out under their category". 9 Dec 2026 02:20: "I want a under 1k too" (four bands).


def run(w):
    pg = w.alice.go("hub.html#red", 8000)
    pg.evaluate("[...document.querySelectorAll('.cwpic')].find(b => /Picks/.test(b.innerText)).click()"); pg.wait_for_timeout(2500)
    r = pg.evaluate("""(() => { const body = document.querySelector('.cwbody'); return { txt: body ? body.innerText : '', cats: [...document.querySelectorAll('.cwcat')].map(e => e.textContent), rows: document.querySelectorAll('.cwbody .cwrow').length }; })()""")
    assert "PICKED" in r["txt"].upper(), "the pick date is missing"
    assert len(r["cats"]) == 4 and r["rows"] == 4, "one card under each of 4 categories: " + str(r["cats"]) + " rows " + str(r["rows"])
    import re
    assert not re.search(r"EDITION \d|EDITION . CARDS|BACK ISSUES", r["txt"].upper()), "no edition wording on the Picks page (a card name like 1st Edition is fine)"
