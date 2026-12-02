#!/usr/bin/env python3
"""Builds the beta's sample profiles in social/ from the slab scans in slabs.json.

The shapes match the tables the live version will have (Supabase):
  profiles: code (Code Name), display, bio, kind ("collector" | "creator"), visibility ("public" | "crew" | "private"), color
  slabs:    the same fields as slabs.json, plus story {title, text} written by the owner
  crew:     who is in whose Codebase (social/me.json for the beta)

Every sample profile is fictional and marked sample: true. Run: python3 tools/make_social.py
"""
import json, os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "social")
SLABS = {s["id"]: s for s in json.load(open(os.path.join(ROOT, "slabs.json"), encoding="utf-8"))}


def slab(sid, story_title, story):
    s = json.loads(json.dumps(SLABS[sid]))
    s.pop("grail", None)
    s["story"] = {"title": story_title, "text": story}
    return s


PROFILES = [
    {"code": "vintagevault", "dm": "everyone", "display": "The Vintage Vault", "kind": "creator", "visibility": "public", "color": "#e80012",
     "bio": "Wizards-era grails and the stories behind them. Sample creator for the Code Red beta.",
     "followers": 18400,
     "slabs": [
         slab("pikachu-illustrator", "The one that started it all",
              "Only a handful of these were ever given out, to winners of an illustration contest in a Japanese comic magazine. "
              "I spent three years tracking this copy down, and the day it arrived I didn't sleep. Hold it up to the light: "
              "the holo still catches like it did in 1998."),
         slab("no3-trainer", "Third place, first love",
              "A No. 3 Trainer from a Japanese Secret Super Battle. People chase the No. 1, but third place has its own "
              "kind of glory. The Mewtwo silhouette on the back is my favourite piece of design in the hobby."),
         slab("kangaskhan-trophy", "Parent and child",
              "This one was handed out at a family tournament where a parent and a child played as a team. "
              "I bought it from a collector who had kept it since the event. Every time I hold it I think about that pairing."),
     ]},
    {"code": "holohunter", "dm": "crew", "display": "Holo Hunter", "kind": "creator", "visibility": "public", "color": "#111111",
     "bio": "Test prints, errors and weird foils. If it shouldn't exist, I want it. Sample creator for the Code Red beta.",
     "followers": 9200,
     "slabs": [
         slab("disco-charizard", "The Disco Charizard",
              "A test print with an experimental 'disco' holofoil that never made it into a released set. "
              "Look at how the whole card shimmers, not just the art box. That's the giveaway."),
         slab("dark-charizard", "Spectratech",
              "Team Rocket test print on UV-coated Spectratech foil. Under a black light it glows like nothing else in my case."),
         slab("typhlosion", "Black dot, big deal",
              "A 1st Edition Typhlosion with the famous black dot print error. Tiny flaw, huge story: "
              "the dot was fixed early in the print run, so only a small number escaped."),
     ]},
    {"code": "mintmaven", "dm": "allow", "display": "Mint Maven", "kind": "creator", "visibility": "public", "color": "#e80012",
     "bio": "Japanese promos and gem mint modern. Sample creator for the Code Red beta.",
     "followers": 6100,
     "slabs": [
         slab("rayquaza-ex", "Sky high",
              "A Japanese full art Rayquaza EX promo in gem mint. Promos like this were never in packs, so every copy "
              "has a history. Mine came from a trade at my first big show."),
         slab("ecard-charizard", "e-Card era",
              "The e-Card era is underrated and this Charizard promo is why. The texture on the card surface is something photos never show."),
     ]},
    {"code": "rocketrae", "dm": "crew", "display": "Rae", "kind": "collector", "visibility": "public", "color": "#e80012",
     "bio": "Team Rocket everything. Sample collector for the Codebase beta.",
     "slabs": [
         slab("dark-charizard", "My Rocket grail", "Pulled together over two years of trades. My favourite slab to show friends."),
         slab("disco-blastoise", "Shell shock", "The Disco Blastoise was a lucky auction win at 3 a.m."),
     ]},
    {"code": "gymleaderkai", "dm": "crew", "display": "Kai", "kind": "collector", "visibility": "private", "color": "#111111",
     "bio": "Vintage holos, slowly. Sample collector, private vault.",
     "slabs": [
         slab("venusaur-8bit", "Pixel perfect", "The 8-bit test print. Everyone asks what it is, which is the best part."),
         slab("typhlosion", "Neo forever", "Neo Genesis was my first booster box as a kid."),
     ]},
    {"code": "shinyjun", "dm": "nobody", "display": "Jun", "kind": "collector", "visibility": "private", "color": "#111111",
     "bio": "Private vault. Sample collector.",
     "slabs": [slab("rayquaza-ex", "Quiet grail", "Not for showing off, just for me.")]},
]

ME = {"crew": ["rocketrae", "gymleaderkai"], "requests": ["shinyjun"], "following": ["vintagevault"], "bases": ["test-print-society"]}

# Bases: clubs around a theme. Public bases anyone can join with +; private bases need their key.
# Beta: sample keys are in this file; the live version checks keys on the server so they stay secret.
BASES = [
    {"id": "test-print-society", "name": "Test Print Society", "about": "Disco, Spectratech, 8-bit and every print that was never meant to leave the factory.",
     "visibility": "public", "color": "#e80012", "icon": "TP", "tags": ["testprints", "vintage"], "members": ["holohunter", "rocketrae", "gymleaderkai", "vintagevault"]},
    {"id": "jp-promo-hunters", "name": "JP Promo Hunters", "about": "Japanese promos, trophy cards and CoroCoro exclusives.",
     "visibility": "public", "color": "#111111", "icon": "JP", "tags": ["japanese", "promos"], "members": ["mintmaven", "vintagevault"]},
    {"id": "wotc-vault", "name": "WOTC Vault", "about": "1999 to 2003. Base Set to Skyridge, holos only.",
     "visibility": "public", "color": "#e80012", "icon": "W", "tags": ["vintage", "charizard", "blastoise"], "members": ["vintagevault", "rocketrae"]},
    {"id": "alt-art-club", "name": "Alt Art Club", "about": "Modern alt arts and illustration rares, Sword & Shield to today.",
     "visibility": "public", "color": "#111111", "icon": "AA", "tags": ["modern", "umbreon", "gengar", "rayquaza", "eevee"], "members": ["mintmaven", "holohunter", "gymleaderkai"]},
    {"id": "gold-star-grails", "name": "Gold Star Grails", "about": "Gold Stars, Shinings and Crystals. The rarest shinies of the EX era.",
     "visibility": "public", "color": "#e80012", "icon": "★", "tags": ["goldstar", "rayquaza", "umbreon", "vintage"], "members": ["vintagevault", "holohunter"]},
    {"id": "char-chamber", "name": "Char Chamber", "about": "Every Charizard, every era, every grade. Raw cards welcome.",
     "visibility": "public", "color": "#111111", "icon": "CZ", "tags": ["charizard", "raw", "vintage", "modern"], "members": ["rocketrae", "mintmaven", "gymleaderkai", "vintagevault"]},
    {"id": "sealed-and-slabs", "name": "Sealed & Slabs", "about": "Booster boxes, ETBs and the slabs that came out of them.",
     "visibility": "public", "color": "#e80012", "icon": "SS", "tags": ["sealed", "promos", "pikachu", "mew", "mewtwo", "lugia"], "members": ["holohunter", "rocketrae"]},
    {"id": "disco-club", "name": "Disco Club", "about": "Invite only. Disco holo test print owners.", "visibility": "private",
     "key": "DISCO-7Q2X", "color": "#111111", "icon": "DC", "members": ["holohunter", "gymleaderkai"]},
    {"id": "sg-slab-night", "name": "SG Slab Night", "about": "Singapore collectors who meet up to trade and show slabs.", "visibility": "private",
     "key": "SGSLAB-2026", "color": "#e80012", "icon": "SG", "members": ["rocketrae", "gymleaderkai", "mintmaven"]},
]



# sample chat in each base (beta: the live version is real-time, with notifications to members)
CHATS = {
    "test-print-society": [
        {"from": "holohunter", "text": "Anyone see the Disco Blastoise that sold at Heritage last week?", "at": "2026-12-02T09:12:00Z"},
        {"from": "rocketrae", "text": "Yes! $4,250. Wild for a 5.5", "at": "2026-12-02T09:20:00Z"},
        {"from": "vintagevault", "text": "The Spectratech ones are moving too. Pop is tiny.", "at": "2026-12-02T14:03:00Z"},
        {"from": "gymleaderkai", "text": "Bringing my 8-bit Venusaur to the meet on Saturday if anyone wants to see it in hand", "at": "2026-12-02T18:40:00Z"},
    ],
    "jp-promo-hunters": [
        {"from": "mintmaven", "text": "CoroCoro promos are heating up again", "at": "2026-12-01T11:00:00Z"},
        {"from": "vintagevault", "text": "Trophy cards first, then promos. Always.", "at": "2026-12-01T12:30:00Z"},
    ],
    "wotc-vault": [{"from": "rocketrae", "text": "Base Set shadowless holos are the play right now", "at": "2026-11-30T08:00:00Z"}],
    "disco-club": [
        {"from": "holohunter", "text": "Welcome to Disco Club. Keep the key between us", "at": "2026-12-01T20:00:00Z"},
        {"from": "gymleaderkai", "text": "Photos of the 8-bit under a lamp coming tonight", "at": "2026-12-02T21:15:00Z"},
    ],
    "sg-slab-night": [
        {"from": "rocketrae", "text": "Next slab night: Saturday 7pm, usual spot", "at": "2026-12-02T10:00:00Z"},
        {"from": "mintmaven", "text": "I'm in. Bringing trade bait", "at": "2026-12-02T10:15:00Z"},
    ],
}
for b in BASES:
    b["chat"] = CHATS.get(b["id"], [])


def value_of(s):
    i = s.get("info") or {}
    me = f"{i.get('grader', '')} {i.get('grade', '')}".strip().lower()
    same = sorted([x for x in i.get("sales", []) if "·" not in str(x.get("g")) and str(x.get("g")).strip().lower() == me],
                  key=lambda x: str(x.get("d")), reverse=True)[:5]
    return round(sum(x["usd"] for x in same) / len(same)) if same else 0


def main():
    os.makedirs(OUT, exist_ok=True)
    index = []
    for p in PROFILES:
        p = dict(p, sample=True, display=p["code"])   # the Code Name is the name everywhere
        with open(os.path.join(OUT, p["code"] + ".json"), "w", encoding="utf-8") as f:
            json.dump(p, f, ensure_ascii=False, separators=(",", ":"))
        index.append({"code": p["code"], "display": p["display"], "kind": p["kind"], "visibility": p["visibility"],
                      "color": p["color"], "bio": p["bio"], "dm": p.get("dm", "allow"), "followers": p.get("followers", 0), "sample": True,
                      "slabs": len(p["slabs"]), "value": sum(value_of(s) for s in p["slabs"]),
                      "cover": p["slabs"][0]["front"] if p["slabs"] else "", "thumbs": [x["front"] for x in p["slabs"][:3]]})
    with open(os.path.join(OUT, "index.json"), "w", encoding="utf-8") as f:
        json.dump({"profiles": index}, f, ensure_ascii=False, indent=1)
    with open(os.path.join(OUT, "me.json"), "w", encoding="utf-8") as f:
        json.dump(ME, f, ensure_ascii=False, indent=1)
    with open(os.path.join(OUT, "bases.json"), "w", encoding="utf-8") as f:
        json.dump({"bases": BASES}, f, ensure_ascii=False, indent=1)
    print(f"{len(index)} sample profiles and {len(BASES)} bases written to social/")


if __name__ == "__main__":
    main()
