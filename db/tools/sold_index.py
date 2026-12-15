#!/usr/bin/env python3
"""Card list for THE SOLD READER (db/tools/alt_sold.js). Owner, 16 Dec 2026 03:45.
   python3 db/tools/sold_index.py   -> db/sold-index.json
   Each card: [id, official name, number key, year, words that must NOT be in the sale name]. The reader only tests a sale against cards with the same number,
   so 50 sales are matched in a few milliseconds. 'assets' keeps Alt asset ids already matched (from earlier runs)."""
import json, os, re
cards = []
for f in sorted(os.listdir("db/cards")):
    if not f.endswith(".json"): continue
    c = json.load(open("db/cards/" + f))
    if c.get("game", "pokemon") != "pokemon": continue
    nm = re.sub(r"(#\w+)/\w+", r"\1", c.get("name", "").replace("Pokémon", "Pokemon").replace("é", "e")).strip()
    m = re.search(r"#([A-Za-z]*\d+[A-Za-z]*)", nm)
    key = m.group(1).lower().lstrip("0") if m else ""
    if not key:   # fall back to the last number in the id
        nums = [x for x in f[:-5].split("-") if re.fullmatch(r"[a-z]*\d+[a-z]*", x)]
        key = nums[-1].lstrip("0") if nums else ""
    yr = (re.match(r"(19|20)\d\d", nm) or [""])[0]
    cards.append([f[:-5], nm, key, yr, [w.upper() for w in (c.get("not") or [])]])
old = {}
if os.path.exists("db/sold-index.json"):
    try: old = json.load(open("db/sold-index.json")).get("assets", {})
    except Exception: old = {}
if os.path.exists("db/sold-assets.json"): old.update(json.load(open("db/sold-assets.json")))
ids = {c[0] for c in cards}
old = {a: i for a, i in old.items() if i in ids}
json.dump({"cards": cards, "assets": old}, open("db/sold-index.json", "w"), separators=(",", ":"))
print(len(cards), "cards,", len(old), "known Alt assets,", sum(1 for c in cards if not c[2]), "without a number")
