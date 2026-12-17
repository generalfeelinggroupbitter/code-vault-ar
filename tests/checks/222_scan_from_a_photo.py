TITLE = "Scan from a photo: the Photo button on the scanner picks a slab photo from the camera roll, the fast label reader reads it, and the market check opens by itself"
# Owner, 17 Dec 2026 18:16 (after seeing Komp's home page): "I was thinking of people uploading photos of the slab and we can get scans right away"


def run(w):
    a = w.alice
    w.bench.worker.read_label = {"grader": "CGC", "grade": "10", "cert": "4123456789", "name": "TYPHLOSION", "year": "2000", "set": "NEO GENESIS",
                                 "num": "17", "desc": "TYPHLOSION POKEMON (2000) NEO GENESIS - 1ST ED. - 17/111 HOLO", "ms": 700}
    pg = a.go("index.html?go=scan", 4000)
    sent = []
    pg.on("request", lambda r: sent.append(r.url) if r.url.endswith("/read") else None)
    btn = pg.locator("#realPhoto")
    assert btn.count() == 1, "there's no Photo button on the scanner"
    assert pg.evaluate("() => !document.getElementById('camShot').hasAttribute('capture')"), "the photo picker only opens the camera, not the camera roll"
    with pg.expect_file_chooser(timeout=5000) as fc:
        pg.evaluate("() => document.getElementById('realPhoto').click()")
    import os
    fc.value.set_files(os.path.join(os.path.dirname(__file__), "..", "..", "slabs", "dark-charizard-front.jpg"))
    pg.wait_for_function("() => { const i = document.getElementById('info'); return i && !i.hidden && i.innerText.length > 40; }", timeout=20000)
    assert sent, "the photo wasn't sent to the fast label reader"
    assert not pg.evaluate("!!document.querySelector('script[src*=tesseract]')"), "the slow on-phone reader was loaded for a photo"
    txt = pg.evaluate("() => document.getElementById('info').innerText")
    assert "MARKET" in txt.upper() and "$" in txt, "the market check didn't open with a price for the slab in the photo: " + txt[:200]
    assert "Typhlosion" in pg.evaluate("() => document.getElementById('srName').value"), "the card in the photo wasn't the one checked"
