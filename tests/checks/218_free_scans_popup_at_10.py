# Owner, 17 Dec 2026 15:23: "change basic to free 10 scans and you can move up those tiers ... change it everywhere on the app" (Plus 50 scans and 50 slabs). Copy of 074_free_scans_popup_to_plans.py with the new numbers.
TITLE = "Out of free scans: a gentle pop-up offers Plus ($5) and Unlimited ($9.99), 'See plans' opens Plans under Code Name, 'Not now' closes it"
# Owner, 9 Dec 2026 17:31: "not in your face ... oh, you have ran out of your free scans. Do you want to sign up ... make it clear that the code name is where you do your subscription."


def run(w):
    pg = w.bob.go("tests/blank.html", 300)
    pg.evaluate("localStorage.setItem('cv.scansUsed', '10')")
    pg = w.bob.go("index.html?go=scan", 4000)
    if not pg.evaluate("!!(document.getElementById('scanLimit') && !document.getElementById('scanLimit').hidden)"): pg.evaluate("document.getElementById('goScan').click()"); pg.wait_for_timeout(600)
    box = pg.query_selector("#scanLimit")
    assert box and box.is_visible(), "no pop-up when the free scans are used up"
    t = box.inner_text()
    for need in ("free scans", "$5", "$9.99", "Code Name", "See plans", "Not now"):
        assert need in t, "the pop-up is missing " + repr(need) + ": " + t
    assert "hub.html#me/plans" in (pg.get_attribute("#scanLimit .slplans", "href") or ""), "'See plans' doesn't go to the plans under Code Name"
    pg.click("#scanLimit .slnot"); pg.wait_for_timeout(200)
    assert not box.is_visible(), "'Not now' doesn't close the pop-up"
    fl = pg.evaluate("(document.getElementById('freeLeft') || {}).textContent || ''")
    assert "Code Name" in fl, "the scans-left line doesn't point to Code Name: " + repr(fl)
    pg.evaluate("localStorage.removeItem('cv.scansUsed')")
