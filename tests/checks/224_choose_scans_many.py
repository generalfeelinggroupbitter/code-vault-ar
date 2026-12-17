TITLE = "Add a slab: no separate 'Add many slabs at once'; picking 3 or more scans under Choose your scans adds each as its own slab (1 or 2 is still front and back)"
# Owner, 17 Dec 2026 19:22: "Remove add many slabs at once", "Make it work under choose your scans"
import os


def run(w):
    a = w.alice
    pg = a.go("index.html?go=add", 5000)
    assert not pg.locator("#aManyBtn").is_visible(), "'Add many slabs at once' is still showing"
    assert "lots of slabs" in pg.locator("#aBothBtn").inner_text(), "Choose your scans doesn't say it takes many slabs"
    w.bench.worker.read_label = {"grader": "PSA", "grade": "9", "cert": "", "name": "CHARIZARD", "year": "1999", "set": "BASE SET", "num": "4", "desc": "1999 POKEMON GAME CHARIZARD HOLO", "ms": 200}
    sl = os.path.join(os.getcwd(), "slabs")
    files = [os.path.join(sl, f) for f in ("dark-charizard-front.jpg", "typhlosion-front.jpg", "rayquaza-ex-front.jpg")]
    pg.set_input_files("#aBoth", files)
    pg.wait_for_function("() => /Adding \\d of 3/.test(document.getElementById('aBothBtn').innerText) || /added/.test((document.getElementById('toast') || {}).innerText || '')", timeout=15000)
    assert pg.locator("#aBackPrev").get_attribute("src") in (None, ""), "three scans were taken as a front and a back"
