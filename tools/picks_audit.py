#!/usr/bin/env python3
"""Run:  python3 tools/picks_audit.py /tmp/x/picks-audit.json   (Friday deep dive, 18 Dec 2026)
Deep-dive audit of EVERY eligible Picks card (our own Alt data only).
Checks PSA 10 and PSA 9 sales for: mixed versions (price clusters, matched to sister files), duplicate files,
grade mismatches, far-off prices, stale sales. Writes the JSON to the path given."""
import sys, os, json, glob, math, re, statistics as st, collections, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
os.chdir(ROOT)
import card_of_week as cw
cw.build()
cands = cw.PEERS
TODAY = cw.TODAY
OUT = sys.argv[1] if len(sys.argv) > 1 else "picks-audit.json"   # keep it out of the repo (e.g. a scratch folder)

ALLF = {}
for f in glob.glob(os.path.join(ROOT, "db", "cards", "*.json")):
    try: ALLF[os.path.basename(f)[:-5]] = json.load(open(f))
    except Exception: pass

def sales(d, g, days=365):
    return cw.sales_of(d, g, days)

def num_of(d):
    m = re.search(r"#\s*([A-Za-z]*\d+[A-Za-z]*)", d.get("name") or "")
    if m: return m.group(1).lstrip("0").lower()
    m = re.search(r"-(\d+)(?:-holo|-jp)?$", d.get("id") or "")
    return m.group(1).lstrip("0") if m else None

def kind(d):
    i = d.get("id") or ""; n = (d.get("name") or "").lower()
    return dict(jp=("japanese" in i or d.get("lang") == "ja"), first=("1st-edition" in i), rev=("reverse" in i),
                shadowless=("shadowless" in i), promo=("promo" in i))

# ---- sister files: same species and card number, different file ----
by_sn = collections.defaultdict(list)
for k, d in ALLF.items():
    sp = (cw.species(d) or "").lower(); n = num_of(d)
    if sp and n: by_sn[(sp, n)].append(k)

# ---- duplicates: shared Alt source, or shared sales ----
src = collections.defaultdict(set)
for k, d in ALLF.items():
    for u in d.get("sources") or []:
        if "alt.xyz/itm/" in u: src[u.split("?")[0].rstrip("/")].add(k)
sig = {}
for k, d in ALLF.items():
    sig[k] = set((s.get("d"), s.get("g"), s.get("usd"), s.get("v")) for s in d.get("sales") or [] if s.get("g") in ("PSA 10", "PSA 9"))
inv = collections.defaultdict(set)
for k, s in sig.items():
    for x in s: inv[x].add(k)

def clusters(prices):
    """Split sorted log prices at the biggest gap; return (low, high, gapratio) or None."""
    if len(prices) < 4: return None
    p = sorted(prices); best = (0, None)
    for i in range(1, len(p)):
        r = p[i] / p[i - 1] if p[i - 1] else 0
        if r > best[0]: best = (r, i)
    r, i = best
    lo, hi = p[:i], p[i:]
    return lo, hi, r

rep = []
elig = set()
for c in cands:
    d = c["d"]; k = d["id"]; elig.add(k)
    f = dict(id=k, name=d["name"], last=round(c["last"]), problems=[], notes=[])
    t10 = sales(d, "PSA 10"); t9 = sales(d, "PSA 9")
    p10 = [p for _, p in t10]; p9 = [p for _, p in t9]
    m10 = st.median(p10) if p10 else None; m9 = st.median(p9) if p9 else None
    # 1. mixed versions: two price clusters
    for g, pp, med in (("PSA 10", p10, m10), ("PSA 9", p9, m9)):
        cl = clusters(pp)
        if not cl: continue
        lo, hi, r = cl
        small = lo if len(lo) <= len(hi) else hi
        if r >= 2.5 and len(small) >= 2 and min(len(lo), len(hi)) >= 0.15 * len(pp):
            # which sister file sits at the small cluster's price?
            sm = st.median(small); match = []
            sp = (cw.species(d) or "").lower(); n = num_of(d)
            for o in by_sn.get((sp, n), []):
                if o == k: continue
                op = [p for _, p in sales(ALLF[o], g)]
                if len(op) >= 2 and 0.6 <= st.median(op) / sm <= 1.67: match.append("%s (%s median $%.0f)" % (o, g, st.median(op)))
            f["problems"].append(dict(kind="two-clusters", grade=g, low=[round(x) for x in lo], high=[round(x) for x in hi], gap=round(r, 1), sisters=match))
    # 2. grade mismatch
    if m10 and m9 and m9 >= m10:
        f["problems"].append(dict(kind="grade-inverted", note="PSA 9 median $%.0f >= PSA 10 median $%.0f" % (m9, m10)))
    if m9:
        low10 = [(str(dd), p) for dd, p in t10 if p < 0.8 * m9]
        if low10: f["problems"].append(dict(kind="psa10-below-psa9", sales=low10, m9=round(m9)))
    if m10:
        hi9 = [(str(dd), p) for dd, p in t9 if p > 1.0 * m10]
        if hi9: f["problems"].append(dict(kind="psa9-above-psa10", sales=hi9, m10=round(m10)))
    # 3. far prices
    for g, tt, med in (("PSA 10", t10, m10), ("PSA 9", t9, m9)):
        if not med or len(tt) < 4: continue
        far = [(str(dd), p) for dd, p in tt if p > 3 * med or p < med / 3]
        if far: f["problems"].append(dict(kind="far-price", grade=g, median=round(med), sales=far))
    # 4. duplicates
    dups = collections.Counter()
    for x in sig[k]:
        for o in inv[x]:
            if o != k: dups[o] += 1
    for o, nshared in dups.items():
        if nshared >= 4 and nshared >= 0.5 * min(len(sig[k]), len(sig[o]) or 1):
            f["problems"].append(dict(kind="duplicate-sales", other=o, shared=nshared, mine=len(sig[k]), theirs=len(sig[o])))
    for u in d.get("sources") or []:
        u2 = u.split("?")[0].rstrip("/")
        others = src.get(u2, set()) - {k}
        if others: f["problems"].append(dict(kind="shared-alt-link", link=u2, others=sorted(others)))
    # 5. stale
    newest = max((cw.day(s.get("d") or "") for s in d.get("sales") or [] if cw.day(s.get("d") or "")), default=None)
    if t10 and (TODAY - t10[0][0]).days > 90: f["problems"].append(dict(kind="stale-psa10", newest=str(t10[0][0])))
    if newest and (TODAY - newest).days > 60: f["problems"].append(dict(kind="stale-any", newest=str(newest)))
    # 6. kind vs name sanity: 1st edition in id but not in name, etc
    nm = d["name"].lower()
    if ("1st-edition" in k) != ("1st edition" in nm): f["problems"].append(dict(kind="edition-label", note="id and name disagree on 1st Edition"))
    if ("japanese" in k) != ("japanese" in nm): f["problems"].append(dict(kind="lang-label", note="id and name disagree on Japanese"))
    rep.append(f)

json.dump(dict(date=str(TODAY), eligible=len(cands), cards=rep), open(OUT, "w"), indent=1, ensure_ascii=False)
cnt = collections.Counter(p["kind"] for f in rep for p in f["problems"])
print("eligible", len(cands), "with problems", sum(1 for f in rep if f["problems"]), dict(cnt))
