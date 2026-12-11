TITLE = "Your crew belongs to your account: a phone that last showed another account's crew shows only yours once Code Base loads"
# Owner, 12 Dec 2026 02:15: "I can still see the phone memory crew" (a second Google account on the same phone saw the first one's crew).


def run(w):
    ph = w.bench.phone("crewtest")
    pg = ph.go("hub.html#none", 800)
    pg.evaluate("localStorage.setItem('cv.social.crew', JSON.stringify(['someoneelse'])); localStorage.setItem('cv.social.owner', 'another-account-uid')")
    pg = ph.go("hub.html#crew", 5000)
    crew = pg.evaluate("JSON.parse(localStorage.getItem('cv.social.crew') || '[]')")
    assert "someoneelse" not in crew, "the last account's crew is still on this phone: " + str(crew)
    assert pg.evaluate("localStorage.getItem('cv.social.owner')") != "another-account-uid", "the phone's crew copy wasn't handed to the signed-in account"
