TITLE = "Upload a photo with several slabs (an Instagram story of three PSA 10s): the photo is read in bands top to bottom and every different slab is added to the vendor list"
# Owner, 21 Dec 2026 03:13 (sent a fishmansfinds story of Rocket's Articuno, Zapdos and Moltres ex PSA 10): "The upload button can't read my upload"
import os


def run(w):
    a = w.alice
    L = lambda n, num, cert: {"grader": "PSA", "grade": "10", "cert": cert, "name": "ROCKET'S " + n + " EX", "year": "2004", "set": "POKEMON EX TEAM ROCKET RETURNS", "num": num, "desc": "2004 POKEMON EX ROCKET'S " + n + " EX TEAM ROCKET RETURNS - HOLO", "ms": 900}
    w.bench.worker.read_labels = [L("ARTICUNO", "96", "27319384"), L("ZAPDOS", "106", "69314330"), L("MOLTRES", "100", "86841076")]
    pg = a.go("list.html", 4000)
    pg.evaluate("() => document.getElementById('upload').click()"); pg.wait_for_timeout(500)
    inp = pg.locator("input[type=file]").last
    inp.set_input_files(os.path.join(os.path.dirname(__file__), "..", "stub", "three-slabs-story.jpg"))
    pg.wait_for_function("() => /Found 3 slabs/.test(document.body.innerText)", timeout=30000)
    n = w.bench.worker.calls.count("/read")
    assert n >= 4, "the photo wasn't read in bands (only " + str(n) + " reads)"
    txt = pg.evaluate("() => document.body.innerText")
    for card in ("Articuno", "Zapdos", "Moltres"):
        assert card.lower() in txt.lower(), card + " from the photo isn't on the list"
