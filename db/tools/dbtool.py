#!/usr/bin/env python3
"""Code Vault comps database tool.

The database is plain JSON in this repo, served by GitHub Pages, so the app can look a card up in well under a second.

  db/cards/<id>.json   one file per card (every grade's sales together)
  db/index.json        small lookup table the app loads once: id, name, match words, certs, grades on file
  db/watch.json        the builder's to-do list (queue) plus the history of what was added and why

Commands (run from the repo root):
  python3 db/tools/dbtool.py upsert [--replace] card.json [...]   (--replace: the file's sales are the whole list; use it to remove or correct a sale)
  python3 db/tools/dbtool.py upsert card.json [more.json ...]   merge card files into the database, then rebuild the index
  python3 db/tools/dbtool.py index                              rebuild db/index.json from db/cards
  python3 db/tools/dbtool.py validate                           check every card file; exits 1 on errors
  python3 db/tools/dbtool.py find "label text" [--cert N]       show which card the app would match (for testing)
  python3 db/tools/dbtool.py stale [N] [--days D]               list the N cards checked longest ago (default 20, older than 14 days)
  python3 db/tools/dbtool.py queue-add "card name" --why WHY [--cat CATEGORY]
  python3 db/tools/dbtool.py queue-next [N]                     show the next N queued cards (default 40)
  python3 db/tools/dbtool.py queue-done "card name" [--id CARD_ID] [--result added|no-sales|skipped]
  python3 db/tools/dbtool.py has "card name"                    is a card with this name already in the database or queue?
  python3 db/tools/dbtool.py sets-next [N]                      the next N sets to sweep (default 1), oldest first
  python3 db/tools/dbtool.py sets-done "Set Name" [--cards N]   mark a set swept
  python3 db/tools/dbtool.py gaps [N]                           cards not yet searched on all five sites (own scans and vault first)
  python3 db/tools/dbtool.py grades "card-id"                   every grade of a card: sales on file, or searched with none found
  python3 db/tools/dbtool.py list                               rebuild db/CARDS.md, the readable list of every card and grade
  python3 db/tools/dbtool.py check [--save]                     sanity checks on every card: outlier sales and grades selling above higher grades
  python3 db/tools/dbtool.py refresh-plan                       tonight's freshness work: hot cards to re-check and swept sets due for a newest-sales pass
  python3 db/tools/dbtool.py sets-refreshed "Set Name"          mark a swept set's newest-sales pass done today

Card file schema (db/cards/<id>.json):
  id        lowercase-hyphen id, e.g. "lugia-pop-series-5-holo-2"
  name      clean card name, e.g. "2007 Pokémon POP Series 5 Lugia #2 Holo"
  game      "pokemon" | "one-piece" | "sports" | ...
  match     words/phrases that must ALL appear on the grading label, e.g. ["LUGIA", "HOLO", "POP SERIES 5"]
  not       words/phrases that must NOT appear (to keep versions apart), e.g. ["1ST EDITION"]
  certs     {"125578969": "PSA 7"}  known cert numbers of this card
  sales     [{d: "YYYY-MM-DD", g: "PSA 7", usd: 710, v: "eBay (auction)", url?: "..."}]   real completed sales only
            a sale of a different version or sister card gets a "<Version> · " prefix on g, so it never counts as this card
  pop       [["PSA 10", 3], ...]   optional population
  live      [{type, g, usd, bids?, ends?, site, url}]   optional, same card only; liveAsOf with it
  story     [["2007", "text"]]   optional
  note      optional short note shown in the app
  noSales   ["PSA 2", "CGC 6", ...]  grades that were searched (3-year eBay, Alt, Goldin, Heritage) with no sale found,
            so every grade is accounted for: either it has sales or it is listed here
  sources   ["Alt", "eBay (3-year)", "Goldin", ...]  where sales were found
  searched  ["Alt", "eBay", "Goldin", "Heritage", "Fanatics"]  every site this card was searched on (found a sale or not).
            A card is only complete when all five are here; `gaps` lists the ones that aren't.
  asOf      "YYYY-MM-DD" date of the last full check
  lang      "en" | "jp" | ... card language (default "en")
  nonHolo   true for a non-holo card (commons, uncommons, non-holo rares, 1st Edition included). English non-holo cards
            are left out for now, like cards with no sale of $50 or more, unless the owner scanned one.
  flags     set by the sanity checks: problems for the Miner to review (e.g. "PSA 1 sells above PSA 5")
            a sale marked x:"outlier" (4x above or below its grade's usual price) is kept on file but never counts in the app
  why       why it was added: "scan" | "vault" | "test-print" | "obscure" | "other-grades" | "trending" | "grail" | "auction"
"""
import json, os, re, sys, datetime, glob

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DB = os.path.join(ROOT, "db")
CARDS = os.path.join(DB, "cards")
INDEX = os.path.join(DB, "index.json")
WATCH = os.path.join(DB, "watch.json")
TODAY = datetime.date.today().isoformat()
MIN_USD_MODERN = 20   # owner, 7 Dec 2026: cards from 2017 (Sun & Moon) onward are kept from $20, because modern cards sell cheaper
MIN_USD = 50   # common cards are left out for now: a card is only kept if at least one of its sales (any grade) is $50 or more; the owner's own scans are always kept


def load(p, default=None):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default


def save(p, obj, compact=False):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        if compact:
            json.dump(obj, f, ensure_ascii=False, separators=(",", ":"))
        else:
            json.dump(obj, f, ensure_ascii=False, indent=1)
        f.write("\n")


def slug(s):
    s = s.lower().replace("é", "e")
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s[:80]


def norm(t):
    """Label text as the app sees it: upper case, punctuation to spaces, single spaces."""
    return " " + re.sub(r"\s+", " ", re.sub(r"[^A-Z0-9#/.]+", " ", str(t).upper())).strip() + " "


def has_phrase(text, phrase):
    return norm(phrase).strip() and (" " + norm(phrase).strip() + " ") in text


GRADE_RE = re.compile(r"^(?:.+ · )?(PSA|CGC|BGS|SGC|TAG|ACE|BECKETT|RAW|UNGRADED)\b", re.I)


FOIL_KEYS = ["classic", "cosmos", "cracked_ice", "rainbow_sheen", "galaxy", "reverse_sheen", "fireworks", "crosshatch", "etched", "rainbow_rare", "gold", "swirl", "sparkle", "disco", "spectratech", "confetti", "tinsel", "sheen", "water_web", "line", "mirage"]


def check_card(c):
    errs = []
    for k in ("id", "name", "match", "sales", "asOf"):
        if k not in c:
            errs.append(f"missing {k}")
    if c.get("id") and c["id"] != slug(c["id"]):
        errs.append("id must be lowercase-hyphen")
    if not isinstance(c.get("match", []), list) or not c.get("match"):
        errs.append("match must be a non-empty list")
    for s in c.get("sales", []):
        if not re.match(r"^\d{4}-\d{2}(-\d{2})?$", str(s.get("d", ""))):
            errs.append(f"bad sale date {s.get('d')}")
        if not isinstance(s.get("usd"), (int, float)) or s["usd"] <= 0:
            errs.append(f"bad sale price {s.get('usd')}")
        if not s.get("g"):
            errs.append("sale without grade")
    fo = c.get("foil")
    if fo is not None:   # the exact card's holo, from the internet: {"pattern": key, "area": "art|reverse|whole|none", "source": url, "why": "..."}
        if not isinstance(fo, dict) or fo.get("pattern") not in FOIL_KEYS + [""] or fo.get("area", "art") not in ("art", "reverse", "whole", "none"):
            errs.append("foil must be {pattern: one of " + ", ".join(FOIL_KEYS) + ", area: art|reverse|whole|none, source, why}")
    for cert in (c.get("certs") or {}):
        if not re.match(r"^[A-Z0-9]{5,12}$", str(cert)):
            errs.append(f"bad cert {cert}")
    return errs


def merge(old, new, replace=False):
    """New check wins for everything it states; sales are unioned and de-duplicated (same date, grade and price).
    replace=True: the new file's sales list is the whole list (how a wrong sale is removed or corrected)."""
    if replace and old:
        old = dict(old); old["sales"] = []
    if not old:
        out = dict(new)
    else:
        out = dict(old)
        for k, v in new.items():
            if k in ("sales", "certs"):
                continue
            if v not in (None, "", [], {}):
                out[k] = v
        certs = dict(old.get("certs") or {})
        certs.update(new.get("certs") or {})
        out["certs"] = certs
        seen, sales = set(), []
        for s in (new.get("sales") or []) + (old.get("sales") or []):
            key = (str(s.get("d"))[:10], str(s.get("g")).upper(), round(float(s.get("usd", 0)), 2))
            if key in seen:
                continue
            seen.add(key)
            sales.append(s)
        out["sales"] = sales
    out["sales"] = sorted(out.get("sales") or [], key=lambda s: str(s.get("d")), reverse=True)[:2000]
    out.setdefault("certs", {})
    out.setdefault("not", [])
    out.setdefault("asOf", TODAY)
    return out


def gnum(g):
    m = re.search(r"(PSA|CGC|BGS|SGC|TAG)\s+(\d+(?:\.5)?)$", str(g).strip(), re.I)
    return (m.group(1).upper(), float(m.group(2))) if m else None


def median(v):
    v = sorted(v)
    n = len(v)
    return (v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2) if n else 0


def sanity(c):
    """Mark outlier sales and list problems. Changes c in place; returns the list of flags."""
    flags = []
    by = {}
    for s_ in c.get("sales", []):
        g = str(s_.get("g", ""))
        if "·" in g or (s_.get("x") and s_.get("x") != "outlier"):
            continue  # sister versions, and sales marked by hand (e.g. x:"listprice"), keep their mark and are not checked
        by.setdefault(g, []).append(s_)
    # 1. outliers: a sale 4x above or below the median of the same grade's sales within 120 days of it (4+ such sales).
    #    Prices move over time, so only nearby sales are compared. If a quarter or more of a grade's sales look like
    #    outliers, the grade has two price groups: usually two different cards mixed together, so nothing is hidden and
    #    the whole grade is flagged for review instead.
    def days(d):
        try:
            return datetime.date.fromisoformat(str(d)[:10] if len(str(d)) >= 10 else str(d)[:7] + "-15").toordinal()
        except ValueError:
            return None
    for g, ss in by.items():
        for s_ in ss:
            s_.pop("x", None)
        odd = []
        for s_ in ss:
            t = days(s_.get("d"))
            near = [float(o["usd"]) for o in ss if o is not s_ and t is not None and days(o.get("d")) is not None and abs(days(o.get("d")) - t) <= 120]
            if len(near) < 4:
                continue
            m = median(near)
            u = float(s_["usd"])
            if m > 0 and (u > 4 * m or u < m / 4):
                odd.append((s_, m))
        if odd and len(odd) >= max(2, len(ss) / 4):
            lo, hi = min(float(s_["usd"]) for s_ in ss), max(float(s_["usd"]) for s_ in ss)
            flags.append(f"{g} has two price groups (${lo:,.0f} to ${hi:,.0f}): probably two different cards or versions mixed; check and split")
        else:
            for s_, m in odd:
                s_["x"] = "outlier"
                flags.append(f"{g} sale of ${float(s_['usd']):,.0f} on {s_.get('d')} is far from the usual ${m:,.0f} (left out of the price)")
    # 2. grade inversions: a lower grade's typical price well above a higher grade's (same grader, 2+ sales each in
    #    the last 180 days, so a price boom doesn't make an old cheap sale look wrong)
    typ = {}
    cut = (datetime.date.today() - datetime.timedelta(days=180)).isoformat()
    for g, ss in by.items():
        k = gnum(g)
        ok = [float(s_["usd"]) for s_ in sorted(ss, key=lambda s_: str(s_.get("d")), reverse=True) if not s_.get("x") and str(s_.get("d")) >= cut]
        if k and len(ok) >= 2 and not re.search(r"pristine|black label", g, re.I):
            typ[k] = (g, median(ok[:5]))
    for (gr, n1), (g1, p1) in typ.items():
        for (gr2, n2), (g2, p2) in typ.items():
            if gr == gr2 and n1 < n2 and p1 > 1.5 * p2:
                flags.append(f"{g1} sells above {g2} (${p1:,.0f} vs ${p2:,.0f}): check those sales are this card and grade")
    if flags:
        c["flags"] = flags
    else:
        c.pop("flags", None)
    return flags


def unaccounted(c):
    """Grades that look like they should have sales but have neither a sale nor a noSales mark (owner, 7 Dec 2026: a card is only
    properly checked when EVERY grade is accounted for). With a pop report: every PSA grade 10..1 that has pop. Without: PSA 10 to 5."""
    have = {str(x.get("g")) for x in c.get("sales", [])}; none = set(c.get("noSales") or [])
    pops = {str(p[0]) for p in (c.get("pop") or []) if p and p[1]}
    ladder = [f"PSA {g}" for g in ("10", "9", "8", "7", "6", "5", "4", "3", "2", "1")]
    want = [g for g in ladder if g in pops] if pops else ladder[:6]
    return [g for g in want if g not in have and g not in none]

def grades_of(c):
    gs = []
    for s in c.get("sales", []):
        g = str(s.get("g", ""))
        if "·" in g:
            continue
        if g not in gs:
            gs.append(g)
    return gs


LADDER = ["PSA 10", "PSA 9", "PSA 8", "PSA 7", "PSA 6", "PSA 5", "PSA 4", "PSA 3", "PSA 2", "PSA 1",
          "CGC 10", "CGC 9.5", "CGC 9", "CGC 8.5", "CGC 8", "CGC 7", "BGS 10", "BGS 9.5", "BGS 9", "BGS 8.5", "BGS 8", "Raw"]


def grade_table(c):
    """{grade: [number of sales, newest date, newest price]} for this exact card (sister versions left out)."""
    t = {}
    for s in sorted(c.get("sales", []), key=lambda s: str(s.get("d")), reverse=True):
        g = str(s.get("g", ""))
        if "·" in g or s.get("x"):
            continue
        if g not in t:
            t[g] = [0, str(s.get("d")), s.get("usd")]
        t[g][0] += 1
    return t


def write_list():
    rows, total_sales = [], 0
    for p in sorted(glob.glob(os.path.join(CARDS, "*.json"))):
        c = load(p)
        t = grade_table(c)
        total_sales += sum(v[0] for v in t.values())
        rows.append((c, t))
    rows.sort(key=lambda r: r[0]["name"].lower())
    out = ["# Code Vault comps database", "",
           f"{len(rows)} cards, {total_sales} verified sales. Updated {TODAY}. Built from Alt, eBay (3-year), Goldin, Heritage and Fanatics.", "",
           "Each card lists every grade: sales on file (count, newest sale), or *none found* when it was searched with no sale. "
           "Grades not listed have not been searched yet.", ""]
    for c, t in rows:
        out.append(f"## {c['name']}")
        out.append(f"`{c['id']}` · checked {c.get('asOf', '?')} · {', '.join(c.get('sources', [])) or '-'}")
        for f_ in c.get("flags") or []:
            out.append(f"> ⚠️ {f_}")
        out.append("")
        order = [g for g in LADDER if g in t or g in (c.get("noSales") or [])] + sorted(g for g in t if g not in LADDER)
        for g in order:
            if g in t:
                n, d, usd = t[g]
                out.append(f"- **{g}**: {n} sale{'s' if n != 1 else ''}, newest {d} at ${usd:,.0f}")
            else:
                out.append(f"- {g}: *none found*")
        out.append("")
    with open(os.path.join(DB, "CARDS.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    return len(rows)


def build_index():
    cards = []
    for p in sorted(glob.glob(os.path.join(CARDS, "*.json"))):
        c = load(p)
        cards.append({"id": c["id"], "name": c["name"], "m": c.get("match", []), "x": c.get("not", []),
                      "c": c.get("certs", {}), "g": grades_of(c), "a": c.get("asOf", ""), "n": len(c.get("sales", [])),
                      "ns": c.get("noSales", []),
                      **({"f": {"p": c["foil"].get("pattern", ""), "a": c["foil"].get("area", "art")}} if isinstance(c.get("foil"), dict) and c["foil"].get("pattern") else {})})
    idx = {"v": 1, "updated": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "count": len(cards), "cards": cards}
    save(INDEX, idx, compact=True)
    write_list()
    return idx


def find(text, cert=""):
    """Same rules as the app: a known cert wins; otherwise every match word on the label, no 'not' word, most specific first."""
    idx = load(INDEX, {"cards": []})
    cert = re.sub(r"\D", "", cert or "")
    if cert:
        for c in idx["cards"]:
            if cert in c["c"]:
                return c, "cert"
    t = norm(text)
    best, score = None, -1
    for c in idx["cards"]:
        if all(has_phrase(t, w) for w in c["m"]) and not any(has_phrase(t, w) for w in c["x"]):
            sc = sum(len(norm(w).strip()) for w in c["m"])
            if sc > score:
                best, score = c, sc
    return best, "words" if best else None


def watch():
    w = load(WATCH, None) or {"queue": [], "done": []}
    w.setdefault("queue", [])
    w.setdefault("done", [])
    return w


def main(a):
    if not a:
        print(__doc__)
        return 0
    cmd = a[0]
    if cmd == "upsert":
        bad = 0
        replace = "--replace" in a
        for p in [x for x in a[1:] if x != "--replace"]:
            new = load(p)
            if isinstance(new, dict) and "cards" in new:
                items = new["cards"]
            elif isinstance(new, list):
                items = new
            else:
                items = [new]
            for n in items:
                n["id"] = slug(n.get("id") or n.get("name", ""))
                n.setdefault("asOf", TODAY)
                path = os.path.join(CARDS, n["id"] + ".json")
                out = merge(load(path), n, replace)
                top = max([float(x.get("usd", 0)) for x in out.get("sales", []) if "·" not in str(x.get("g", ""))] or [0])
                import re as _re
                _y = _re.match(r"\s*(\d{4})", str(out.get("name") or ""))
                _floor = MIN_USD_MODERN if (_y and int(_y.group(1)) >= 2017) else MIN_USD
                if top < _floor and out.get("why") not in ("scan", "vault", "test-print", "obscure") and not os.path.exists(path):
                    print(f"SKIPPED {n['id']}: common card, no sale of ${_floor} or more (top ${top:,.0f})")
                    continue
                if out.get("nonHolo") and out.get("lang", "en") == "en" and out.get("why") not in ("scan", "vault", "test-print", "obscure") and not os.path.exists(path):
                    print(f"SKIPPED {n['id']}: English non-holo cards are left out for now")
                    continue
                for f_ in sanity(out):
                    print(f"  CHECK {n['id']}: {f_}")
                errs = check_card(out)
                if errs:
                    bad += 1
                    print(f"NOT SAVED {n['id']}: " + "; ".join(errs))
                    continue
                save(path, out)
                print(f"saved {n['id']}: {len(out['sales'])} sales, grades {', '.join(grades_of(out)) or '-'}")
                _u = unaccounted(out)
                if _u and out.get("sales"): print(f"UNACCOUNTED {n['id']}: {', '.join(_u)} have no sale and are not in noSales. Search the Alt card page and eBay for each one and add the sales, or list the grade in noSales once searched. The card is NOT fully checked.")
        idx = build_index()
        print(f"index: {idx['count']} cards")
        return 1 if bad else 0
    if cmd == "index":
        print(f"index: {build_index()['count']} cards")
        return 0
    if cmd == "validate":
        bad = 0
        for p in sorted(glob.glob(os.path.join(CARDS, "*.json"))):
            c = load(p)
            errs = check_card(c)
            if os.path.basename(p) != c.get("id", "") + ".json":
                errs.append("file name must be <id>.json")
            if errs:
                bad += 1
                print(os.path.basename(p) + ": " + "; ".join(errs))
        idx = load(INDEX, {"cards": []})
        if len(idx["cards"]) != len(glob.glob(os.path.join(CARDS, "*.json"))):
            print("index out of date: run index")
            bad += 1
        by = {x["id"]: x for x in idx["cards"]}
        for p in sorted(glob.glob(os.path.join(CARDS, "*.json"))):
            c = load(p); x = by.get(c.get("id"))
            if x is None or x.get("n") != len(c.get("sales", [])) or x.get("a", "") != c.get("asOf", ""):
                print(os.path.basename(p) + ": db/index.json is out of date for this card (sales count or asOf differs): set asOf to today and run `dbtool.py list`. The app shows a stale copy otherwise.")
                bad += 1
        print("ok" if not bad else f"{bad} problem(s)")
        return 1 if bad else 0
    if cmd == "find":
        cert = a[a.index("--cert") + 1] if "--cert" in a else ""
        c, how = find(a[1], cert)
        print(f"{c['id']} ({how})" if c else "no match")
        return 0
    if cmd == "unaccounted":   # the FULL CHECK queue: owner's scanned/vault cards first, then by highest sale
        n = int(a[1]) if len(a) > 1 and a[1].isdigit() else 30
        rows = []
        for f in glob.glob(os.path.join(CARDS, "*.json")):
            c = json.load(open(f, encoding="utf-8")); u = unaccounted(c)
            if u and c.get("sales"):
                top = max(float(x.get("usd", 0)) for x in c["sales"])
                rows.append((0 if c.get("why") in ("scan", "vault") or c.get("certs") else 1, -top, c["id"], u))
        rows.sort()
        print(f"{len(rows)} cards have grades with no sale and no noSales mark (top ${-rows[0][1]:,.0f} first)" if rows else "every card is fully accounted for")
        for _, t, cid, u in rows[:n]: print(f"{cid}\ttop ${-t:,.0f}\tmissing: {', '.join(u)}")
        return 0
    if cmd == "gaps":
        SITES = ["Alt", "eBay", "Goldin", "Heritage", "Fanatics"]
        n = int(a[1]) if len(a) > 1 and a[1].isdigit() else 40
        rows = []
        for f in sorted(glob.glob(os.path.join(CARDS, "*.json"))):
            c = json.load(open(f, encoding="utf-8")); have = " ".join(c.get("searched", []))
            miss = [x for x in SITES if x not in have]
            if miss: rows.append((0 if c.get("why") in ("scan", "vault") else 1, c["id"], miss))
        rows.sort()
        print(f"{len(rows)} cards not yet searched on every site")
        for _, cid, miss in rows[:n]: print(f"{cid}\tmissing: {', '.join(miss)}")
        return 0
    if cmd == "stale":
        n = int(a[1]) if len(a) > 1 and a[1].isdigit() else 20
        days = int(a[a.index("--days") + 1]) if "--days" in a else 14
        cut = (datetime.date.today() - datetime.timedelta(days=days)).isoformat()
        cs = sorted((c for c in load(INDEX, {"cards": []})["cards"] if c["a"] < cut), key=lambda c: c["a"])
        for c in cs[:n]:
            print(f"{c['id']}\t{c['a']}\t{c['name']}")
        return 0
    if cmd == "queue-add":
        name = a[1]
        why = a[a.index("--why") + 1] if "--why" in a else ""
        cat = a[a.index("--cat") + 1] if "--cat" in a else "trending"
        w = watch()
        key = slug(name)
        if any(slug(q["name"]) == key for q in w["queue"]) or any(slug(d["name"]) == key for d in w["done"][-2000:]):
            print("already queued or done")
            return 0
        w["queue"].append({"name": name, "cat": cat, "why": why, "added": TODAY})
        save(WATCH, w)
        print(f"queued ({len(w['queue'])} waiting)")
        return 0
    if cmd == "queue-next":
        n = int(a[1]) if len(a) > 1 else 40
        order = {"scan": 0, "auction": 1, "trending": 2, "grail": 3}
        q = sorted(watch()["queue"], key=lambda x: (order.get(x.get("cat"), 9), x.get("added", "")))
        for x in q[:n]:
            print(f"[{x.get('cat')}] {x['name']}  ({x.get('why', '')})")
        return 0
    if cmd == "queue-done":
        name = a[1]
        cid = a[a.index("--id") + 1] if "--id" in a else ""
        res = a[a.index("--result") + 1] if "--result" in a else "added"
        w = watch()
        key = slug(name)
        hit = [q for q in w["queue"] if slug(q["name"]) == key]
        w["queue"] = [q for q in w["queue"] if slug(q["name"]) != key]
        w["done"].append({"name": name, "id": cid, "result": res, "on": TODAY, "cat": hit[0].get("cat") if hit else ""})
        w["done"] = w["done"][-3000:]
        save(WATCH, w)
        print(f"done ({len(w['queue'])} waiting)")
        return 0
    if cmd == "sets-next":
        n = int(a[1]) if len(a) > 1 else 1
        for x in [x for x in load(os.path.join(DB, "sets.json"))["sets"] if x["status"] != "done"][:n]:
            print(f"{x['set']} ({x['year']})" + (f"  · {x['note']}" if x.get("note") else ""))
        return 0
    if cmd == "sets-done":
        sp = os.path.join(DB, "sets.json")
        d = load(sp)
        hit = [x for x in d["sets"] if x["set"].lower() == a[1].lower()]
        if not hit:
            print("no such set")
            return 1
        hit[0].update({"status": "done", "on": TODAY, "cards": int(a[a.index("--cards") + 1]) if "--cards" in a else None})
        save(sp, d)
        print(f"{hit[0]['set']} swept; {sum(1 for x in d['sets'] if x['status'] != 'done')} sets to go")
        return 0
    if cmd == "grades":
        c = load(os.path.join(CARDS, a[1] + ".json"))
        if not c:
            print("no such card")
            return 1
        t = grade_table(c)
        for g in LADDER + sorted(x for x in t if x not in LADDER):
            if g in t:
                print(f"{g}\t{t[g][0]} sales, newest {t[g][1]} ${t[g][2]}")
            elif g in (c.get("noSales") or []):
                print(f"{g}\tnone found")
            elif g.startswith(("PSA", "Raw")):
                print(f"{g}\tnot searched yet")
        return 0
    if cmd == "list":   # rebuilds db/index.json (what the app reads) and db/CARDS.md
        print(f"db/index.json + db/CARDS.md: {build_index()['count']} cards")
        return 0
    if cmd == "check":
        save_it = "--save" in a
        total = 0
        for p in sorted(glob.glob(os.path.join(CARDS, "*.json"))):
            c = load(p)
            fl = sanity(c)
            total += len(fl)
            for f_ in fl:
                print(f"{c['id']}: {f_}")
            if save_it:
                save(p, c)
        if save_it:
            build_index()
        print(f"{total} thing(s) to check" if total else "all cards look consistent")
        return 0
    if cmd == "refresh-plan":
        today = datetime.date.today()
        ago = lambda n: (today - datetime.timedelta(days=n)).isoformat()
        hot, other = [], []
        for p in glob.glob(os.path.join(CARDS, "*.json")):
            c = load(p)
            own = [x for x in c.get("sales", []) if "·" not in str(x.get("g", ""))]
            recent = [x for x in own if str(x.get("d")) >= ago(30)]
            # hot: sells often (3+ sales in 30 days), or its newest sale moved 25%+ from the one before in the same grade
            moved = False
            by = {}
            for x in sorted(own, key=lambda x: str(x.get("d")), reverse=True):
                by.setdefault(x["g"], []).append(float(x["usd"]))
            for g, v in by.items():
                if len(v) >= 2 and v[1] > 0 and abs(v[0] - v[1]) / v[1] >= 0.25:
                    moved = True
            if (len(recent) >= 3 or moved) and c.get("asOf", "") < ago(2):
                hot.append((c.get("asOf", ""), c["id"], len(recent)))
        print("HOT CARDS (re-check every 2 days, newest sales only):")
        for a_, cid, n in sorted(hot):
            print(f"  {cid}\tchecked {a_}\t{n} sales in 30 days")
        sets = load(os.path.join(DB, "sets.json"))["sets"]
        due = [x for x in sets if x["status"] == "done" and x.get("refreshed", x.get("on", "")) < ago(7)]
        print("SWEPT SETS DUE A NEWEST-SALES PASS (every 7 days):")
        for x in sorted(due, key=lambda x: x.get("refreshed", x.get("on", ""))):
            print(f"  {x['set']}\tlast {x.get('refreshed', x.get('on'))}")
        if not hot and not due:
            print("  nothing due")
        return 0
    if cmd == "sets-refreshed":
        sp = os.path.join(DB, "sets.json")
        d = load(sp)
        hit = [x for x in d["sets"] if x["set"].lower() == a[1].lower()]
        if not hit:
            print("no such set")
            return 1
        hit[0]["refreshed"] = TODAY
        save(sp, d)
        print(f"{hit[0]['set']} refreshed")
        return 0
    if cmd == "has":
        key = slug(a[1])
        idx = load(INDEX, {"cards": []})
        w = watch()
        hits = [c["id"] for c in idx["cards"] if key in c["id"] or c["id"] in key]
        q = [x["name"] for x in w["queue"] if slug(x["name"]) == key]
        print("in database: " + (", ".join(hits) or "no") + " | queued: " + ("yes" if q else "no"))
        return 0
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
