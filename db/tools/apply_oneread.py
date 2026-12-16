#!/usr/bin/env python3
"""Save one ONE-READ of a card (db/tools/alt_oneread.js) into its card file. Owner OK 8 Dec 2026 13:12.
   python3 db/tools/apply_oneread.py <card-id> "<rows from the reader>" ["<alt /external url>"]
   It REPLACES every sale of the last 12 months on that card with what Alt shows for this exact card: that is what cleans out
   wrong-card sales (e.g. the regular Japanese Base Charizard's $2-3K PSA 9s that were mixed into the No Rarity Charizard).
   Sales older than 12 months stay as they are. Signed and other special rows (a "·" in the grade) stay.
   Then it logs '<card id> | ONEREAD-DONE | <date>' in db/alt-read.txt and sets asOf.
   After it: python3 db/tools/dbtool.py list ; python3 db/tools/dbtool.py validate ; commit db/index.json with the card."""
import json, sys, os, time, datetime as dt
cid, data = sys.argv[1], sys.argv[2]
url = sys.argv[3] if len(sys.argv) > 3 else ""
# never redo a card (7 repeats on 8 Dec afternoon): refuse if it already has ONEREAD-DONE after the 8 Dec 13:20 restart marker
_log = open("db/alt-read.txt").read().split("RESTART MARKER 2026-12-08 13:20", 1)[-1]
if f"\n{cid} | ONEREAD-DONE" in "\n" + _log and "--again" not in sys.argv:
    sys.exit(f"{cid} is ALREADY ONEREAD-DONE: skip it and take the next card in db/first-sets-queue.txt")
f = f"db/cards/{cid}.json"; c = json.load(open(f))
today = dt.date.today(); cut = (today - dt.timedelta(days=365)).isoformat()
V = {"A": "Alt", "E": "eBay", "P": "PWCC/Fanatics Collect", "G": "Goldin", "H": "Heritage", "C": "CardHobby"}
T = {"a": "auction", "b": "best offer", "n": "buy now", "f": "fixed price"}
new = []; pop = []
if "=" in data:   # SHORTHAND (8 Dec 2026 18:26): "PSA 9=261126:1200Ea,261015:900Eb;...;POP=PSA 9:123,PSA 10:45" -> the old row form
    import re
    rows = []
    for grp in filter(None, data.split(";")):
        k, items = grp.split("=", 1)
        for it in filter(None, items.split(",")):
            if k == "POP":
                g, n = it.rsplit(":", 1); rows.append(f"POP|{g}|{n}")
            else:
                m = re.fullmatch(r"(\d{6}):(\d+)([A-Z])([a-z])", it.strip())
                if not m: sys.exit(f"could not read sale '{it}' under {k}: paste the reader's rows unchanged")
                rows.append(f"{k}|{m[1]}|{m[2]}|{m[3]}{m[4]}")
    data = ",".join(rows)
for r in filter(None, data.split(",")):
    if r.startswith("POP|"):   # population from the same Alt page (owner, 8 Dec 2026 14:12)
        _, g, n = r.split("|"); pop.append([g, int(n)]); continue
    g, d, u, vt = r.split("|")
    day = dt.datetime.strptime(d, "%y%m%d").date()
    new.append({"d": day.isoformat(), "g": g, "usd": int(u), "v": f"Alt-reported {V.get(vt[0], 'Alt')} ({T.get(vt[1], 'auction')})"})
# owner's cap (8 Dec 2026 18:33): at most the 16 newest sales PER GRADE, so every grade (PSA 10 included) keeps its sales
new.sort(key=lambda s: s["d"], reverse=True); cnt = {}; capped = []
for s in new:
    cnt[s["g"]] = cnt.get(s["g"], 0) + 1
    if cnt[s["g"]] <= 16: capped.append(s)
new = capped
# STRAYS (owner, 8 Dec 2026 18:39: "all miners will check with me on these strays"): a sale far below the rest of its grade, or below the
# grade under it, is probably a different item (a fake slab, a keychain, another card). It is still SAVED (never skip a sale), but it is
# listed in db/strays-to-check.txt for the owner to decide; the Miner must name it in its shift summary. Nothing is removed without the owner.
import statistics
def _num(g):
    try: return float(g.split(" ")[-1])
    except ValueError: return None
_by = {}
for s in new: _by.setdefault(s["g"], []).append(s["usd"])
_med = {g: statistics.median(v) for g, v in _by.items()}
strays = []
for s in new:
    g, u, n = s["g"], s["usd"], _num(s["g"])
    co = g.split(" ")[0]
    below = [k for k in _med if k.split(" ")[0] == co and _num(k) is not None and n is not None and _num(k) < n and len(_by[k]) >= 3]
    nb = max(below, key=_num) if below else None
    # both must hold (8 Dec 19:14: the either/or test flagged ~100 normal sales): far below its own grade AND below the grade under it
    if "Authentic" not in g and len(_by[g]) >= 3 and u < 0.25 * _med[g] and (not nb or u < 0.5 * _med[nb]):
        strays.append(s)
if strays:
    with open("db/strays-to-check.txt", "a") as sf:
        for s in strays:
            sf.write(f"{cid} | {s['g']} | ${s['usd']:,} | {s['d']} | {s['v']} | grade median ${_med[s['g']]:,.0f} | OPEN\n")
    print(f"STRAYS TO CHECK WITH THE OWNER ({len(strays)}): " + "; ".join(f"{s['g']} ${s['usd']:,} {s['d']}" for s in strays) + "  (saved; listed in db/strays-to-check.txt; name them in your shift summary)")
old = c.get("sales") or []
# 16 Dec 2026 13:14 (owner: "Last 16 sales"): the reader now sends each grade's 16 newest sales from ANY date, not only the last 12 months.
# Alt replaces: every old sale of the last 12 months (as before, cleans wrong-card sales) and, for each grade Alt sent, every old sale
# from that grade's oldest Alt sale onward. Older sales stay. Same sale twice (date, grade, price) is kept once. Nothing else is removed.
_oldest = {}
for s in new: _oldest[s["g"]] = min(_oldest.get(s["g"], s["d"]), s["d"])
keep = [s for s in old if "·" in str(s.get("g", "")) or (str(s.get("d", ""))[:10] < cut and str(s.get("d", ""))[:10] < _oldest.get(s.get("g"), "9999"))]
import collections
_have = collections.Counter((s["d"], s["g"], s["usd"]) for s in new)
_k2 = []
for s in keep:
    k = (str(s.get("d", ""))[:10], s.get("g"), int(s.get("usd") or 0))
    if _have[k] > 0: _have[k] -= 1; continue
    _k2.append(s)
keep = _k2
removed = len(old) - len(keep)
c["sales"] = sorted(keep + new, key=lambda s: s["d"], reverse=True)
src = c.get("sources") or []
if url and url not in src: c["sources"] = src + [url]
if pop:   # Alt's counts replace the same grades; grades Alt does not list (e.g. CGC Pristine 10, Black Label) stay
    order = {"PSA": 0, "BGS": 1, "CGC": 2}
    have = {g for g, _ in pop}
    keep_pop = [p for p in (c.get("pop") or []) if p[0] not in have]
    def key(p):
        co, _, gr = p[0].partition(" "); 
        try: v = float(gr)
        except ValueError: v = -1
        return (order.get(co, 9), -v)
    c["pop"] = sorted(pop, key=key) + keep_pop
c["asOf"] = today.isoformat()
open(f, "w").write(json.dumps(c, indent=1, ensure_ascii=False) + "\n")
with open("db/alt-read.txt", "a") as log: log.write(f"{cid} | ONEREAD-DONE | {today.isoformat()} | replaced {removed} sales (last 12 months + Alt's span per grade) with {len(new)} from Alt" + (f"; pop {len(pop)} grades" if pop else "") + "\n")
print(cid, f"replaced {removed} sales (last 12 months + Alt's span per grade) with {len(new)} from Alt" + (f"; pop {len(pop)} grades" if pop else ""))
