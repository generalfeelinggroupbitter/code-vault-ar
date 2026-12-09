TITLE = "Add a slab: 'Add slab' stays grey while the label is read and its comps are found ('Reading label…', 'Finding comps…'), then shows 'Comps found'; an unreadable label needs the card name typed first"
# Owner, 9 Dec 2026 22:18: "make sure that the scans cannot be added until the comps have been read so the add slabs thing will be grey until the thing has been read".
import json, os

LAPRAS = {"grader": "PSA", "grade": "8", "cert": "68201277", "year": "1999", "set": "Pokemon Fossil", "name": "Lapras - Holo 1st Edition", "num": "10",
          "lines": ["1999 POKEMON FOSSIL", "LAPRAS - HOLO", "1ST EDITION", "NM-MT 8", "68201277"]}


def run(w):
    img = os.path.join(os.getcwd(), "slabs", "dark-charizard-front.jpg")
    held = []
    pg = w.alice.go("index.html?go=add", 5000)
    pg.route("**/read", lambda route: held.append(route))
    pg.set_input_files("#aBoth", img); pg.wait_for_timeout(900)
    b = pg.evaluate("[document.getElementById('addSave').disabled, document.getElementById('addSave').textContent]")
    assert b[0] and "Reading label" in b[1], "Add slab isn't grey while the label is read: " + str(b)
    for r in held: r.fulfill(status=200, body=json.dumps(LAPRAS), content_type="application/json", headers={"access-control-allow-origin": "*"})
    pg.wait_for_timeout(3000)
    b = pg.evaluate("[document.getElementById('addSave').disabled, document.getElementById('addSave').textContent, document.getElementById('aDetect').innerText]")
    assert not b[0] and b[1] == "Add slab", "Add slab didn't turn on after the label and comps were read: " + str(b)
    assert "Comps found" in b[2], "it doesn't say the comps were found: " + b[2]
    pg.unroute("**/read")
    # an unreadable label: grey until the card name is typed
    pg = w.alice.go("index.html?go=add", 5000)
    pg.set_input_files("#aBoth", img); pg.wait_for_timeout(2500)
    b = pg.evaluate("[document.getElementById('addSave').disabled, document.getElementById('addSave').textContent]")
    assert b[0], "Add slab is on although the label couldn't be read: " + str(b)
    pg.fill("#aName", "Lapras Fossil 1st Edition"); pg.wait_for_timeout(300)
    assert not pg.evaluate("document.getElementById('addSave').disabled"), "typing the card name doesn't turn Add slab on"
