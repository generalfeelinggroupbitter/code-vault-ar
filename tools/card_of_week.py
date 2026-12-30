#!/usr/bin/env python3
"""Card of the Week: reads db/cards (our own sold prices, nothing else) and writes db/picks.json.
Three lists by PSA 10 price: budget (under $5,000), mid ($5,000 to $10,000), top ($10,000 and more).
Run:  python3 tools/card_of_week.py          (writes db/picks.json)
Data, not financial advice."""
import math, re, json, glob, os, statistics as st, datetime, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TODAY = datetime.date.today()
TEN_OVER_NINE = 5.8          # typical PSA 10 / PSA 9 price multiple measured on our own database (5 Dec 2026)
TIERS = [("entry", "Under $1,000", 0, 1000), ("budget", "$1,000 to $5,000", 1000, 5000), ("mid", "$5,000 to $10,000", 5000, 10000), ("top", "$10,000 and more", 10000, 1e12)]   # owner, 9 Dec 2026: an under-$1k band too
WEIGHTS = dict(popularity=.30, priceGap=.15, population=.25, setTier=.10, newSets=.05, salesPerWeek=.05, risk=.10)   # owner, 17 Dec 2026: "scarcity and popularity should be very very important" (were 20% and 15%)   # owner, 9 Dec 2026: five criteria, then sales per week and price swings added
POLL = json.load(open(os.path.join(ROOT, "db", "popularity.json")))
UPCOMING = json.load(open(os.path.join(ROOT, "db", "upcoming.json")))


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
ALL_SP = []
PHOTOS = {}
try:
    PHOTOS = json.load(open(os.path.join(ROOT, "db", "slab-photos.json"))).get("photos", {})
except Exception:
    pass
# Cards whose sales are mixed up with a reprint, never picked until the miners fix them (15 Dec 2026):
# the 2000 Wizards Birthday Pikachu #24 file holds the 2021 Celebrations reprint's ~$150 PSA 10 sales.
SKIP = {"birthday-pikachu-wizards-black-star-promo-24-holo",
        "rocket-s-tyranitar-japanese-vs-series-holo-142"}   # 16 Dec: same sales as the 1st Edition file (VS was only printed 1st Edition): a duplicate, for the Miners to merge
# 18 Dec 2026 deep dive (claude/picks-deep-dive-2026-12-18.md): mixed with another card or a duplicate file, for the Miners to fix
SKIP |= {
    "umbreon-pop-series-5-gold-star-17",          # holds the 2021 Celebrations reprint (PSA 10 ~$250, pop 21,121 = the reprint's pop; same Alt link as the Celebrations file)
    "mew-ex-ex-legend-maker-holo-88",             # holds the 2021 Celebrations Classic Collection reprint (PSA 10 ~$100, pop 8,410); the one $2,673 PSA 9 is the real 2006 card
    "pikachu-s-japanese-promo",                   # matches on PIKACHU + JAPANESE only: 16 PSA 10s in 10 days at ~$130, pop 15,164: a common modern promo mixed in
    "charizard-base-set-1st-edition-holo-4",      # PSA 10 sales of $1,750, $4,950 and $17,000 beside ~$1M ones: other versions mixed in
    "charizard-dragon-frontiers-gold-star-100",   # PSA 10 sales of $12, $15, $5,500, $9,000 beside ~$300k-500k: other cards mixed in
    "charizard-ex-dragon-holo-100",               # EX Dragon Charizard #100 file holds the Dragon Frontiers Gold Star's sales (28 shared)
    "meganium-109",                               # PSA 10 sales of $31, $19,400 and $86,000 on a pop-10 card: mixed with another card
    "alakazam-ex-crystal-guardians-gold-star-99", # duplicate of alakazam-crystal-guardians-gold-star-99 (same Alt link, same sales)
    "azelf-japanese-temple-of-anger-1st-edition", "azelf-japanese-diamond-pearl-temple-of-anger-1st-edition-holo",
    "azelf-lv-x-japanese-temple-of-anger-1st-edition",   # three copies of azelf-lv-x-japanese-diamond-pearl-temple-of-anger-1st-edition-holo (all 31 sales shared)
    "magnezone-lv-x-japanese-temple-of-anger-1st-edition-holo", "magnezone-lv-x-japanese-temple-of-anger-1st-edition",   # copies of the diamond-pearl Magnezone LV.X file
    "leafeon-japanese-diamond-pearl-dawn-dash-1st-edition-holo",   # copy of the Leafeon LV.X Dawn Dash file (same Alt link)
    "lucario-japanese-heatran-half-deck-1st-edition",     # all 11 sales are in lucario-japanese-diamond-pearl-heatran-half-deck-1st-edition-holo
    "mewtwo-japanese-heatran-vs-regigigas-deck-kit-1st-edition",   # copy of the -150 file (same Alt link, all 20 sales)
    "regigigas-japanese-half-deck-1st-edition",   # holds Mewtwo LV.X sales (same Alt link as mewtwo-lv-x-japanese-1st-edition-holo)
    "mewtwo-lv-x-japanese-1st-edition-holo",      # copy of mewtwo-lv-x-japanese-diamond-pearl-regigigas-half-deck-1st-edition-holo; matches on MEWTWO + JAPANESE only
    "dialga-japanese-giratina-vs-deck-kit-half-deck-1st-edition-holo-7", "giratina-japanese-vs-dialga-deck-kit-half-deck-1st-edition-holo-7",   # two different cards holding the same 31 sales
    "arceus-lv-x-japanese-lightning-psychic-deck", "arceus-lv-x-japanese-card-game-dpt-deck-grass-fire-11",   # two deck versions sharing 7 sales: mixed
    "mewtwo-japanese-vending-series-1-150", "mewtwo-japanese-vending-series-3-150",   # two vending series holding 28 of the same sales: which is which unknown
    "omanyte-japanese-vending-series-2-138", "omanyte-japanese-vending-series-3-138",  # same: one Alt link, 32 identical sales
    "charmeleon-stormfront-holo-102",             # copy of charmeleon-stormfront-secret-rare-holo (26 of 27 sales)
    "dragonite-japanese-cry-from-mysterious-holo-180",   # copy of dragonite-japanese-diamond-pearl-cry-from-the-mysterious-holo
    "electabuzz-legend-promo-69",                 # its 11 sales are all in electabuzz-japanese-legend-promo-holo-69
    "erika-s-vileplume-japanese-tamamushi-city-gym-deck-45-holo",   # copy of the Leaders' Stadium file (same Alt link)
    "gliscor-lv-x-japanese-heatran-vs-regigigas-competition-deck-kit-holo",   # 19 sales shared with the Heatran half deck file
    "hooh-legend-japanese-collection-1st-edition-holo-16",   # copy of ho-oh-legend-japanese-heartgold-collection-1st-edition-holo-15-16
    "mareep-legend-promo-8", "phanpy-japanese-hgss-campaign-promo-holo-9", "totodile-japanese-legend-promo-holo-7",   # HGSS campaign promos saved twice
    "michina-temple-dpt-series-promo-44",         # copy of michina-temple-japanese-advent-of-arceus-promo-holo-44
}
# 23 Dec 2026 deep dive (claude/picks-deep-dive-2026-12-23.md): new files from the 2016 and promo sweeps
# (a) two DIFFERENT cards holding the same sales and the same PSA 10 count: which file is right is unknown, so both are out
SKIP |= {
    "gyarados-holo-123", "gyarados-ex-breakpoint-123",                         # HGSS Gyarados vs BREAKpoint Gyarados EX: 26 shared sales, PSA 10 pop 1541/1544
    "azumarill-neo-genesis-unlimited-holo-2", "azumarill-holo-2",              # Neo Genesis vs HGSS Azumarill #2: 21 shared sales, both PSA 10 pop 15
    "blaine-s-arcanine-gym-challenge-unlimited-holo-1", "arcanine-holo-1",     # Gym Challenge Blaine's Arcanine vs HGSS Arcanine #1: 22 shared, both pop 61
    "m-venusaur-ex-2", "m-venusaur-ex-evolutions-2",                           # XY vs Evolutions M Venusaur EX #2: 24 shared, both pop 2,682
    "pikachu-japanese-promo-99", "cosplay-pikachu-japanese-illustration-collection-promo-99", "pikachu-japanese-promo",   # 2008 Yokohama Pikachu #99, 2014 Cosplay Pikachu #99, Charizard Y business card Pikachu: ~30 shared, pop ~1,427
    "pikachu-japanese-promo-151", "pretend-gyarados-pikachu-japanese-special-box-promo-holo-151",   # Card Game Classroom Pikachu vs Pretend Gyarados Pikachu #151: 27 shared, pop 2,455
    "warm-pikachu-japanese-promo-95", "pikachu-japanese-promo-holo-95",        # Uniqlo Warm Pikachu vs Spring Battle Road Pikachu #95: 30 shared, pop 240
    "houndoom-japanese-sp-1st-edition-10", "m-houndoom-ex-japanese-red-flash-1st-edition-10",   # 2008 SP half deck Houndoom vs 2015 Red Flash M Houndoom EX: 29 shared
    "diancie-japanese-promo-92", "diancie-ex-japanese-promo-92",               # Diancie vs Diancie EX #092 XY-P: all 20 sales shared
    "yveltal-japanese-collection-63", "yveltal-japanese-collection-first-63",  # Collection Y unlimited vs 1st Edition: all 30 sales and pop 244 the same
    "m-blastoise-ex-japanese-collection-15", "m-blastoise-ex-japanese-collection-first-15",   # Collection Y unlimited vs 1st Edition: all 28 sales the same
    "gyarados-ancient-origins-cosmos-holo-21", "gyarados-ancient-origins-holo-21",   # cosmos vs regular holo: all 31 sales and pop 152 the same
    "nidoking-evolutions-promo-prerelease-45",                                 # prerelease file holds 2 PSA 10 sales ($2,400) at the regular holo's price, between its own ~$600 ones
}
# (b) the same card saved twice: the copy is out, the file with more sales stays
SKIP |= {
    "mega-tokyos-pikachu-japanese-promo-98",            # copy of mega-tokyo-pikachu-xy-promo-center-98
    "poncho-wearing-pikachu-japanese-promo-203", "poncho-wearing-pikachu-japanese-promo",   # copies of poncho-wearing-pikachu-mega-campaign-promo-center-203
    "pikachu-japanese-promo-229",                       # copy of 15th-anniversary-full-art-pikachu-bw-promo-center-229
    "mewtwo-ex-star-promo-xy125",                       # copy of mewtwo-ex-promo-xy125
    "pikachu-ex-star-promo-xy124",                      # copy of pikachu-ex-star-red-blue-collection-promo-xy124
    "giratina-star-promo-holo-bw74",                    # copy of giratina-star-promo-bw74
    "gliscor-lv-x-japanese-diamond-pearl-heatran-half-deck-holo",   # copy of gliscor-lv-x-japanese-heatran-half-deck-1st-edition-holo
    "pikachu-japanese-promo-64",                        # copy of pikachu-japanese-break-promo-64
    "sapporos-pikachu-japanese-promo-5",                # copy of sapporo-pikachu-sm-promo-center-5
    "m-gengar-ex-japanese-promo-79",                    # copy of m-gengar-ex-xy-promo-center-79
    "charizard-japanese-ex-battle-boost-11",            # copy of charizard-japanese-ex-battle-boost-holo-11 (same Alt link)
    "shaymin-ex-japanese-6-emerald-break-87",           # copy of shaymin-ex-japanese-emerald-break-xy6-holo-87 (same Alt link)
}
# 30 Dec 2026 deep dive (claude/picks-deep-dive-2026-12-30.md), for the Miners to fix
SKIP |= {
    "giratina-japanese-cry-from-mysterious-holo",          # loose match (GIRATINA+MYSTERIOUS): holds the DP Cry From the Mysterious file's 16 sales (same Alt link) plus $94-$115 PSA 10s from another Giratina
    "pikachu-star-promo-sm234",                            # SM234 is a 2019 promo (modern) saved as "2016": same 28 sales and pop 196 as the 2019 Pikachu & Eevee GX box file
    "poncho-wearing-pikachu-japanese-center-promo", "poncho-wearing-pikachu-japanese-promo-37",   # 2016 M Charizard X Poncho Pikachu vs 2017 SM-P #037 Poncho Pikachu: 28 shared sales, both pop 1,462
    "mesprit-lv-x-japanese-cry-from-mysterious-1st-edition",   # copy of mesprit-lv-x-japanese-diamond-pearl-cry-from-the-mysterious-1st-edition-holo (29 of 31 shared)
    "gallade-4-lv-x-japanese-half-deck-holo",              # copy of gallade-4-lv-x-japanese-competitive-half-deck-1st-edition-holo-9 (29 of 31 shared) plus a stray $70 PSA 10
    "porygon-z-lv-x-japanese-temple-of-anger-1st-edition",  # loose match (PORYGON): copy of the diamond-pearl Porygon-Z LV.X file (27 shared)
}
VINTAGE_UNTIL = 2007          # owner: vintage and modern are two different spectrums


def year_of(d):
    y = (d.get("name") or "0000").split()[0]
    return int(y) if y.isdigit() else 0


def era_of(d):   # owner, 9 Dec 2026: vintage to 2003 (WotC + e-Series), mid 2003-2016 (EX to XY), modern 2017+
    y = year_of(d); ex = "-ex-" in (d.get("id") or "") or " EX " in (d.get("name") or "")
    return "vintage" if (y and y <= 2003 and not ex) else "mid" if (y and y <= 2016) else "modern"


def tier_stars(d):   # owner: Gold Stars are the priciest, then other vintage, then mid era, then modern
    if "gold-star" in (d.get("id") or ""): return 5
    return {"vintage": 4, "mid": 3, "modern": 2}[era_of(d)]


def pop_dict(d):
    return dict((g, n) for g, n in (d.get("pop") or []) if isinstance(n, (int, float)))


def prepass():
    """Measure, from our own database, the typical PSA 10/9/8 price gaps and the PSA 10 population spread, for vintage and modern separately."""
    m = {e: dict(a=[], b=[], c=[], pops=[]) for e in ("vintage", "mid", "modern")}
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

# ---- the owner's five criteria (9 Dec 2026) ----
def _recent_ids(days=28):   # cards picked in the last 4 weeks are skipped (owner)
    ids = set(); ed = os.path.join(ROOT, "db", "editions")
    for f in glob.glob(os.path.join(ed, "issue-*.json")):
        try:
            j = json.load(open(f)); dd = datetime.date.fromisoformat(j.get("updated", "2000-01-01"))
        except Exception:
            continue
        if 0 < (TODAY - dd).days <= days:
            for t in (j.get("tiers") or {}).values():
                ids.update(p_["id"] for p_ in t.get("picks", []))
    return ids


RECENT = _recent_ids()
POLL_ALL = [n.lower() for n in POLL["overall"]]
POLL_GEN = [[n.lower() for n in g] for g in POLL["byGeneration"]]
POLL_NAMES = sorted(set(POLL_ALL + [n for g in POLL_GEN for n in g]), key=len, reverse=True)
UP = {}
for s_ in UPCOMING.get("sets", []):
    for n in s_.get("pokemon", []):
        UP.setdefault(n.lower(), []).append(s_)


def species(d):
    pk = " " + ((d.get("match") or [""])[0] or d.get("id", "").replace("-", " ")).lower().replace("'", "") + " "
    for n in POLL_NAMES:
        if (" " + n + " ") in pk:
            return n
    w = [x for x in pk.split() if x not in ("dark", "light", "shining", "s", "team", "rockets", "blaines", "brocks", "mistys", "erikas", "sabrinas", "giovannis", "lt", "surges", "kogas", "holo", "ex", "gx", "v", "vmax", "vstar")]
    return w[-1] if w else pk.strip()


VOL = {}


def poll_score(sp):   # 1.0 = Pokémon of the Year; top 30 overall 1.0 to 0.6; a generation's top 10 0.55 to 0.3
    if sp in POLL_ALL:
        return 1.0 - 0.4 * POLL_ALL.index(sp) / 29.0
    for g in POLL_GEN:
        if sp in g:
            return 0.55 - 0.025 * g.index(sp)
    return 0.0


def popularity_of(d):
    sp = species(d); vols = sorted(VOL.values()); v = VOL.get(sp, 0)
    vp = (sum(1 for x in vols if x < v) / len(vols)) if vols else 0
    sc = 0.6 * poll_score(sp) + 0.4 * vp
    return sp, sc, vp


def ten_over_nine(pop, modern):   # same table as the app's market rule (market.js tenOver9)
    if modern: return 4.4
    if pop is None: return 7.8
    return 7 if pop < 10 else 10.4 if pop < 20 else 12.3 if pop < 50 else 8.2 if pop < 100 else 5.6 if pop < 250 else 5.1


STEP8 = {"old": .52, "grail": .46, "modern": .43}   # PSA 8 as a share of PSA 9 (market.js STEP_V / STEP_G / STEP_M)


def gap_of(c):   # how far the PSA 10 sits from what the step table expects, given its PSA 9 (and PSA 8)
    d = c["d"]; modern = year_of(d) >= 2008
    exp10 = c["p9"] * ten_over_nine(c["pop10"], modern)
    g = exp10 / c["last"] if c["last"] else 1.0   # > 1: the PSA 10 is cheaper than the table expects
    if c.get("p8"):
        k = "modern" if modern else ("grail" if c["p9"] >= 5000 else "old")
        g98 = (c["p8"] / STEP8[k]) / c["p9"]   # > 1: the PSA 9 is cheap against its PSA 8
        g = 0.75 * g + 0.25 * g98
    return g, exp10


def s5(x, cuts):   # 0..1-ish value to stars using cut points for 5,4,3,2
    for n, cut in zip((5, 4, 3, 2), cuts):
        if x >= cut:
            return n
    return 1


def criteria(c):
    d = c["d"]
    sp, psc, vp = popularity_of(d)
    g, exp10 = gap_of(c)
    up = UP.get(sp, [])
    pp_ = c["pop_pct"]
    _p = [p for _, p in sales_of(d, "PSA 10", 365)]
    cv_ = (st.pstdev(_p) / st.mean(_p)) if len(_p) >= 2 and st.mean(_p) else 0.5
    r = dict(
        popularity=dict(stars=s5(psc, (.75, .55, .35, .15)), note=("%s: %s; its cards sell more than %d%% of Pokémon in our database" % (sp.title(), ("#%d in the Pokémon of the Year poll" % (POLL_ALL.index(sp) + 1)) if sp in POLL_ALL else ("a top-10 pick of its generation in the Pokémon of the Year poll" if poll_score(sp) else "not in the poll's top lists"), round(vp * 100)))),
        priceGap=dict(stars=s5(g, (1.35, 1.1, 0.9, 0.7)), note="Step table expects a PSA 10 near %s from its PSA 9; it sells for %s (%s)" % (money(exp10), money(c["last"]), "cheaper than the table" if g > 1.05 else "in line with the table" if g >= 0.9 else "dearer than the table")),
        newSets=dict(stars=5 if up else 1, note=("Featured in: " + "; ".join("%s (%s)" % (u["name"], u["date"]) for u in up)) if up else "Not in any set announced for the next two months"),
        population=dict(stars=(None if pp_ is None else 5 if pp_ >= 90 else 4 if pp_ >= 70 else 3 if pp_ >= 40 else 2 if pp_ >= 15 else 1), note=("PSA 10 population %d, scarcer than %d%% of %s-era cards" % (c["pop10"], round(pp_), c["era"])) if pp_ is not None else "No PSA 10 population on file yet"),
        salesPerWeek=dict(stars=s5(c["perweek"], (0.5, 0.3, 0.15, 0.08)), note="%.2f PSA 10 sales a week over the last 6 months (we keep the 16 newest sales per grade)" % c["perweek"]),
        risk=dict(stars=(5 if cv_ <= .12 else 4 if cv_ <= .2 else 3 if cv_ <= .3 else 2 if cv_ <= .45 else 1), note="Price swings: PSA 10 sales vary about %d%% around their average over 12 months (fewer stars = bumpier)" % round(cv_ * 100)),
        setTier=dict(stars=tier_stars(d), note={5: "Gold Star", 4: "Vintage (to 2003)", 3: "Mid era (2003 to 2016)", 2: "Modern (2017 on)"}[tier_stars(d)]))
    ov = sum(WEIGHTS[k] * (r[k]["stars"] or 1) for k in WEIGHTS)
    return r, ov, g, exp10


def trend_of(c):   # owner, 9 Dec 2026: full trend analysis and buying opportunities
    d = c["d"]; t10 = sales_of(d, "PSA 10", 365)
    pts = [p for _, p in t10]
    def med(lo, hi):
        v = [p for dd, p in t10 if lo <= (TODAY - dd).days < hi]
        return st.median(v) if v else None
    m3, m36, m612 = med(0, 91), med(91, 182), med(182, 366)
    lo_, hi_ = min(pts), max(pts)
    pos = (c["last"] - lo_) / (hi_ - lo_) if hi_ > lo_ else 0.5
    ch = lambda a, b: (a / b - 1) if (a and b) else None
    c3, c6 = ch(m3, m36), ch(m3, m612)
    n_recent = len([1 for dd, _ in t10 if (TODAY - dd).days <= 91]); n_prev = len([1 for dd, _ in t10 if 91 < (TODAY - dd).days <= 182])
    capped = len(sales_of(d, "PSA 10", 100000)) >= 16 and n_prev == 0   # 16 newest kept per grade (Miner rule): older months look empty
    direction = "rising" if (c3 or 0) > 0.08 else "falling" if (c3 or 0) < -0.08 else "steady"
    pts_out = [dict(d=dd.isoformat(), v=round(p)) for dd, p in sorted(t10)]
    words = ["Over the last 3 months the PSA 10 has been %s%s." % (direction, (" (%+d%% against the 3 months before)" % round(c3 * 100)) if c3 is not None else "")]
    if c6 is not None: words.append("Against 6 to 12 months ago it is %+d%%." % round(c6 * 100))
    words.append("Its 12-month range is %s to %s; today's price (%s) sits %d%% of the way up that range." % (money(lo_), money(hi_), money(c["last"]), round(pos * 100)))
    words.append("Sales pace: %d PSA 10 sales in the last 3 months against %d in the 3 months before." % (n_recent, n_prev))
    return dict(direction=direction, m3=m3 and round(m3), m36=m36 and round(m36), m612=m612 and round(m612), low=round(lo_), high=round(hi_), pos=round(pos, 2),
                change3=c3 and round(c3, 3), change6=c6 and round(c6, 3), recentSales=n_recent, prevSales=n_prev, capped=capped, points=pts_out, text=words)


def _keeper(c):
    """Rare (scarcity 4+), a popular Pokémon (4+) and a good set (vintage, 4+): a month's drop doesn't count against it (owner, 16 Dec 2026 17:39)."""
    r = criteria(c)[0]
    return (r["setTier"]["stars"] or 0) >= 4 and (r["popularity"]["stars"] or 0) >= 4 and ((r["population"]["stars"] or 0) >= 4 or (r["popularity"]["stars"] or 0) >= 5)   # rare, or one of the most-wanted Pokémon


def buy_of(c, tr, g, exp10):
    sig = [
        ("Below its 6-month average", c["last"] < c["avg"] * 0.97),
        ("Cheaper than the step table expects", g > 1.05),
        ("In the lower third of its 12-month range", tr["pos"] <= 0.34),
        ("Demand steady or rising", tr["recentSales"] >= tr["prevSales"] or tr.get("capped")),   # capped: we keep only the 16 newest PSA 10 sales, so a card that filled them in 3 months is busy, not "up from 0"
        ("Price not falling" if not _keeper(c) else "Rare, popular, good set: a dip is a chance", (tr["direction"] != "falling" and (month_change(c["d"]) is None or MARKET30 is None or month_change(c["d"]) >= MARKET30["change"] - 0.05)) or _keeper(c)),   # owner, 16 Dec 2026 17:39: a bigger drop is fine if the card is rare, a popular Pokémon and from a good set   # 16 Dec 2026 17:29 (owner: "the last month, there was a huge drop in most of the cards"): also not falling faster than the whole market last month
        ("Scarce PSA 10", (c["pop_pct"] or 0) >= 70)]
    n = sum(1 for _, ok in sig if ok)
    verdict = "Strong buying opportunity" if n >= 5 else "Buying opportunity" if n == 4 else "Fair price" if n >= 2 else "Wait for a better price"
    fair_lo = min(exp10, c["avg"]); fair_hi = max(exp10, c["avg"])
    return dict(verdict=verdict, signals=[dict(label=l, ok=bool(ok)) for l, ok in sig], score=n,
                fair=dict(lo=round(fair_lo), hi=round(fair_hi)), price=round(c["last"]),
                text=["%d of 6 buying signals are on." % n, "A fair PSA 10 price on our data is about %s to %s (the step table from its PSA 9, and its 6-month average). Today it is %s." % (money(fair_lo), money(fair_hi), money(c["last"])), "A read of past sales, not a forecast and not financial advice."])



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
    # twin files (16 Dec 2026): a card saved twice, as "<set>-1st-edition-..." and "<set>-...", with (nearly) the same PSA 10 sales
    # (e.g. VS Series, which was only printed as 1st Edition). Keep the 1st Edition file, skip its copy.
    _p10 = lambda fn: [(x.get("d"), x.get("usd")) for x in (json.load(open(fn)).get("sales") or []) if x.get("g") == "PSA 10"]
    TWINS = set()
    for f1 in glob.glob(os.path.join(ROOT, "db", "cards", "*-1st-edition-*.json")):
        f0 = f1.replace("-1st-edition-", "-")
        if os.path.exists(f0):
            try:
                a1 = _p10(f1)
                a0 = _p10(f0)
                if a1 and a0 and len(set(a1) & set(a0)) >= 0.8 * min(len(a1), len(a0)): TWINS.add(os.path.basename(f0)[:-5])   # 8 in 10 of the same sales
            except Exception: pass
    for f in glob.glob(os.path.join(ROOT, "db", "cards", "*.json")):
        if os.path.basename(f)[:-5] in SKIP or os.path.basename(f)[:-5] in TWINS: continue
        try:
            d = json.load(open(f))
        except Exception:
            continue
        scanned += 1
        _n12 = sum(1 for x in d.get("sales") or [] if day(x.get("d") or "") and 0 <= (TODAY - day(x["d"])).days <= 365)
        _p10 = [p_ for _, p_ in sales_of(d, "PSA 10", 365)]
        ALL_SP.append((species(d), _n12))
        ALL.append(dict(pk=((d.get("match") or [""])[0] or "").title(), yr=(d.get("name") or "0000").split()[0], lang=d.get("lang"), holo=not d.get("nonHolo"), n12=_n12, p10=(st.median(_p10) if _p10 else None), id=d.get("id")))
        t10 = sales_of(d, "PSA 10", 365)   # owner, 9 Dec 2026: 4 PSA 10 + 2 PSA 9 sales in the last 12 months (we keep the 16 newest per grade)
        t9 = sales_of(d, "PSA 9", 365)
        if len(t10) < 4 or len(t9) < 2 or (d.get("id") in RECENT):
            thin += 1
            continue
        pdict = pop_dict(d)
        if pdict.get("PSA 10") is None:   # a PSA 10 population must be on file (the 4-sites rule went when the Miners moved to Alt only)
            unchecked += 1
            continue
        month = [p for dd, p in t10 if (TODAY - dd).days <= 30]
        last = st.mean(month) if month else t10[0][1]   # the app's market rule: last month's sales, otherwise the latest sale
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
        perweek = len([1 for dd, _ in t10 if (TODAY - dd).days <= 180]) / (180 / 7)
        era = era_of(d); nm_ = NORMS[era]
        if era == "modern":   # owner, 16 Dec 2026 17:06: "do picks of the week strictly by mid era and vintage" (no modern picks)
            continue
        pops = nm_["pops"]
        pop_pct = (100.0 * sum(1 for x in pops if x > pop10) / len(pops)) if (pops and pop10 is not None) else None   # share of same-era cards with a bigger PSA 10 population
        if False:      # owner: scarcity is half the case; population must rate 3 out of 5 or better (scarcer than 40% of its era)
            unscarce += 1
            continue
        if False:      # owner (5 Dec): never recommend a card that rates below 3 out of 5 on popularity or sales per week
            quiet += 1
            continue
        score = 0
        _t8 = sales_of(d, "PSA 8", 365)
        cands.append(dict(p8=(st.median([p for _, p in _t8[:5]]) if _t8 else None), era=era, norm=nm_, pop_pct=pop_pct, pdict=pdict, d=d, last=last, avg=avg, p9=p9, ratio=ratio, disc=disc, pop10=pop10, total12=total12, perweek=perweek, n10=len(t10), trend=trend, score=score))
    for x in ALL_SP:
        VOL[x[0]] = VOL.get(x[0], 0) + x[1]
    global MARKET30; MARKET30 = market30(cands)
    global PEERS; PEERS = cands   # for "Compared with similar cards" (owner, 16 Dec 2026 17:26)
    res = {}
    for key, label, lo, hi in TIERS:
        # owner 16 Dec 2026 17:11-17:12: ONE pick per price range (4 in all), and it must be a good investment "based on the graph or
        # based on the new sets coming out": the price chart has to say buy (4+ of the 6 buying signals: below its 6-month average,
        # cheaper than the step table, lower third of its 12-month range, demand steady or rising, price not falling, scarce PSA 10),
        # the Pokémon must be in demand (popularity 3+ stars), and a Pokémon featured in a set coming out soon counts extra.
        # Vintage first, then mid era (owner 16 Dec 17:06). If no card passes, the bar drops to 3+ signals, never lower.
        def _inv(c):
            r_, ov_, g_, e_ = criteria(c); b_ = buy_of(c, trend_of(c), g_, e_)
            pr_ = peers_of(c); f_ = pr_ and pr_["fair"]
            cheap = bool(f_) and f_["peer"] and c["last"] <= 0.9 * f_["lo"]   # CLEARLY below (10%+ under) fair value: under both its own 6-month average and what as-rare, as-popular cards of its set or Pokémon sell for (owner, 16 Dec 2026 17:34-17:36); no fair value, no pick
            steady = (r_["risk"]["stars"] or 0) >= 3   # deeper check, 16 Dec 2026 17:40: no spikes (e.g. a PSA 10 going $1,600 -> $31,800 -> $9,600 in 10 months is a bubble unwinding, not a dip)
            mc_ = month_change(c["d"]); crash = mc_ is not None and mc_ < -0.25 and not _keeper(c)
            _l6 = [p_ for _, p_ in sales_of(c["d"], "PSA 10", 120)[:6]]   # newest first
            if len(_l6) >= 5 and all(_l6[i] <= _l6[i + 1] for i in range(len(_l6) - 1)) and _l6[0] < 0.75 * _l6[-1]: crash = True   # still falling: every sale lower than the one before, 25%+ in all (owner chose Arcanine over the Vending Eevee, 16 Dec 2026 17:43)   # more than a quarter off in a month, and not rare+popular+good set: a falling knife
            fit = b_["score"] + 3 * (r_["popularity"]["stars"] or 0) + 3 * (r_["population"]["stars"] or 0) + (r_["risk"]["stars"] or 0)   # owner, 17 Dec 2026: popularity and scarcity count most (x3 each); steadiness is already a gate   # the best investment: buy signals, a Pokémon people want (x2), scarce, steady (x2)
            sp_ = supply_of(c); fit += 1 if sp_["held"] else 0   # buy also needs scarcity: 3+ stars (a PSA 10 count lower than at least 40% of its era) or tightly held (owner, 17 Dec 2026)
            return dict(buy=b_["score"] if (cheap and steady and not crash and not sp_["flood"] and not sp_["thin"] and ((r_["population"]["stars"] or 0) >= 3 or sp_["held"])) else 0, sup=sp_, pop=r_["popularity"]["stars"], new=r_["newSets"]["stars"] >= 5, ov=ov_, fit=fit, disc=(1 - c["last"] / f_["lo"]) if f_ else 0)
        band = [c for c in cands if lo <= c["last"] < hi and sales_of(c["d"], "PSA 10", 30)]   # a PSA 10 sale in the last 30 days, so the price is current (owner, 16 Dec 2026 17:29: "show when's the last sale ... it does matter")
        for c in band: c["_inv"] = _inv(c)
        rows = []
        for need in (4,):   # no fallback: an empty price range is better than a so-so pick (16 Dec 2026)
            ok = [c for c in band if c["_inv"]["buy"] >= need and c["_inv"]["pop"] >= 4]   # 17 Dec 2026 (owner's Nostalgix video): blue chips only, a Pokémon people really want (4+ stars); obscure cards are a shot in the dark
            if ok:
                rows = sorted(ok, key=lambda c: (c["era"] != "vintage", -(c["_inv"]["fit"] + (1 if c["_inv"]["new"] else 0)), -c["_inv"]["disc"]))[:1]   # 16 Dec 2026 17:41 (owner: "the best pick you can select")
                break
        res[key] = dict(label=label, picks=[pick(c, i == 0) for i, c in enumerate(rows)])
    for t_ in res.values():
        for q in t_["picks"]:
            q["fivestar"] = q["overall"]["stars"] >= 5
    return dict(v=2, updated=TODAY.isoformat(), issue=((TODAY - datetime.date(2026, 12, 4)).days // 7) + 1, scanned=scanned, thin=thin, unchecked=unchecked, unscarce=unscarce, quiet=quiet, enough=scanned - thin, checked=scanned - thin - unchecked, eligible=len(cands), norms={k: {a: b for a, b in v.items() if a != "pops"} for k, v in NORMS.items()},
                note="Every card in the Code Vault database was scanned, and picks come only from our own sold prices. Data, not financial advice.", tiers=res)


MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
GOOD_LABELS = {"set", "origin", "event", "auction", "desirability", "collector note", "collector quirk"}


def short(name):
    n = name
    for pre in ("1996 ", "1997 ", "1998 ", "1999 ", "2000 ", "2001 ", "2002 ", "2003 "):
        pass
    return n.replace("Pokémon ", "", 1) if "Pokémon " in n else n


PEERS = []
MARKET30 = None


def supply_of(c):
    """17 Dec 2026 (owner: apply the Nostalgix broker video to our picks). Supply, not only price:
    flood - more copies are surfacing than before and the price is slipping (one big sale baits out the other copies,
            like Gold Stars this year: "you're the fifth gold star of the week", no FOMO): wait until they go back into hiding.
    held  - few of the PSA 10s change hands in a year: collectors are holding them ("black hole" collectors), so the real
            float is smaller than the census; a good sign when the Pokémon is wanted.
    thin  - too few sales to read (a pop 1 or 2 with no history is "a shot in the dark"): no pick.
    The Miner keeps each grade's 16 newest sales, so counts are only trusted when those sales reach back past the window."""
    d = c["d"]; t_all = sales_of(d, "PSA 10", 100000)
    if not t_all: return dict(flood=False, held=False, thin=True, n12=0, turnover=None)
    oldest = max((TODAY - dd).days for dd, _ in t_all)
    n3 = len([1 for dd, _ in t_all if (TODAY - dd).days <= 91]); n36 = len([1 for dd, _ in t_all if 91 < (TODAY - dd).days <= 182])
    n12 = len([1 for dd, _ in t_all if (TODAY - dd).days <= 365])
    m3 = [p for dd, p in t_all if (TODAY - dd).days <= 91]; m36 = [p for dd, p in t_all if 91 < (TODAY - dd).days <= 182]
    slip = (st.median(m3) / st.median(m36) - 1) if (m3 and m36) else None
    mc_ = month_change(d)
    mkt = (MARKET30 or {}).get("change") if isinstance(MARKET30, dict) else None
    sliding = mc_ is not None and mc_ < ((mkt if mkt is not None else 0) - 0.05)   # falling faster than the whole market last month
    flood = n3 >= 6 and n3 >= 2 * max(n36, 1) and (sliding or (slip is not None and slip < -0.10))   # copies surfacing fast while the price slides
    # 18 Dec 2026 deep dive: a hole in the record is not collectors holding. The Alt era sweeps read only 90 days, so many files
    # have PSA 10 sales from 2025 and from Sep 2026 on, and none in between: that made 95 cards look "tightly held" (e.g. Dark
    # Ampharos Neo 4: 13 sales in 3 months, about 10% of its PSA 10s a year, but counted as 3%). Trust the yearly count only when
    # no stretch of the past year is quieter than 3 times its own sales pace (and at least 4 months).
    d12 = sorted([TODAY - datetime.timedelta(days=365)] + [dd for dd, _ in t_all if (TODAY - dd).days <= 365] + [TODAY])
    gap12 = max((b - a).days for a, b in zip(d12, d12[1:]))
    complete = n12 > 0 and gap12 <= max(120, 3 * 365.0 / n12)
    turnover = (n12 / float(c["pop10"])) if (oldest > 365 and c.get("pop10") and complete) else None
    held = turnover is not None and turnover <= 0.05
    thin = len(t_all) < 6
    return dict(flood=bool(flood), held=bool(held), thin=thin, n12=n12, n3=n3, n36=n36, turnover=turnover and round(turnover, 3))
def month_change(d):
    """PSA 10: median of the last 30 days against days 31-180. None when either side has no sale."""
    t = sales_of(d, "PSA 10", 180)
    a_ = [p for dd, p in t if (TODAY - dd).days <= 30]; b_ = [p for dd, p in t if 30 < (TODAY - dd).days <= 180]
    return (st.median(a_) / st.median(b_) - 1) if (a_ and len(b_) >= 2) else None
def market30(cands):
    """How the whole market moved last month (owner, 16 Dec 2026 17:29: "just like the last month, there was a huge drop in most of the cards")."""
    v = [x for x in (month_change(c["d"]) for c in cands) if x is not None]
    return dict(change=round(st.median(v), 3), n=len(v), down=round(sum(1 for x in v if x < 0) / len(v), 2)) if len(v) >= 20 else None
def _kind(d):
    i = d.get("id") or ""
    return ("jp" if "japanese" in i else "en", "1st" if "1st-edition" in i else "unl")
def _set_of(d):
    import re as _re
    n = _re.sub(r"^\d{4} Pok[eé]mon ", "", d.get("name") or "")
    sp = (species(d) or "").lower(); i = n.lower().find(sp) if sp else -1
    pre = n[:i] if i > 0 else n
    pre = _re.sub(r"\b(1st Edition|Unlimited|Reverse Holo|Holo|Shining|Dark|Light|Rocket's|[A-Z][a-z]+'s)\b", "", pre)   # the set's own words only
    return " ".join(pre.split()) or " ".join(n.split()[:2])
def peers_of(c):
    """Cards most like this one: same language and edition (1st Edition only next to 1st Edition: owner, 16 Dec 2026), same era,
    priced from half to double, PSA 10 population on file. Same set first, then closest price. Our own sales only."""
    # owner, 16 Dec 2026 17:34 ("why do you compare the Web Gengar with sets like Skyridge and Aquapolis"): only fair comparisons,
    # the SAME SET first, then the SAME POKÉMON from the same era (other vintage Gengars); never a random card from another set.
    d = c["d"]; k = _kind(d); st_ = _set_of(d); sp = species(d); out = []
    for o in PEERS:
        od = o["d"]
        if od["id"] == d["id"] or _kind(od) != k or o["era"] != c["era"] or o["pop10"] is None or not (0.25 <= o["last"] / c["last"] <= 4.0): continue
        same_set, same_sp = _set_of(od) == st_, bool(sp) and species(od) == sp
        if not (same_set or same_sp): continue
        o["_why"] = "same set" if same_set else "same Pokémon"
        out.append(o)
    out.sort(key=lambda o: (o["_why"] != "same set", abs(math.log(o["last"] / c["last"]))))
    rows = [dict(name=short(o["d"]["name"]), price=round(o["last"]), pop10=o["pop10"], fan=criteria(o)[0]["popularity"]["stars"], why=o["_why"], me=False) for o in out[:5]]
    if not rows: return None
    me = dict(name=short(d["name"]), price=round(c["last"]), pop10=c["pop10"], fan=criteria(c)[0]["popularity"]["stars"], me=True)
    rows = sorted(rows + [me], key=lambda r: -r["price"])
    more = [r for r in rows if not r["me"] and r["pop10"] > (c["pop10"] or 0) and r["price"] >= c["last"] * 0.9 and (r["fan"] or 0) <= (me["fan"] or 0)]   # only cards no more popular than the pick (owner: "rare but not desirable" cuts both ways)
    more = [r for r in more if c["pop10"] and r["pop10"] >= 1.5 * c["pop10"]]
    if c["pop10"] and more:
        top = max(more, key=lambda r: r["pop10"] / float(c["pop10"]))
        line = "%s sells for as much or more, isn't more popular, and has %.1f times as many PSA 10s (%s against %s)." % (top["name"], top["pop10"] / float(c["pop10"]), "{:,}".format(top["pop10"]), "{:,}".format(c["pop10"]))
    else:
        line = "Similar cards on our data: price, PSA 10 count and how popular the Pokémon is."
    # fair value (owner, 16 Dec 2026 17:29: "if you can justify it"): its own 6-month average, and what cards just as scarce (half to
    # double its PSA 10 count) AND just as popular (popularity within 1 star) sell for. Rare but unloved cards don't count (owner: "some
    # cards are rare but not desirable").
    fan = me["fan"]; like = [r for r in rows if not r["me"] and c["pop10"] and 0.5 <= r["pop10"] / float(c["pop10"]) <= 2 and abs((r["fan"] or 0) - (fan or 0)) <= 1]
    peer = st.median([r["price"] for r in like]) if like else None
    vals = [x for x in (c["avg"], peer) if x]
    fair = dict(lo=round(min(vals)), hi=round(max(vals)), avg6=round(c["avg"]), peer=peer and round(peer), peers=[r["name"] for r in like]) if vals else None
    return dict(rows=rows, line=line, fair=fair, note="Only cards from the same set, or the same Pokémon from the same era, in the same language and edition. Our own sales. Stars: how popular the Pokémon is.")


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
    _r, _ov, _g, _exp = criteria(c); _tr = trend_of(c)
    # owner, 16 Dec 2026 17:15: a clear page with infographics and few words, like Collector of the week: why it is a good buy NOW
    # and why it could go up. Our own sales only (no outside price sites). Short lines, each one a fact from our data.
    sp_ = (species(d) or "").title()
    pdc_ = c["pdict"]; ptot_ = sum(v for k_, v in pdc_.items() if k_.startswith("PSA ") and k_[4:].replace(".", "").isdigit())
    gem_ = (ptot_ / float(c["pop10"])) if (c["pop10"] and ptot_) else None
    tiles = [dict(big=money(c["last"]), small="PSA 10 today")]
    if _tr.get("change6") is not None: tiles.append(dict(big="%+d%%" % round(_tr["change6"] * 100), small="vs 6-12 months ago"))
    if c["pop10"] is not None: tiles.append(dict(big="{:,}".format(c["pop10"]), small="PSA 10s in existence"))
    if gem_: tiles.append(dict(big="1 in %d" % max(1, round(gem_)), small="graded copies get a 10"))
    tiles.append(dict(big="%d" % _tr["recentSales"], small="PSA 10 sales, last 3 months"))
    _ls = t10[0][0] if t10 else None; _mc = month_change(d)
    if _ls: tiles.append(dict(big="%d day%s ago" % ((TODAY - _ls).days, "" if (TODAY - _ls).days == 1 else "s"), small="last PSA 10 sale (%s)" % _ls.strftime("%-d %b")))
    if _mc is not None: tiles.append(dict(big="%+d%%" % round(_mc * 100), small="last 30 days vs before"))
    up = []
    if (_tr.get("change6") or 0) >= 0.08: up.append(dict(icon="trend", head="Climbing over the year", text="PSA 10s sell %d%% higher than 6 to 12 months ago." % round(_tr["change6"] * 100)))
    if c["disc"] > 0.03: up.append(dict(icon="gap", head="Room to recover", text="Back to its 6-month average (%s) is %+d%% from today." % (money(c["avg"]), round((c["avg"] / c["last"] - 1) * 100))))
    if _tr.get("capped"): up.append(dict(icon="demand", head="Busy market", text="At least %d PSA 10 sales in the last 3 months: easy to buy and to sell." % _tr["recentSales"]))
    elif _tr["recentSales"] > _tr["prevSales"]: up.append(dict(icon="demand", head="More buyers", text="%d PSA 10 sales in the last 3 months, up from %d." % (_tr["recentSales"], _tr["prevSales"])))
    if c["pop10"] is not None and ((c["pop_pct"] or 0) >= 70 or (gem_ or 0) >= 3): up.append(dict(icon="scarce", head="Hard to find in a 10", text="Only %s PSA 10s%s." % ("{:,}".format(c["pop10"]), (", about 1 in %d graded copies" % round(gem_)) if gem_ else "")))
    if _r["newSets"]["stars"] >= 5: up.append(dict(icon="new", head="New set spotlight", text=_r["newSets"]["note"].replace("Featured in: ", "%s features in " % (sp_ or "This Pokémon")) + "."))
    if sp_ and sp_.lower() in POLL_ALL[:10]: up.append(dict(icon="fan", head="A fan favourite", text="%s is #%d in the Pokémon of the Year fan vote." % (sp_, POLL_ALL.index(sp_.lower()) + 1)))
    _sp = supply_of(c)
    if _sp["held"]: up.insert(0, dict(icon="scarce", head="Tightly held", text="Only %d of its %s PSA 10s sold in the past year: collectors are keeping theirs, so fewer copies are really for sale." % (_sp["n12"], "{:,}".format(c["pop10"]))))
    if ERA == "vintage": up.append(dict(icon="fixed", head="Fixed supply", text="A %s print: no new copies are being made." % (year_of(d) or "vintage")))
    return dict(market=MARKET30, lastSale=(t10[0][0].isoformat() if t10 else None), peers=peers_of(c), tiles=tiles, up=up[:4], trend=_tr, buy=buy_of(c, _tr, _g, _exp), headline=nm + ": a PSA 10 priced below its recent level" if disc > 0.05 else nm + ": a PSA 10 holding steady", deck="Why this card tops the list this week, with the numbers behind it.",
                thesis=th, gap=gap, traits=trait_stats(c), series=series, recent=recent, ladder=ladder, liquidity=liq, scarcity=sc, background=bg, risks=rk, watch=watch, takeaway=take)


def shop_links(d):
    """Where to buy it (owner, 16 Dec 2026 17:46: "enable the eBay links to all these cards or wherever it's selling"): an eBay search
    for PSA 10 copies, cheapest first, and the card's own Alt page (listings for sale). EPN affiliate tag to add once eBay approves us."""
    import urllib.parse as up
    nm = re.sub(r"^\d{4} Pok[eé]mon ", "", d.get("name") or "")
    nm = re.sub(r"\((PSA: )?[^)]*\)", "", nm)
    unl = "Unlimited" in nm
    nm = re.sub(r"/\d+", "", nm).replace("#", "")
    nm = re.sub(r"\b(Holo|Unlimited|Series)\b", "", nm)
    q = " ".join(nm.split()) + " PSA 10" + (" -1st" if unl else "")   # people rarely write "Unlimited": exclude 1st Edition instead
    out = [dict(label="Find it on eBay", url="https://www.ebay.com/sch/i.html?" + up.urlencode({"_nkw": q, "_sop": "15", "LH_BIN": "1"}))]
    alt = next((x for x in (d.get("sources") or []) if isinstance(x, str) and "alt.xyz/itm/" in x), None)
    if alt: out.append(dict(label="See it on Alt", url=alt.replace("/sold", "")))
    return out


def overall_of(c):
    r, ov, g, exp10 = criteria(c)
    return r["priceGap"]["stars"], ov, int(ov + 0.5)


def pick(c, lead):
    d = c["d"]
    pop = c["pop10"]
    pc = stars(c["perweek"], (1.0, 0.5, 0.25, 0.1))
    pp = stars(c["total12"], (150, 75, 30, 10))
    pp_ = c["pop_pct"]
    ps = None if pp_ is None else (5 if pp_ >= 90 else 4 if pp_ >= 70 else 3 if pp_ >= 40 else 2 if pp_ >= 15 else 1)
    r_, overall, _g, _exp = criteria(c); overall_stars = int(overall + 0.5); vs = r_["priceGap"]["stars"]
    why = []
    if c["disc"] > 0.01:
        why.append("The latest PSA 10 sales (about %s) are %d%% under its %s average over the past 6 months (%s)." % (money(c["last"]), round(c["disc"] * 100), "6-month", money(c["avg"])))
    else:
        why.append("The latest PSA 10 sales are holding around %s, in line with its 6-month average (%s)." % (money(c["last"]), money(c["avg"])))
    why.append("A PSA 10 costs about %.1f times a PSA 9 (%s) here. The typical gap in our database is about %.1f times, so the step up to a 10 is %s." % (c["ratio"], money(c["p9"]), c["norm"]["ten_nine"], "smaller than usual for %s cards" % c["era"] if c["ratio"] < c["norm"]["ten_nine"] else "about usual"))
    why.append("It sells about %.1f times a week at PSA 10 (%d sales in 6 months)." % (c["perweek"], c["n10"]))
    if pop is not None:
        why.append("PSA 10 population on file: %d." % pop)
    return dict(id=d["id"], name=d["name"], lang=d.get("lang"), lead=lead, overall=dict(stars=overall_stars, score=round(overall, 2), value=vs, note="20% Pokémon popularity, 20% price gap against the step table, 15% population, 15% set tier, 10% new sets coming up, 10% sales per week, 10% steady prices"),
                price=round(c["last"]), avg6=round(c["avg"]), psa9=round(c["p9"]), ratio=round(c["ratio"], 1), discount=round(c["disc"], 3),
                ratings=r_,
                photo=PHOTOS.get(d["id"]), why=why, article=article(c), shop=shop_links(d))


if __name__ == "__main__":
    out = build()
    p = os.path.join(ROOT, "db", "picks.json")
    json.dump(out, open(p, "w"), indent=1, ensure_ascii=False)
    for k, t in out["tiers"].items():
        print(k, t["label"], [x["name"][:44] + " | " + str(x["overall"]["score"]) + " " + "".join(str(x["ratings"][q]["stars"]) for q in WEIGHTS) + " " + x["article"]["buy"]["verdict"] for x in t["picks"]])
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
