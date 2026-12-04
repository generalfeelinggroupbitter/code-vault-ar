"""Check 018: the holo pattern follows the card's set (owner's rule, 4 Dec 2026).
Neo sets use cosmos (Bulbapedia: cosmos is the default from Base Set 2 to Call of Legends), Base/Jungle/Fossil
use classic, Japanese Base/Jungle/Fossil use cosmos, Neo Shining Pokemon use sparkle. Runs foil.js in node."""
import subprocess, json, os, textwrap

TITLE = "Holo pattern follows the card's set: Neo and Gym use cosmos, Base/Jungle/Fossil classic, Japanese early sets cosmos, Neo Shining sparkle"


ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CASES = [
    ("2000 POKEMON NEO GENESIS #9 LUGIA-HOLO 1ST EDITION", "cosmos"),
    ("2001 POKEMON NEO DESTINY #110 SHINING NOCTOWL-HOLO", "sparkle"),
    ("1999 POKEMON GAME #4 CHARIZARD-HOLO", "classic"),
    ("1999 POKEMON JUNGLE #2 CLEFABLE-HOLO", "classic"),
    ("1998 POKEMON JAPANESE BASE SET #6 CHARIZARD-HOLO", "cosmos"),
    ("1997 POKEMON JAPANESE JUNGLE #134 VAPOREON-HOLO", "cosmos"),
    ("2000 POKEMON GYM HEROES #1 BROCK'S GOLEM-HOLO", "cosmos"),
    ("2000 POKEMON BASE SET 2 #4 CHARIZARD-HOLO", "cosmos"),
    ("2002 POKEMON EXPEDITION #40 CHARIZARD-REVERSE HOLO", "reverse_sheen"),
]

def run_cases():
    js = textwrap.dedent("""
        global.window = global; global.document = { createElement: () => ({ getContext: () => ({}) }) };
        require(%s);
        const out = %s.map((l) => { const r = CVAutoFoil(l, "PSA"); return r && r.front.pattern; });
        console.log(JSON.stringify(out));
    """) % (json.dumps(os.path.join(ROOT, "foil.js")), json.dumps([c[0] for c in CASES]))
    got = json.loads(subprocess.check_output(["node", "-e", js], text=True))
    bad = [f"{l} -> {g} (want {w})" for (l, w), g in zip(CASES, got) if g != w]
    return bad

def run(w):
    bad = run_cases()
    assert not bad, "holo pattern does not follow the set: " + "; ".join(bad)
