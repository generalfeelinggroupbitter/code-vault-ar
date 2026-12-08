#!/usr/bin/env python3
"""Save one ONE-READ of a card (db/tools/alt_oneread.js) into its card file. Owner OK 8 Dec 2026 13:12.
   python3 db/tools/apply_oneread.py <card-id> "<rows from the reader>" ["<alt /external url>"]
   It REPLACES every sale of the last 12 months on that card with what Alt shows for this exact card: that is what cleans out
   wrong-card sales (e.g. the regular Japanese Base Charizard's $2-3K PSA 9s that were mixed into the No Rarity Charizard).
   Sales older than 12 months stay as they are. Signed and other special rows (a "·" in the grade) stay.
   Then it logs '<card id> | ONEREAD-DONE | <date>' in db/alt-read.txt and sets asOf.
   After it: python3 db/tools/dbtool.py list ; python3 db/tools/dbtool.py validate ; commit db/index.json with the card."""
import json, sys, datetime as dt
cid, data = sys.argv[1], sys.argv[2]
url = sys.argv[3] if len(sys.argv) > 3 else ""
f = f"db/cards/{cid}.json"; c = json.load(open(f))
today = dt.date.today(); cut = (today - dt.timedelta(days=365)).isoformat()
V = {"A": "Alt", "E": "eBay", "P": "PWCC/Fanatics Collect", "G": "Goldin", "H": "Heritage", "C": "CardHobby"}
T = {"a": "auction", "b": "best offer", "n": "buy now", "f": "fixed price"}
new = []
for r in filter(None, data.split(",")):
    g, d, u, vt = r.split("|")
    day = dt.datetime.strptime(d, "%y%m%d").date()
    if day.isoformat() < cut: continue
    new.append({"d": day.isoformat(), "g": g, "usd": int(u), "v": f"Alt-reported {V.get(vt[0], 'Alt')} ({T.get(vt[1], 'auction')})"})
# owner's cap (8 Dec 2026 13:53): at most the 50 newest sales per grade
new.sort(key=lambda s: s["d"], reverse=True); cnt = {}; capped = []
for s in new:
    cnt[s["g"]] = cnt.get(s["g"], 0) + 1
    if cnt[s["g"]] <= 50: capped.append(s)
new = capped
old = c.get("sales") or []
keep = [s for s in old if str(s.get("d", ""))[:10] < cut or "·" in str(s.get("g", ""))]
removed = len(old) - len(keep)
c["sales"] = sorted(keep + new, key=lambda s: s["d"], reverse=True)
src = c.get("sources") or []
if url and url not in src: c["sources"] = src + [url]
c["asOf"] = today.isoformat()
open(f, "w").write(json.dumps(c, indent=1, ensure_ascii=False) + "\n")
with open("db/alt-read.txt", "a") as log: log.write(f"{cid} | ONEREAD-DONE | {today.isoformat()} | replaced {removed} sales of the last 12 months with {len(new)} from Alt\n")
print(cid, f"replaced {removed} sales of the last 12 months with {len(new)} from Alt")
