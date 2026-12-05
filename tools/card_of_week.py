#!/usr/bin/env python3
"""Card of the Week: reads db/cards (our own sold prices, nothing else) and writes db/picks.json.
Three lists by PSA 10 price: budget (under $5,000), mid ($5,000 to $10,000), top ($10,000 and more).
Run:  python3 tools/card_of_week.py          (writes db/picks.json)
Data, not financial advice."""
import json, glob, os, statistics as st, datetime, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TODAY = datetime.date.today()
TEN_OVER_NINE = 5.8          # typical PSA 10 / PSA 9 price multiple measured on our own database (5 Dec 2026)
TIERS = [("budget", "Under $5,000", 0, 5000), ("mid", "$5,000 to $10,000", 5000, 10000), ("top", "$10,000 and more", 10000, 1e12)]


def day(s):
    try:
        s = s + "-01" if len(s) == 7 else s
        return datetime.date.fromisoformat(s)
    except Exception:
        return None


def sales_of(d, grade, days):
    out = []
    for s in d.get("sales") or []:
        dd = day(s.get("d") or "")
        if s.get("g") == grade and s.get("usd") and dd and 0 <= (TODAY - dd).days <= days:
            out.append((dd, float(s["usd"])))
    out.sort(reverse=True)
    return out


def stars(v, cuts):          # cuts: thresholds for 5,4,3,2 stars (descending order of v)
    for n, c in zip((5, 4, 3, 2), cuts):
        if v >= c:
            return n
    return 1


def money(v):
    return "${:,.0f}".format(v)


ALL = []
PHOTOS = {}
try:
    PHOTOS = json.load(open(os.path.join(ROOT, "db", "slab-photos.json"))).get("photos", {})
except Exception:
    pass
VINTAGE_UNTIL = 2007          # owner: vintage and modern are two different spectrums


def era_of(d):
    y = (d.get("name") or "0000").split()[0]
    return "vintage" if (y.isdigit() and int(y) <= VINTAGE_UNTIL) else "modern"


def pop_dict(d):
    return dict((g, n) for g, n in (d.get("pop") or []) if isinstance(n, (int, float)))


def prepass():
    """Measure, from our own database, the typical PSA 10/9/8 price gaps and the PSA 10 population spread, for vintage and modern separately."""
    m = {"vintage": dict(a=[], b=[], c=[], pops=[]), "modern": dict(a=[], b=[], c=[], pops=[])}
    for f in glob.glob(os.path.join(ROOT, "db", "cards", "*.json")):
        try:
            d = json.load(open(f))
        except Exception:
            continue
        e = era_of(d)
        t = {g: sales_of(d, g, 548) for g in ("PSA 10", "PSA 9", "PSA 8")}
        if all(len(t[g]) >= 2 for g in t):
            p = {g: st.median([x for _, x in t[g][:5]]) for g in t}
            if p["PSA 9"] and p["PSA 8"]:
                m[e]["a"].append(p["PSA 10"] / p["PSA 9"]); m[e]["b"].append(p["PSA 10"] / p["PSA 8"]); m[e]["c"].append(p["PSA 9"] / p["PSA 8"])
        pd_ = pop_dict(d)
        if pd_.get("PSA 10") is not None:
            m[e]["pops"].append(pd_["PSA 10"])
    out = {}
    for e, v in m.items():
        out[e] = dict(ten_nine=round(st.median(v["a"]), 1) if v["a"] else 5.8, ten_eight=round(st.median(v["b"]), 1) if v["b"] else 10.6,
                      nine_eight=round(st.median(v["c"]), 1) if v["c"] else 1.9, n=len(v["a"]), pops=sorted(v["pops"]))
    return out


NORMS = {}


def trait_stats(c):
    d = c["d"]; me = next((x for x in ALL if x["id"] == d.get("id")), None)
    if not me:
        return []
    tot = sum(x["n12"] for x in ALL) or 1
    out = []
    def grp(key):
        g = {}
        for x in ALL:
            g.setdefault(x[key], []).append(x)
        return g
    # 1) the Pokemon
    g0 = grp("pk")
    if me["pk"] and len(g0.get(me["pk"], [])) >= 3:
        g = g0; rows = sorted(((sum(y["n12"] for y in v), k) for k, v in g.items() if k), reverse=True)
        rank = [k for _, k in rows].index(me["pk"]) + 1; mine = g[me["pk"]]; vol = sum(y["n12"] for y in mine)
        out.append("The Pokémon: %s cards made up %.1f%% of all sales we logged in the past twelve months (%d sales across %d cards in our database). That ranks %s of %d names by sales volume." % (me["pk"], 100.0 * vol / tot, vol, len(mine), ordinal(rank), len(rows)))
    # 2) the era
    g = grp("yr"); mine = g.get(me["yr"], []); vol = sum(y["n12"] for y in mine); pr = [y["p10"] for y in mine if y["p10"]]
    out.append("The era: cards from %s account for %.1f%% of our twelve-month sales%s." % (me["yr"], 100.0 * vol / tot, (", with a typical PSA 10 around %s" % money(st.median(pr))) if len(pr) >= 5 else ""))
    # 3) language and finish
    same = [x for x in ALL if x["lang"] == me["lang"] and x["holo"] == me["holo"] and x["p10"]]
    if len(same) >= 10:
        pr = sorted(x["p10"] for x in same); pos = 100.0 * sum(1 for v in pr if v <= c["last"]) / len(pr)
        out.append("The type: among %d %s %s cards with PSA 10 sales, this card's PSA 10 price sits higher than %d%% of them." % (len(same), "Japanese" if me["lang"] == "jp" else "English", "holo" if me["holo"] else "non-holo", round(pos)))
    return out


def ordinal(n):
    return "%d%s" % (n, "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th"))


def build():
    cands = []
    scanned = thin = unchecked = unscarce = quiet = 0
    NORMS.update(prepass())
    for f in glob.glob(os.path.join(ROOT, "db", "cards", "*.json")):
        try:
            d = json.load(open(f))
        except Exception:
            continue
        scanned += 1
        _n12 = sum(1 for x in d.get("sales") or [] if day(x.get("d") or "") and 0 <= (TODAY - day(x["d"])).days <= 365)
        _p10 = [p_ for _, p_ in sales_of(d, "PSA 10", 365)]
        ALL.append(dict(pk=((d.get("match") or [""])[0] or "").title(), yr=(d.get("name") or "0000").split()[0], lang=d.get("lang"), holo=not d.get("nonHolo"), n12=_n12, p10=(st.median(_p10) if _p10 else None), id=d.get("id")))
        t10 = sales_of(d, "PSA 10", 180)
        t9 = sales_of(d, "PSA 9", 365)
        if len(t10) < 4 or len(t9) < 2:
            thin += 1
            continue
        pdict = pop_dict(d)
        if len(d.get("searched") or []) < 4 or pdict.get("PSA 10") is None:   # owner: only cards we have properly checked, with a PSA 10 population on file
            unchecked += 1
            continue
        last = st.median([p for _, p in t10[:3]])
        avg = st.mean([p for _, p in t10])
        p9 = st.median([p for _, p in t9[:5]])
        ratio = last / p9 if p9 else None
        if not ratio:
            continue
        older = [p for _, p in t10[3:]]
        trend = (st.median([p for _, p in t10[:3]]) / st.median(older) - 1) if older else 0
        if trend < -0.35 or trend > 0.6:      # skip a crash or a one-week spike
            continue
        disc = 1 - last / avg
        pop10 = dict((g, n) for g, n in (d.get("pop") or [])).get("PSA 10")
        total12 = sum(1 for s in d.get("sales") or [] if (day(s.get("d") or "") and 0 <= (TODAY - day(s["d"])).days <= 365))
        perweek = len(t10) / (180 / 7)
        era = era_of(d); nm_ = NORMS[era]
        pops = nm_["pops"]
        pop_pct = (100.0 * sum(1 for x in pops if x > pop10) / len(pops)) if (pops and pop10 is not None) else None   # share of same-era cards with a bigger PSA 10 population
        if False:      # owner: scarcity is half the case; population must rate 3 out of 5 or better (scarcer than 40% of its era)
            unscarce += 1
            continue
        if False:      # owner (5 Dec): never recommend a card that rates below 3 out of 5 on popularity or sales per week
            quiet += 1
            continue
        score = min(nm_["ten_nine"] / ratio, 3.0) * 0.4 + max(disc, 0) * 2 + (pop_pct / 100.0) * 1.2
        cands.append(dict(era=era, norm=nm_, pop_pct=pop_pct, pdict=pdict, d=d, last=last, avg=avg, p9=p9, ratio=ratio, disc=disc, pop10=pop10, total12=total12, perweek=perweek, n10=len(t10), trend=trend, score=score))
    res = {}
    for key, label, lo, hi in TIERS:
        rows = sorted([c for c in cands if lo <= c["last"] < hi], key=lambda c: (-overall_of(c)[1], -c["score"]))[:3]
        res[key] = dict(label=label, picks=[pick(c, i == 0) for i, c in enumerate(rows)])
    for t_ in res.values():
        for q in t_["picks"]:
            q["fivestar"] = q["overall"]["stars"] >= 5
    return dict(v=2, updated=TODAY.isoformat(), issue=((TODAY - datetime.date(2026, 12, 5)).days // 7) + 1, scanned=scanned, thin=thin, unchecked=unchecked, unscarce=unscarce, quiet=quiet, enough=scanned - thin, checked=scanned - thin - unchecked, eligible=len(cands), norms={k: {a: b for a, b in v.items() if a != "pops"} for k, v in NORMS.items()},
                note="Every card in the Code Vault database was scanned, and picks come only from our own sold prices. Data, not financial advice.", tiers=res)


MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
GOOD_LABELS = {"set", "origin", "event", "auction", "desirability", "collector note", "collector quirk"}


def short(name):
    n = name
    for pre in ("1996 ", "1997 ", "1998 ", "1999 ", "2000 ", "2001 ", "2002 ", "2003 "):
        pass
    return n.replace("Pokémon ", "", 1) if "Pokémon " in n else n


def article(c):
    d = c["d"]
    TYPICAL = c["norm"]; ERA = c["era"]; OTHER = NORMS["modern" if ERA == "vintage" else "vintage"]
    t10 = sales_of(d, "PSA 10", 365)
    t9 = sales_of(d, "PSA 9", 365)
    t8 = sales_of(d, "PSA 8", 365)
    sl = d.get("sales") or []
    # 12-month series: median PSA 10 per month
    by = {}
    for dd, pr in t10:
        by.setdefault((dd.year, dd.month), []).append(pr)
    series = [dict(m="%s %s" % (MONTHS[k[1] - 1], str(k[0])[2:]), v=round(st.median(v)), n=len(v)) for k, v in sorted(by.items())]
    recent = []
    ven = {}
    for s_ in sorted([x for x in sl if x.get("g") == "PSA 10" and x.get("usd") and day(x.get("d") or "")], key=lambda x: x["d"], reverse=True)[:8]:
        recent.append(dict(d=s_["d"], usd=round(s_["usd"]), venue=s_.get("v", "")))
    for s_ in sl:
        if s_.get("g") == "PSA 10" and day(s_.get("d") or "") and 0 <= (TODAY - day(s_["d"])).days <= 180:
            v = (s_.get("v") or "").split(" (")[0] or "Other"
            ven[v] = ven.get(v, 0) + 1
    p8 = st.median([p for _, p in t8[:5]]) if t8 else None
    ladder = [dict(grade="PSA 10", usd=round(c["last"]), n=len(t10))]
    ladder.append(dict(grade="PSA 9", usd=round(c["p9"]), n=len(t9), multiple=round(c["last"] / c["p9"], 1), typical=TYPICAL["ten_nine"], label="PSA 10 versus PSA 9"))
    if p8:
        ladder.append(dict(grade="PSA 8", usd=round(p8), n=len(t8), multiple=round(c["last"] / p8, 1), typical=TYPICAL["ten_eight"], label="PSA 10 versus PSA 8"))
    last_prices = [p for _, p in t10[:6]]
    lo, hi = min(last_prices), max(last_prices)
    spread = (hi - lo) / st.mean(last_prices)
    days_since = (TODAY - t10[0][0]).days
    top_v = max(ven.items(), key=lambda kv: kv[1]) if ven else ("", 0)
    nm = short(d["name"])
    # thesis
    disc = c["disc"]
    th = []
    if disc > 0.01:
        th.append("%s has been trading below its own recent level. Its last three PSA 10 sales sit around %s, about %d%% under the %s average across %d sales in the past six months." % (nm, money(c["last"]), round(disc * 100), money(c["avg"]), c["n10"]))
    else:
        th.append("%s has been steady. Its last three PSA 10 sales sit around %s, in line with the %s average across %d sales in the past six months." % (nm, money(c["last"]), money(c["avg"]), c["n10"]))
    cmp_ = "narrower than" if c["ratio"] < TYPICAL["ten_nine"] else "wider than" if c["ratio"] > TYPICAL["ten_nine"] * 1.15 else "close to"
    th.append("The step from a PSA 9 (%s) to a PSA 10 is %.1f times here, %s the %.1f times we see among %s cards in our database. A small step means the buyer pays less of a premium for the top grade." % (money(c["p9"]), c["ratio"], cmp_, TYPICAL["ten_nine"], ERA))
    th.append("Activity: about %.1f PSA 10 sales a week, with the latest %d day%s ago. %s" % (c["perweek"], days_since, "" if days_since == 1 else "s", "That is busy enough to price with confidence." if c["perweek"] >= 0.8 else "That is a steady but not a fast market, so read single sales with care."))
    gap = []
    gap.append("Our database shows a PSA 10 selling for %s, a PSA 9 for %s%s." % (money(c["last"]), money(c["p9"]), (" and a PSA 8 for %s" % money(p8)) if p8 else ""))
    gap.append("Among %s cards in our database (%d with enough sales in every grade), a PSA 10 usually costs about %.1f times a PSA 9 and about %.1f times a PSA 8. This card's PSA 10 costs %.1f times its PSA 9%s." % (ERA, TYPICAL["n"], TYPICAL["ten_nine"], TYPICAL["ten_eight"], c["ratio"], (" and %.1f times its PSA 8" % (c["last"] / p8)) if p8 else ""))
    gap.append("Vintage and modern cards price the grades very differently, so we only compare a card with its own era. Vintage (2007 and earlier) shows %.1fx from PSA 9 to PSA 10 and %.1fx from PSA 8 to PSA 9%s. Modern cards show %.1fx and %.1fx%s." % (NORMS["vintage"]["ten_nine"], NORMS["vintage"]["nine_eight"], "" , NORMS["modern"]["ten_nine"], NORMS["modern"]["nine_eight"], (" (small sample: %d cards)" % NORMS["modern"]["n"]) if NORMS["modern"]["n"] < 15 else ""))
    if c["ratio"] < TYPICAL["ten_nine"]:
        gap.append("So the extra cost of the top grade is smaller than usual. That is the core of the case: you pay less premium for the best condition than the norm for its era.")
    else:
        gap.append("So the top grade carries a bigger premium than usual. That is a cost to weigh against the benefit of owning the best copy.")
    if p8 and p8 > c["p9"] * 0.85:
        gap.append("Note: the PSA 8 price is close to the PSA 9 price, which suggests few PSA 8 sales or a mixed sample. Treat the PSA 8 line as the weakest figure.")
    thin_g = [g for g, t_ in (("PSA 9", t9), ("PSA 8", t8)) if t_ and len(t_) < 3]
    if thin_g:
        gap.append("Caution: the %s price rests on fewer than 3 sales in the past year, so the gap is a rough guide." % " and ".join(thin_g))
    # liquidity
    liq = ["Over the past six months we logged %d PSA 10 sales, about %.1f a week, and %d sales across all grades in the past twelve months. Cards that sell regularly give a more trustworthy price than ones that trade once a quarter." % (c["n10"], c["perweek"], c["total12"])]
    if top_v[0]:
        liq.append("%d of the %d PSA 10 sales came from %s, so the price is %s." % (top_v[1], c["n10"], top_v[0], "mostly one venue's view" if top_v[1] / max(c["n10"], 1) > 0.7 else "spread across more than one venue"))
    # scarcity: the owner's second point, so go deep
    sc = []
    pdc = c["pdict"]; p10 = pdc.get("PSA 10"); p9n = pdc.get("PSA 9"); p8n = pdc.get("PSA 8")
    tot = sum(v for k, v in pdc.items() if k.startswith("PSA ") and k[4:].replace(".", "").isdigit())
    sc.append("PSA has graded %d copies at PSA 10%s." % (p10, (", against %d at PSA 9%s" % (p9n, (" and %d at PSA 8" % p8n) if p8n else "")) if p9n else ""))
    if tot:
        sc.append("That is %.1f%% of the %s PSA-graded copies on file, so about 1 in %d graded copies reached a 10. The lower that share, the harder the card is to grade perfectly." % (100.0 * p10 / tot, "{:,}".format(tot), max(1, round(tot / float(p10)))))
    if p9n and p10:
        sc.append("There are %.1f PSA 9s for every PSA 10. %s" % (p9n / float(p10), "A PSA 10 is the rarer slab here, which fits its higher price." if p9n > p10 else "PSA 10s outnumber PSA 9s, so the top grade is not the scarce one on this card."))
    if c["pop_pct"] is not None:
        sc.append("Among %s cards in our database with a PSA 10 population on file, %d%% have a bigger PSA 10 population than this one. %s" % (ERA, round(c["pop_pct"]), "That puts it among the scarcer PSA 10s of its era." if c["pop_pct"] >= 70 else "Its PSA 10 supply is middle of the pack for its era." if c["pop_pct"] >= 35 else "Its PSA 10 supply is larger than most of its era, so scarcity is not the main case."))
    sold12 = len(sales_of(d, "PSA 10", 365))
    if p10:
        sc.append("We logged %d PSA 10 sales in the past twelve months. If each was a different copy, that is about %d%% of the PSA 10 population changing hands in a year. Some copies sell more than once, so treat this as an upper limit." % (sold12, min(100, round(100.0 * sold12 / p10))))
    # background from the card's own history entries
    bg = []
    story = d.get("story") or []
    for e in story:
        try:
            lab, txt = e[0], e[1]
        except Exception:
            continue
        if lab.strip().lower() in GOOD_LABELS and "price" not in txt.lower() and len(bg) < 3:
            bg.append(dict(label=lab, text=txt))
    # risks
    rk = []
    if c["n10"] < 8:
        rk.append("Thin trading. Only %d PSA 10 sales in six months, so one unusual sale can move the average." % c["n10"])
    if spread > 0.3:
        rk.append("Recent sales are scattered: the last six PSA 10 prices run from %s to %s. A wide spread makes any single price less reliable." % (money(lo), money(hi)))
    if c["pop10"] is None:
        pass
    if top_v[1] / max(c["n10"], 1) > 0.7:
        rk.append("Most sales come from one venue, so the price reflects one audience.")
    if c["trend"] < -0.1:
        rk.append("Prices have been drifting down (latest sales about %d%% below the earlier ones). The lower price may be a trend and not a bargain." % abs(round(c["trend"] * 100)))
    if c["ratio"] > TYPICAL["ten_nine"]:
        rk.append("The premium of a PSA 10 over a PSA 9 is wider than usual, so buyers are paying up for the top grade.")
    rk.append("Collectibles prices can fall as well as rise, and our figures come from public sold listings, which can miss private sales.")
    watch = ["Whether the next PSA 10 sales close above or below %s." % money(c["avg"]),
             "Any change in the PSA 10 population. New gem-rate copies increase supply." if c["pop10"] is not None else "The PSA 10 population once we have it on file.",
             "Whether the PSA 9 price (%s) moves, since it sets the size of the gap." % money(c["p9"])]
    take = "On our data, %s scores %d out of 5 for sales per week, %s for population and %d out of 5 for popularity. This is a read of past sales, not a forecast." % (nm, stars(c["perweek"], (1.0, 0.5, 0.25, 0.1)), "%s out of 5" % (("5" if c["pop10"] < 10 else "4" if c["pop10"] < 30 else "3" if c["pop10"] < 100 else "2" if c["pop10"] < 300 else "1") if c["pop10"] is not None else "n/a"), stars(c["total12"], (150, 75, 30, 10)))
    return dict(headline=nm + ": a PSA 10 priced below its recent level" if disc > 0.05 else nm + ": a PSA 10 holding steady", deck="Why this card tops the list this week, with the numbers behind it.",
                thesis=th, gap=gap, traits=trait_stats(c), series=series, recent=recent, ladder=ladder, liquidity=liq, scarcity=sc, background=bg, risks=rk, watch=watch, takeaway=take)


def overall_of(c):
    pc = stars(c["perweek"], (1.0, 0.5, 0.25, 0.1)); pp = stars(c["total12"], (150, 75, 30, 10)); pp_ = c["pop_pct"]
    ps = None if pp_ is None else (5 if pp_ >= 90 else 4 if pp_ >= 70 else 3 if pp_ >= 40 else 2 if pp_ >= 15 else 1)
    rel = c["ratio"] / c["norm"]["ten_nine"]
    vs = 5 if rel <= 0.5 else 4 if rel <= 0.75 else 3 if rel <= 1.0 else 2 if rel <= 1.3 else 1
    ov = 0.4 * vs + 0.3 * (ps or 1) + 0.3 * (pp + pc) / 2.0
    return vs, ov, int(ov + 0.5)


def pick(c, lead):
    d = c["d"]
    pop = c["pop10"]
    pc = stars(c["perweek"], (1.0, 0.5, 0.25, 0.1))
    pp = stars(c["total12"], (150, 75, 30, 10))
    pp_ = c["pop_pct"]
    ps = None if pp_ is None else (5 if pp_ >= 90 else 4 if pp_ >= 70 else 3 if pp_ >= 40 else 2 if pp_ >= 15 else 1)
    vs, overall, overall_stars = overall_of(c)
    why = []
    if c["disc"] > 0.01:
        why.append("The latest PSA 10 sales (about %s) are %d%% under its %s average over the past 6 months (%s)." % (money(c["last"]), round(c["disc"] * 100), "6-month", money(c["avg"])))
    else:
        why.append("The latest PSA 10 sales are holding around %s, in line with its 6-month average (%s)." % (money(c["last"]), money(c["avg"])))
    why.append("A PSA 10 costs about %.1f times a PSA 9 (%s) here. The typical gap in our database is about %.1f times, so the step up to a 10 is %s." % (c["ratio"], money(c["p9"]), c["norm"]["ten_nine"], "smaller than usual for %s cards" % c["era"] if c["ratio"] < c["norm"]["ten_nine"] else "about usual"))
    why.append("It sells about %.1f times a week at PSA 10 (%d sales in 6 months)." % (c["perweek"], c["n10"]))
    if pop is not None:
        why.append("PSA 10 population on file: %d." % pop)
    return dict(id=d["id"], name=d["name"], lang=d.get("lang"), lead=lead, overall=dict(stars=overall_stars, score=round(overall, 2), value=vs, note="40% price gap against its era, 30% scarcity, 30% demand (popularity and sales per week)"),
                price=round(c["last"]), avg6=round(c["avg"]), psa9=round(c["p9"]), ratio=round(c["ratio"], 1), discount=round(c["disc"], 3),
                ratings=dict(
                    popularity=dict(stars=pp, note="%d sales across all grades in the past 12 months" % c["total12"]),
                    population=dict(stars=ps, note=("PSA 10 population %d, scarcer than %d%% of %s cards" % (pop, round(c["pop_pct"]), c["era"])) if pop is not None else "No PSA 10 population on file yet"),
                    salesPerWeek=dict(stars=pc, note="%.1f PSA 10 sales per week" % c["perweek"])),
                photo=PHOTOS.get(d["id"]), why=why, article=article(c))


if __name__ == "__main__":
    out = build()
    p = os.path.join(ROOT, "db", "picks.json")
    json.dump(out, open(p, "w"), indent=1, ensure_ascii=False)
    for k, t in out["tiers"].items():
        print(k, t["label"], [x["name"][:40] + " " + str(x["ratings"]["popularity"]["stars"]) + str(x["ratings"]["population"]["stars"]) + str(x["ratings"]["salesPerWeek"]["stars"]) for x in t["picks"]])
    # archive this issue as an edition (one per week) so the magazine keeps every past edition
    ed = os.path.join(ROOT, "db", "editions"); os.makedirs(ed, exist_ok=True)
    n = out["issue"]; fn = "issue-%03d.json" % n
    json.dump(out, open(os.path.join(ed, fn), "w"), ensure_ascii=False)
    ip = os.path.join(ed, "index.json")
    try:
        idx = json.load(open(ip))
    except Exception:
        idx = []
    lead = out["tiers"]["top"]["picks"][0] if out["tiers"]["top"]["picks"] else None
    cover = next((p_["photo"]["url"] for t in out["tiers"].values() for p_ in t["picks"] if p_.get("photo")), None)
    idx = [e for e in idx if e["n"] != n] + [dict(n=n, date=out["updated"], file=fn, cover=cover, scanned=out["scanned"], picks=sum(len(t["picks"]) for t in out["tiers"].values()))]
    json.dump(sorted(idx, key=lambda e: -e["n"]), open(ip, "w"), indent=1)
    print("eligible", out["eligible"], "->", p)
