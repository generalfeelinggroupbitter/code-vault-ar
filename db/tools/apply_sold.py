#!/usr/bin/env python3
"""Save sales read by THE SOLD READER (db/tools/alt_sold.js). Owner, 16 Dec 2026 03:45.
   Put the take() text in /tmp/sold.txt, then:  python3 db/tools/apply_sold.py @/tmp/sold.txt [--dry]
   Adds each NEW sale to its card (a sale already saved with the same date, grade and price is not added twice),
   then keeps the owner's rules: sales of the last 12 months only, the 16 newest per grade. Older history stays as it was.
   Strays (far below their grade) are saved and listed in db/strays-to-check.txt, as apply_oneread.py does.
   Writes db/sold-assets.json (Alt asset id -> card) and one line per run to db/alt-read.txt."""
import base64, collections, datetime as dt, gzip, json, os, statistics, subprocess, sys
arg = sys.argv[1]; dry = "--dry" in sys.argv
text = open(arg[1:]).read() if arg.startswith("@") else arg
try: pack = json.loads(gzip.decompress(base64.b64decode("".join(text.split()))))
except Exception as e: sys.exit(f"SOLD TEXT DAMAGED ({e}): run cvSold.retake() in the Alt tab, then take() again")
today = dt.date.today(); cut = (today - dt.timedelta(days=365)).isoformat()
if "r" in pack:   # compact form (16 Dec 04:40): card = line number in that commit's card list
    cl = json.loads(subprocess.run(["git", "show", pack["r"] + ":db/sold-index.json"], capture_output=True, text=True, check=True).stdout)["cards"]
    HN = {"E": "eBay", "P": "PWCC/Fanatics Collect", "G": "Goldin", "H": "Heritage", "C": "CardHobby", "A": "Alt"}; TN = {"a": "auction", "b": "best offer", "n": "buy now", "f": "fixed price"}
    rows = []
    for ln in pack["s"].splitlines():
        i, d, g, usd, h, t = ln.split("|")
        rows.append([cl[int(i)][0], "20" + d[:2] + "-" + d[2:4] + "-" + d[4:], g, int(usd), HN.get(h, h), TN.get(t, t), ""])
    pack = {"sales": rows}
by = collections.defaultdict(list)
for cid, d, g, usd, house, typ, sid, *_ in pack["sales"]:
    if d >= cut: by[cid].append({"d": d, "g": g, "usd": int(usd), "v": f"Alt-reported {house} ({typ})"})
added = cards = 0; strays = []
for cid, new in by.items():
    f = f"db/cards/{cid}.json"
    if not os.path.exists(f): continue
    c = json.load(open(f)); old = c.get("sales") or []
    # 16 Dec 05:20: COUNTED, not a set. A card can sell twice the same day at the same grade and price: both are kept, and saving
    # the same batch again adds nothing (a set let the second of two identical sales in again)
    have = collections.Counter((str(s.get("d", ""))[:10], s.get("g"), int(s.get("usd") or 0)) for s in old)
    fresh = []
    for s in new:
        k = (s["d"], s["g"], s["usd"])
        if have[k] > 0: have[k] -= 1; continue
        fresh.append(s)
    if not fresh: continue
    allr = sorted(old + fresh, key=lambda s: str(s.get("d", "")), reverse=True)
    recent = [s for s in allr if str(s.get("d", ""))[:10] >= cut and "·" not in str(s.get("g", ""))]
    older = [s for s in allr if s not in recent]
    cnt = collections.Counter(); capped = []
    for s in recent:
        cnt[s["g"]] += 1
        if cnt[s["g"]] <= 16: capped.append(s)
    kept_fresh = [s for s in fresh if s in capped]
    if not kept_fresh: continue
    grp = collections.defaultdict(list)
    for s in capped: grp[s["g"]].append(s["usd"])
    for s in kept_fresh:
        v = grp[s["g"]]
        if "Authentic" not in s["g"] and len(v) >= 3 and s["usd"] < 0.25 * statistics.median(v):
            strays.append(f"{cid} | {s['g']} | ${s['usd']:,} | {s['d']} | {s['v']} | grade median ${statistics.median(v):,.0f} | OPEN")
    c["sales"] = sorted(capped + older, key=lambda s: str(s.get("d", "")), reverse=True)
    c["asOf"] = today.isoformat()
    added += len(kept_fresh); cards += 1
    if not dry: open(f, "w").write(json.dumps(c, indent=1, ensure_ascii=False) + "\n")
if not dry:
    if strays:
        with open("db/strays-to-check.txt", "a") as sf: sf.write("\n".join(strays) + "\n")
    am = json.load(open("db/sold-assets.json")) if os.path.exists("db/sold-assets.json") else {}
    am.update(pack.get("assets") or {}); json.dump(am, open("db/sold-assets.json", "w"), indent=0, sort_keys=True)
    with open("db/alt-read.txt", "a") as log:
        log.write(f"SOLD-READER | {today.isoformat()} | {len(pack['sales'])} sales taken, {added} new saved on {cards} cards, {len(strays)} strays\n")
    subprocess.run([sys.executable, "db/tools/dbtool.py", "list"], capture_output=True)
    v = subprocess.run([sys.executable, "db/tools/dbtool.py", "validate"], capture_output=True, text=True)
    last = (v.stdout or v.stderr).strip().splitlines()
    print("validate:", last[-1] if last else "?")
print(f"{'DRY RUN: would save' if dry else 'saved'} {added} new sales on {cards} cards (from {len(pack['sales'])} taken)" + (f" | STRAYS {len(strays)} (listed in db/strays-to-check.txt)" if strays else ""))
