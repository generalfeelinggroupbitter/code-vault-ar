TITLE = "Did you know?: every post's image file exists (no blank 'Mew' placeholder from a renamed image)"
# Owner's screenshot, 8 Dec 2026 03:12: the Mew post showed the placeholder because dyk.json still named mew-v2.svg after it was replaced.
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def run(w):
    j = json.load(open(os.path.join(ROOT, "db", "dyk.json")))
    for p in j["posts"]:
        ph = p.get("photo") or ""
        if ph and not ph.startswith("https://"):
            assert os.path.exists(os.path.join(ROOT, "db", "dyk", ph)), p["id"] + ": image file missing: " + ph
