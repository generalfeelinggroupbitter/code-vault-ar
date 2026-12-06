"""Check 025: cards from 1996 to 2011 with no set rule (Japanese e-Card sets, POP Series, VS, Web) get cosmos foil, not plain sheen
(Bulbapedia: cosmos is the foil from Base Set 2 to Call of Legends). Runs foil.js in node."""
import subprocess, json, os, textwrap

TITLE = "Older cards with no set rule (Wind from the Sea, POP Series, Web Series) get cosmos foil"
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def run(w):
    labels = ["2002 Pokémon Japanese Wind from the Sea Ampharos #049 Holo 1st Edition", "2008 Pokémon POP Series 7 Ampharos #1 Holo",
              "2001 Pokémon Japanese The Town on No Map Arcanine #017 Holo (Unlimited)", "2023 Pokémon Scarlet & Violet 151 Mew ex #205 Special Illustration Rare"]
    js = textwrap.dedent("""
        global.window = global; global.document = { createElement: () => ({ getContext: () => ({}) }) };
        require(%s);
        console.log(JSON.stringify(%s.map((l) => CVAutoFoil(l, "PSA").front.pattern)));
    """) % (json.dumps(os.path.join(ROOT, "foil.js")), json.dumps(labels))
    got = json.loads(subprocess.check_output(["node", "-e", js], text=True))
    assert got[:3] == ["cosmos"] * 3, "older sets without a rule must be cosmos: %s" % got
    assert got[3] != "cosmos", "modern cards must not fall back to cosmos"
