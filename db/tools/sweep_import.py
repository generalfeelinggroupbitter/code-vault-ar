#!/usr/bin/env python3
"""Import an alt_sweep.js export (cvSw.exp) as NEW card files and put them at the top of the Miner queue.
   python3 db/tools/sweep_import.py /tmp/sweep.txt "<note>" "<queue tag>"
   The export text is "BEGIN<gzip+base64 JSON>END###". Each row: [id, name, jp, first, rev, holo, sales, set, subj, year, assets]
   sales: "yymmdd,grade,usd,house,type;..." (grade short: P10 = PSA 10, C9.5 = CGC 9.5, B10 = BGS 10, S10 = SGC 10).
   Cards that already exist are skipped (never overwritten). The Miner then gives every new card its full read."""
import sys, json, gzip, base64, os, re, datetime as dt
txt = open(sys.argv[1]).read()
note = sys.argv[2] if len(sys.argv) > 2 else "Sweep from Alt sold listings."
tag = sys.argv[3] if len(sys.argv) > 3 else "SWEEP"
raw = txt[txt.index("BEGIN") + 5:txt.rstrip("#").rindex("END")]   # rindex: "END" can also appear inside the base64
rows = json.loads(gzip.decompress(base64.b64decode(raw)))
H = {"E": "eBay", "P": "PWCC/Fanatics Collect", "G": "Goldin", "H": "Heritage", "C": "CardHobby", "A": "Alt"}
T = {"a": "auction", "b": "best offer", "n": "buy now", "f": "fixed price"}
G = {"P": "PSA ", "C": "CGC ", "B": "BGS ", "S": "SGC "}
today = dt.date.today().isoformat()
new, skipped = [], 0
for cid, name, jp, first, rev, holo, ss, setw, subj, year, assets in rows:
    p = f"db/cards/{cid}.json"
    if os.path.exists(p): skipped += 1; continue
    sales = []
    for s in filter(None, ss.split(";")):
        d, g, usd, h, t = s.split(",")
        if g[:1] in G and re.match(r"[\d.]", g[1:2] or ""): g = G[g[0]] + g[1:]
        sales.append({"d": "20" + d[:2] + "-" + d[2:4] + "-" + d[4:6], "g": g, "usd": int(float(usd)), "v": f"Alt-reported {H.get(h, h)} ({T.get(t, t)})"})
    no = re.findall(r"#\s*([A-Za-z]*\d+[A-Za-z]*)", name)
    match = [w for w in [subj.upper(), setw.upper(), (no[-1].lstrip("0") if no else "")] if w]
    nots = (["REVERSE"] if holo and not rev else []) + ([] if jp else ["JAPANESE"])
    c = {"id": cid, "name": name.replace("Pokemon", "Pokémon"), "game": "pokemon", "match": match, "not": nots, "lang": "ja" if jp else "en",
         "nonHolo": False, "why": "set-sweep", "certs": {}, "sales": sorted(sales, key=lambda s: s["d"], reverse=True), "searched": ["Alt"],
         "sources": [f"https://alt.xyz/itm/{a}/sold" for a in str(assets).split(",") if a][:3], "note": note, "asOf": today}
    json.dump(c, open(p, "w"), indent=1, ensure_ascii=False); open(p, "a").write("\n")
    new.append(cid)
q = open("db/first-sets-queue.txt").read().splitlines()
have = {l.split(" | ")[0].strip() for l in q[1:]}
add = [f"{i} | {tag}" for i in new if i not in have]
# AFTER the earlier era-sweep cards (owner 16 Dec 16:49: the 2008/2009 cards stay first), before the older queue lines
last = max([k for k, l in enumerate(q) if "ERA SWEEP" in l] or [0])
open("db/first-sets-queue.txt", "w").write("\n".join(q[:last + 1] + add + q[last + 1:]) + "\n")
print(len(new), "new cards written,", skipped, "already on file,", len(add), "put in the Miner queue right after the earlier era-sweep cards")
