TITLE = "Redeem a code: Code Name has 'Redeem a code', the plans page has a code box; a creator code unlocks Unlimited (shown with its end date), a wrong or reused code says why"
# Owner, 10 Dec 2026 16:54: "a redeem code area so that I can give out codes to creators so they can have the unlimited plan. So do it under profile and subscription."


def run(w):
    sb = w.bench.sb
    sb.db.setdefault("promo_codes", []).append({"code": "CREATOR-TEST1", "plan": "unlimited", "days": 30, "max_uses": 5, "active": True})
    pg = w.bob.go("hub.html#me", 3500)
    row = pg.query_selector(".setrow.coderow")
    assert row and "Redeem a code" in row.inner_text(), "Code Name has no 'Redeem a code'"
    row.click(); pg.wait_for_timeout(900)
    assert pg.evaluate("location.hash") == "#me/plans" and pg.query_selector("#codeIn"), "'Redeem a code' doesn't open the code box on the plans page"
    pg.fill("#codeIn", "nope-123"); pg.click("#redeem button[type=submit]"); pg.wait_for_timeout(1200)
    assert "isn't valid" in pg.inner_text("#redeem .msg"), "a wrong code doesn't say it isn't valid: " + pg.inner_text("#redeem .msg")
    pg.fill("#codeIn", "creator-test1"); pg.click("#redeem button[type=submit]"); pg.wait_for_timeout(1500)
    t = pg.inner_text("main")
    assert "You're on the Unlimited plan until" in t, "the code didn't unlock Unlimited with its end date: " + t[:200]
    assert pg.evaluate("localStorage.getItem('cv.plan')") == "unlimited"
    pg.fill("#codeIn", "CREATOR-TEST1"); pg.click("#redeem button[type=submit]"); pg.wait_for_timeout(1200)
    assert "already used" in pg.inner_text("#redeem .msg"), "using the same code twice isn't stopped"
    pg.evaluate("localStorage.removeItem('cv.plan'); localStorage.removeItem('cv.planUntil')")
