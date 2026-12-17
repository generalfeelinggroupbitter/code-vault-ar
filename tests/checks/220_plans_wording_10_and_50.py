# Owner, 17 Dec 2026 15:23: "change basic to free 10 scans and you can move up those tiers ... change it everywhere on the app" (Free 10 slabs, Plus 50 scans and 50 slabs; 15:26 "change that too"). Copy of 124_plans_wording_creator.py with the new numbers.
TITLE = "(12 Dec: Creator shown) " + "Subscription plans: Free 'Add 10 slabs to your vault', Plus 'Add 50 slabs', Unlimited 'Add all your slabs'; every plan says 'Access to AR mode with your slabs', no 'unlimited AR'"
# Owner, 9 Dec 2026 18:14: "Add 3 slabs to your vault to free / Add 15 slabs to your vault to plus / Add all your slabs to vault to unlimited /
# Remove unlimited scans with ar for all / Just write access to AR mode with your slabs to all".


def run(w):
    pg = w.bob.go("hub.html#me/plans", 3500)
    cards = {c.get_attribute("data-plan"): c.inner_text() for c in pg.query_selector_all(".plan")}
    assert set(cards) == {"free", "plus", "unlimited", "creator"}, "the plans shown are " + str(sorted(cards))   # 12 Dec 2026 (owner): Creator is shown too
    assert "Given by Code Vault" in cards["creator"] and "By invitation" in cards["creator"], "the Creator plan doesn't say it's by invitation: " + cards["creator"]
    cards.pop("creator")
    want = {"free": "Add 10 slabs to your vault", "plus": "Add 50 slabs to your vault", "unlimited": "Add all your slabs to your vault"}
    for k, t in cards.items():
        assert want[k] in t, k + " is missing " + repr(want[k]) + ": " + t
        assert "Access to AR mode with your slabs" in t, k + " doesn't say 'Access to AR mode with your slabs': " + t
        assert "unlimited ar" not in t.lower(), k + " still mentions unlimited AR: " + t
    assert "50 scans a month" in cards["plus"] and "friends' slabs in AR" in cards["plus"], "Plus lost its scans or friends' AR: " + cards["plus"]
