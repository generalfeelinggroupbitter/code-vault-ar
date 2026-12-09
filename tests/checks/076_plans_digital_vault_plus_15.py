TITLE = "Plans: Free has a 3-slab vault for AR only; Plus is 15 scans, a 15-slab vault and friends' slabs in AR; Unlimited has an unlimited vault (pop-up says Plus is 15 scans)"
# Owner, 9 Dec 2026 17:53-17:59: digital vault on all three plans; "fifteen scans a month for plus"; "free ... three slabs into your vault ... for AR only.
# plus, you can view your friends AR and tap on them ... 15 card vault. And then for unlimited, it's just unlimited."
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def run(w):
    pg = w.bob.go("hub.html#me/plans", 3500)
    cards = {c.get_attribute("data-plan"): c.inner_text() for c in pg.query_selector_all(".plan")}
    assert set(cards) == {"free", "plus", "unlimited"}, "the plans shown are " + str(sorted(cards))
    for k, t in cards.items():
        assert "digital vault" in t, k + " doesn't include the digital vault: " + t
    assert "3-slab digital vault, for AR only" in cards["free"], "Free isn't a 3-slab vault for AR only: " + cards["free"]
    for need in ("15 scans a month", "15-slab digital vault", "friends' slabs in AR"):
        assert need in cards["plus"], "Plus is missing " + repr(need) + ": " + cards["plus"]
    assert "30 scans" not in cards["plus"], "Plus still says 30 scans"
    for need in ("unlimited digital vault", "friends' slabs in AR"):
        assert need in cards["unlimited"], "Unlimited is missing " + repr(need) + ": " + cards["unlimited"]
    s = open(os.path.join(ROOT, "index.html")).read()
    assert "15 scans a month for $5" in s, "the out-of-scans pop-up doesn't say Plus is 15 scans a month"
