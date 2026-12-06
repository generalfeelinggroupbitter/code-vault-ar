#!/usr/bin/env python3
"""Sweep helper: add compact sale rows to a card JSON (merge + dedupe), then run dbtool upsert yourself.
usage: sweep_add.py <id> --name NAME --match A,B,C --site eBay [--note TXT] [--searched eBay,Alt] [--lang en] [--nonholo 0] < rows
rows: 'date|price|F/A|grade' (one per line; extra fields ignored). Dedupe: same grade+site, within 2 days, within 2% price.
Writes /tmp/<id>.json merged with db/cards/<id>.json if it exists."""
import sys, json, os, argparse, datetime as dt
ap = argparse.ArgumentParser()
ap.add_argument("id"); ap.add_argument("--name"); ap.add_argument("--match"); ap.add_argument("--site", default="eBay")
ap.add_argument("--note", default=""); ap.add_argument("--searched", default=""); ap.add_argument("--lang", default="en")
ap.add_argument("--nonholo", default="0"); ap.add_argument("--min", type=float, default=50)
a = ap.parse_args()
p = f"db/cards/{a.id}.json"
card = json.load(open(p)) if os.path.exists(p) else {"id": a.id, "name": a.name, "game": "pokemon", "match": a.match.split(","), "not": [], "lang": a.lang, "nonHolo": a.nonholo == "1", "why": "other-grades", "certs": {}, "sales": [], "searched": [], "sources": []}
sales = card["sales"]
def day(s): return dt.date.fromisoformat(s)
added = 0
for line in sys.stdin:
    f = line.strip().split("|")
    if len(f) < 4 or not f[0][:2] == "20": continue
    d, usd, g = f[0], float(f[1]), f[3].strip()
    if usd < a.min or g == "?": continue
    dup = any(s["g"] == g and s.get("v") == a.site and abs((day(s["d"]) - day(d)).days) <= 2 and abs(s["usd"] - usd) <= 0.02 * usd for s in sales)
    if dup: continue
    sales.append({"d": d, "g": g, "usd": usd, "v": a.site}); added += 1
for s in a.searched.split(","):
    if s and s not in card["searched"]: card["searched"].append(s)
if a.site not in card["searched"]: card["searched"].append(a.site)
if a.note: card["note"] = (card.get("note", "") + " " + a.note).strip()
card["asOf"] = dt.date.today().isoformat()
json.dump(card, open(f"/tmp/{a.id}.json", "w"), ensure_ascii=False)
print(a.id, "added", added, "total", len(sales))
