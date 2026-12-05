"""Check 020: Code Red magazine. Editions are archived (db/editions), picks only use checked cards, vintage and modern gaps are
measured separately, scarcity uses the PSA 10 population, and a slab photo (when present) is an https link."""
import json, os

TITLE = "Code Red magazine: editions archived, era gap norms, population analysis, slab photos are https links"
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def run(w):
    j = json.load(open(os.path.join(ROOT, "db", "picks.json")))
    assert j["norms"]["vintage"]["ten_nine"] and j["norms"]["modern"]["ten_nine"], "vintage and modern gap norms must both be measured"
    assert j["scanned"] >= j["enough"] >= j["checked"] >= j["eligible"] > 0, "funnel counts must go down"
    idx = json.load(open(os.path.join(ROOT, "db", "editions", "index.json")))
    assert idx and idx[0]["n"] >= 1 and idx[0].get("date"), "editions index needs number and date"
    for e in idx:
        assert os.path.exists(os.path.join(ROOT, "db", "editions", e["file"])), "edition file missing: " + e["file"]
    for t in j["tiers"].values():
        for p in t["picks"]:
            assert p.get("photo") is None or p["photo"]["url"].startswith("https://"), "photo must be an https link"
            assert any("PSA has graded" in x for x in p["article"]["scarcity"]), "scarcity must use the PSA 10 population: " + p["name"]
