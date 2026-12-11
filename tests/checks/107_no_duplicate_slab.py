TITLE = "The same slab can't be added twice: when the label's (or typed) cert number is already in the vault, Add slab stays grey and says 'Already in your vault'; a new cert can be added"
# Owner, 11 Dec 2026 13:49: "once you add a slab in, you cannot add the same slab in".
import os

LBL = {"grader": "PSA", "grade": "9", "cert": "99887766", "year": "2006", "set": "Pokemon Crystal Guardians", "name": "Mawile Holo", "num": "9",
       "lines": ["2006 POKEMON CRYSTAL GUARDIANS", "MAWILE - HOLO", "#9", "MINT 9", "99887766"]}


def run(w):
    img = os.path.join(os.getcwd(), "slabs", "dark-charizard-front.jpg")
    w.alice.add_slab("s-mawile", {"name": "Mawile Crystal Guardians", "grader": "PSA", "grade": "9", "cert": "99887766"}, info={"cert": "99887766"})
    w.bench.worker.read_label = dict(LBL)
    pg = w.alice.go("index.html?go=add", 5000)
    pg.set_input_files("#aBoth", img); pg.wait_for_timeout(5000)
    b = pg.evaluate("[document.getElementById('addSave').disabled, document.getElementById('addSave').textContent]")
    assert b[0] and b[1] == "Already in your vault", "a slab already in the vault can be added again: " + str(b)
    # a different cert is fine
    w.bench.worker.read_label = dict(LBL, cert="11223344", lines=LBL["lines"][:4] + ["11223344"])
    pg = w.alice.go("index.html?go=add", 5000)
    pg.set_input_files("#aBoth", img); pg.wait_for_timeout(5000)
    b = pg.evaluate("[document.getElementById('addSave').disabled, document.getElementById('addSave').textContent]")
    assert not b[0] and b[1] == "Add slab", "a new slab can't be added: " + str(b)
    # typing an existing cert blocks it too
    pg.evaluate("(() => { const i = document.getElementById('aCert'); i.value = '99887766'; i.dispatchEvent(new Event('change')); })()"); pg.wait_for_timeout(600)   # the cert box sits under Edit details
    assert pg.evaluate("document.getElementById('addSave').textContent") == "Already in your vault", "typing a cert that's already in the vault doesn't block it"
    w.bench.worker.read_label = None
