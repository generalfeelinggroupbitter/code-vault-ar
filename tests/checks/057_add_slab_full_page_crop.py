TITLE = "Add a slab is a full page (nothing behind it), reminds to use scans not photos (* crop tip for old certs / BGS), and the crop tool trims a photo"
# Owner, 8 Dec 2026 17:40: "format this better as a page ... full page ... reminder to upload slab scans and not photos ... crop".
import os


def run(w):
    pg = w.alice.go("index.html?go=add", 5000)
    r = pg.evaluate("""(() => { const s = document.getElementById('addSheet'), b = s.getBoundingClientRect();
      return { hidden: s.hidden, top: b.top, h: b.height, vh: innerHeight, z: +getComputedStyle(s).zIndex, text: s.innerText }; })()""")
    assert not r["hidden"], "Add a slab didn't open"
    assert r["top"] <= 1 and r["h"] >= r["vh"] - 2, "Add a slab is not a full page: %s" % r
    assert "scans, not photos" in r["text"], "no reminder to use slab scans, not photos"
    assert "* No scans?" in r["text"] and "Crop" in r["text"], "no * tip for old certs / BGS with no scans"
    img = os.path.join(os.getcwd(), "slabs", "dark-charizard-front.jpg")
    pg.set_input_files("#aBoth", img); pg.wait_for_timeout(800)
    assert pg.evaluate("!document.getElementById('aCrops').hidden"), "no Crop button after choosing a photo"
    pg.click("#aCropF"); pg.wait_for_timeout(800)
    assert pg.evaluate("!document.getElementById('cropper').hidden"), "the crop page didn't open"
    b = pg.evaluate("(() => { const r = document.querySelector('#crBox i[data-c=br]').getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; })()")
    pg.mouse.move(b[0], b[1]); pg.mouse.down(); pg.mouse.move(b[0] - 60, b[1] - 80, steps=5); pg.mouse.up()
    nat = pg.evaluate("[document.getElementById('crImg').naturalWidth, document.getElementById('crImg').naturalHeight]")
    pg.click("#crDone"); pg.wait_for_timeout(1000)
    out = pg.evaluate("(() => { const i = document.getElementById('aFrontPrev'); return new Promise(r => { const t = new Image(); t.onload = () => r([t.naturalWidth, t.naturalHeight]); t.src = i.src; }); })()")
    assert pg.evaluate("document.getElementById('cropper').hidden"), "the crop page didn't close"
    assert out[0] < nat[0] * 0.95 and out[1] < nat[1] * 0.95, "the photo wasn't cropped: %s from %s" % (out, nat)
