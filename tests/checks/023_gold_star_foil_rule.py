"""Check 023: Gold Star rule (owner, 7 Dec 2026). A label with GOLD STAR gets wave (water_web) foil over the whole card, and every
automatic foil carries a plain-words reason ("why") that the app shows. Runs foil.js in node."""
import subprocess, json, os, textwrap

TITLE = "Gold Star cards get wave foil over the whole card, and the app says why it picked each holo pattern"
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def run(w):
    labels = ["2004 POKEMON JAPANESE #067 RAYQUAZA-HOLO CLASH/BLUE SKY-GOLD STAR", "2005 POKEMON EX DEOXYS #107 RAYQUAZA-HOLO GOLD STAR", "2000 POKEMON NEO GENESIS #9 LUGIA-HOLO 1ST EDITION"]
    js = textwrap.dedent("""
        global.window = global; global.document = { createElement: () => ({ getContext: () => ({}) }) };
        require(%s);
        console.log(JSON.stringify(%s.map((l) => { const r = CVAutoFoil(l, "PSA").front; return [r.pattern, r.mode, r.why]; })));
    """) % (json.dumps(os.path.join(ROOT, "foil.js")), json.dumps(labels))
    got = json.loads(subprocess.check_output(["node", "-e", js], text=True))
    for g in got[:2]:
        assert g[0] == "water_web" and g[1] == 3, "Gold Star must be wave foil on the whole card: %s" % g
    assert got[2][0] == "cosmos", "Neo keeps cosmos"
    assert all(g[2] and "Rule" in g[2] for g in got), "every automatic foil must say why"
    assert "fw" in open(os.path.join(ROOT, "index.html"), encoding="utf-8").read(), "index.html must show the reason"
