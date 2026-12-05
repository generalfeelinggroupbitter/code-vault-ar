"""Check 019: Card of the Week (db/picks.json). Three tiers with the owner's price bands, ratings 1 to 5 or n/a,
a full written analysis per pick built from our own database, and the 'not financial advice' line."""
import json, os

TITLE = "Card of the Week: three price tiers respected, ratings 1 to 5, full analysis per pick, data-not-advice line"
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BANDS = {"budget": (0, 5000), "mid": (5000, 10000), "top": (10000, 10**12)}


def run(w):
    j = json.load(open(os.path.join(ROOT, "db", "picks.json")))
    assert "not financial advice" in j["note"].lower(), "picks.json note must say it is not financial advice"
    assert j["scanned"] >= j["eligible"] > 0, "scanned/eligible counts missing"
    for k, (lo, hi) in BANDS.items():
        picks = j["tiers"][k]["picks"]
        assert picks, "no pick in tier " + k
        for p in picks:
            assert lo <= p["price"] < hi, "%s is %s, outside the %s tier" % (p["name"], p["price"], k)
            for r in p["ratings"].values():
                assert r["stars"] is None or 1 <= r["stars"] <= 5, "rating out of range on " + p["name"]
            a = p["article"]
            for f in ("headline", "thesis", "gap", "series", "ladder", "risks", "watch", "takeaway", "traits"):
                assert a.get(f), "%s is missing %s" % (p["name"], f)
            assert len(a["ladder"]) >= 2 and a["ladder"][0]["grade"] == "PSA 10", "grade ladder incomplete on " + p["name"]
