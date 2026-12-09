TITLE = "Code Name has a 'Plans & subscription' row; it opens Free (3 scans), Plus ($5/month, 30 scans, 3 public bases, own base) and Unlimited ($9.99/month, best value)"
# Owner, 9 Dec 2026 17:29-17:37: three tiers; $5 a month: 3 public groups, 30 scans, start your own public base; Unlimited $9.99 a month.


def run(w):
    pg = w.bob.go("hub.html#me", 3500)
    row = pg.query_selector(".setrow.planrow")
    assert row and row.is_visible() and "Plans & subscription" in row.inner_text(), "no 'Plans & subscription' row on Code Name"
    row.click(); pg.wait_for_timeout(800)
    assert pg.evaluate("location.hash") == "#me/plans", "the row doesn't open the plans page"
    assert pg.get_attribute("#tMe", "aria-selected") == "true", "the plans page isn't under the Code Name tab"
    cards = {c.get_attribute("data-plan"): c.inner_text() for c in pg.query_selector_all(".plan")}
    assert set(cards) == {"free", "plus", "unlimited"}, "the plans shown are " + str(sorted(cards))
    assert "3 free scans" in cards["free"], "Free: " + cards["free"]
    for need in ("$5", "30 scans a month", "3 public bases", "own public base"):
        assert need in cards["plus"], "Plus is missing " + repr(need) + ": " + cards["plus"]
    for need in ("$9.99", "Unlimited scans", "Best value"):
        assert need in cards["unlimited"], "Unlimited is missing " + repr(need) + ": " + cards["unlimited"]
    assert "Your plan" in cards["free"], "a new person isn't shown as on Free"
