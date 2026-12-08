#!/usr/bin/env python3
"""Save sales read with db/tools/alt_read.js into a card file.
   python3 db/tools/ingest_alt.py <card-id> "<grade, e.g. PSA 8 / BGS 9.5 / CGC 10>" "<YYMMDD:price:VT,...>"
   Skips a row when the same grade, the same price and a date within 3 days is already saved. Then run dbtool.py list (rebuilds db/index.json) and dbtool.py validate, then commit and push."""
import json, sys, datetime as dt
cid, grade, data = sys.argv[1], sys.argv[2], sys.argv[3]
f = f'db/cards/{cid}.json'; c = json.load(open(f))
have = [(s['g'], dt.date.fromisoformat(s['d'][:10]), s['usd']) for s in c['sales']]
V = {'A': 'Alt', 'E': 'eBay', 'P': 'PWCC/Fanatics Collect', 'G': 'Goldin', 'H': 'Heritage', 'C': 'CardHobby'}; T = {'a': 'auction', 'b': 'best offer', 'n': 'buy now', 'f': 'fixed price'}
add = 0
for r in filter(None, data.split(',')):
    d, u, vt = r.split(':'); day = dt.datetime.strptime(d, '%y%m%d').date(); u = int(u)
    if day < dt.date.today() - dt.timedelta(days=365): continue   # THE ONE RULE: never save a sale older than 1 year
    if any(g == grade and abs(x - u) < 1 and abs((dd - day).days) <= 3 for g, dd, x in have): continue
    c['sales'].append({'d': day.isoformat(), 'g': grade, 'usd': u, 'v': f'Alt-reported {V[vt[0]]} ({T[vt[1]]})'}); have.append((grade, day, u)); add += 1
c['asOf'] = dt.date.today().isoformat()   # the app caches a card by ?a=<asOf>, so this must change
open(f, 'w').write(json.dumps(c, indent=1, ensure_ascii=False) + '\n'); print(cid, grade, 'added', add)
