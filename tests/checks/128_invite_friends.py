TITLE = "Referrals: a share link remembers who invited you, and the plans page shows your own invite code and link (a free month of your own plan)"
# Owner, 12 Dec 2026 14:00-14:03: "everyone will get their own personalized referral code ... recognize that it is them
# ... when the friends sign up for unlimited or pro plan, they get the equivalent of that tier one month free" (given when the
# friend's first paid month starts, after the trial).


def run(w):
    # start from a plain Free bob (earlier checks may have left bob on Creator/Unlimited or without his Code Name)
    sb = w.bench.sb; sb.db["code_redemptions"] = [r for r in sb.db.setdefault("code_redemptions", []) if r.get("user_id") != w.bob.uid]
    pg0 = w.bob.go("tests/blank.html", 300)
    pg0.evaluate("['cv.plan','cv.planUntil','cv.planCheck','cv.ref'].forEach((k) => localStorage.removeItem(k)); const me = JSON.parse(localStorage.getItem('cv.social.me') || '{}'); me.code = 'bob'; me.onboarded = true; localStorage.setItem('cv.social.me', JSON.stringify(me));")
    pg = w.bob.go("index.html?ref=alice", 2500)
    r = pg.evaluate("JSON.parse(localStorage.getItem('cv.ref') || 'null')")
    assert r and r.get("code") == "alice", "the invite link didn't remember who invited bob: " + str(r)
    pg = w.bob.go("index.html?ref=carol", 1500)   # the first invite wins
    r = pg.evaluate("JSON.parse(localStorage.getItem('cv.ref') || 'null')")
    assert r.get("code") == "alice", "a second link replaced the first invite: " + str(r)
    pg = w.bob.go("hub.html#me", 3500)
    pg.query_selector(".setrow.planrow").click(); pg.wait_for_timeout(900)
    inv = pg.query_selector("main .invite")
    assert inv, "the plans page has no Invite friends box"
    t = inv.inner_text()
    assert "month free" in t.lower() and "bob" in t.lower(), "the invite box doesn't show bob's code and the free month: " + t
    link = pg.evaluate("CVStore.inviteLink('bob')")
    assert link.endswith("?ref=bob"), "the invite link is wrong: " + link
    # on the website (not the iPhone app) the buy buttons don't pretend to charge
    pg.query_selector(".plan.p-unlimited button.big").click(); pg.wait_for_timeout(600)
    assert "launches on the App Store" in pg.inner_text("body"), "on the website, Go Unlimited should explain subscriptions open in the app"
