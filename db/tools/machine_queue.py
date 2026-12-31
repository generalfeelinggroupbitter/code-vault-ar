#!/usr/bin/env python3
"""The next cards for THE MACHINE, as one line of JSON to paste into cvMachine.start(...). Owner, 8 Dec 2026.
   python3 db/tools/machine_queue.py 50
   Takes db/first-sets-queue.txt from the top (then the rest of db/cards), skipping cards already ONEREAD-DONE
   after the 8 Dec 13:20 restart marker. A card whose file already has an Alt /sold or /external link uses it."""
import json, os, re, sys
n = int(sys.argv[1]) if len(sys.argv) > 1 else 50
log = open("db/alt-read.txt").read().split("RESTART MARKER 2026-12-08 13:20", 1)[-1]
done = set()
for l in log.splitlines():   # 11 Dec: a 'MACHINE-RETRY' line (written after the manager fixes a name) puts a failed card back in the queue
    cid = l.split(" | ")[0]
    if "ONEREAD-DONE" in l or "MACHINE-FAIL" in l: done.add(cid)
    elif "MACHINE-RETRY" in l: done.discard(cid)
qlines = [l for l in open("db/first-sets-queue.txt").read().splitlines()[1:] if l.strip()]
ids = [l.split(" | ")[0].strip() for l in qlines]
# 18 Dec 12:10 (owner OK): an era-sweep card's stored Alt /itm/ link points at one old listing that Alt takes down once it has gone
# (all 482 of the 2010 sweep opened 'This listing could not be found'), so those cards are searched by their official name like every other card
sweep = {l.split(" | ")[0].strip() for l in qlines if "ERA SWEEP" in l}
# 19 Dec (owner: "fix the fail cards"): Alt's own exact name for cards the manager checked by hand, and cards whose stored link had gone dead
altn = json.load(open("db/alt-names.json")) if os.path.exists("db/alt-names.json") else {}
deadlink = {l.split(" | ")[0] for l in log.splitlines() if " | MACHINE-RETRY | " in l and "search by name" in l}
ids += sorted(f[:-5] for f in os.listdir("db/cards") if f.endswith(".json") and f[:-5] not in ids)
out = []
for cid in ids:
    if cid in done or not os.path.exists(f"db/cards/{cid}.json"): continue
    txt = open(f"db/cards/{cid}.json").read()
    url = next(iter(re.findall(r'https://alt\.xyz/itm/[0-9a-f-]+/(?:sold|external)', txt)), "")
    if cid in sweep or cid in altn or cid in deadlink: url = ""
    url = ""   # 31 Dec 2026: Alt changed its item addresses; every stored /itm/<id>/sold link now answers "This listing could not be found". Always search.
    w = [x for x in cid.split("-") if x not in ("holo", "unlimited")]
    # 8 Dec 21:50 (owner): search first by the card's official name, e.g. "2000 Pokemon Gym Challenge 1st Edition Blaine's Charizard #2 Holo"
    nm = json.loads(txt).get("name", "")
    nm = re.sub(r"(#\w+)/\w+", r"\1", nm.replace("Pokémon", "Pokemon").replace("é", "e")).strip()
    o = {"id": cid, "n": nm, "q": "pokemon " + " ".join(w), "url": url}
    if cid in altn: o["alt"] = altn[cid]
    out.append(o)
    if len(out) >= n: break
print(json.dumps(out, separators=(",", ":")))
