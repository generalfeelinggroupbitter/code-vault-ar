"""Check 024: Gold Star foil rule, researched 7 Dec 2026 (Collexy holofoil database, Bulbapedia, Goldin lot notes).
Gold Stars carry cosmos foil on the art; EX Dragon Frontiers Gold Stars are the exception (plain rainbow sheen on the Pokemon).
Every automatic foil carries a plain-words reason that index.html shows. Runs foil.js in node."""
import subprocess, json, os, textwrap

TITLE = "Gold Star cards get cosmos foil (Dragon Frontiers plain sheen), and the app says why it picked each pattern"
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def run(w):
    labels = ["2004 POKEMON JAPANESE #067 RAYQUAZA-HOLO CLASH/BLUE SKY-GOLD STAR", "2005 POKEMON EX DEOXYS #107 RAYQUAZA-HOLO GOLD STAR",
              "2006 POKEMON EX DRAGON FRONTIERS #100 CHARIZARD-HOLO GOLD STAR", "2000 POKEMON NEO GENESIS #9 LUGIA-HOLO 1ST EDITION"]
    js = textwrap.dedent("""
        global.window = global; global.document = { createElement: () => ({ getContext: () => ({}) }) };
        require(%s);
        console.log(JSON.stringify(%s.map((l) => { const r = CVAutoFoil(l, "PSA").front; return [r.pattern, r.mode, r.why]; })));
    """) % (json.dumps(os.path.join(ROOT, "foil.js")), json.dumps(labels))
    got = json.loads(subprocess.check_output(["node", "-e", js], text=True))
    assert got[0][0] == "cosmos" and got[1][0] == "cosmos", "Gold Star must be cosmos foil: %s" % got[:2]
    assert got[2][0] == "rainbow_sheen", "Dragon Frontiers Gold Star is plain sheen"
    assert got[3][0] == "cosmos", "Neo keeps cosmos"
    assert all(g[2] and "Rule" in g[2] for g in got), "every automatic foil must say why"
    assert "fw" in open(os.path.join(ROOT, "index.html"), encoding="utf-8").read(), "index.html must show the reason"
