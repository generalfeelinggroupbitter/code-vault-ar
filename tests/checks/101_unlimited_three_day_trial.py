TITLE = "Subscription plans: Unlimited offers 3 days free ('Try 3 days free'), and the page says it then renews at $9.99 a month unless cancelled"
# Owner, 10 Dec 2026 16:53: "unlimited to be free for three days"; 16:54: after the 3 days, "switch to unlimited" (paid, unless cancelled).


def run(w):
    pg = w.bob.go("hub.html#me/plans", 3500)
    u = pg.inner_text(".plan.p-unlimited")
    assert "3 days free" in u and "Try 3 days free" in u, "Unlimited doesn't offer 3 days free: " + u
    t = pg.inner_text("main")
    assert "renews at $9.99 a month unless you cancel" in t, "the page doesn't say what happens after the 3 days"
    assert "3 days" not in pg.inner_text(".plan.p-plus"), "Plus shouldn't offer the trial"
