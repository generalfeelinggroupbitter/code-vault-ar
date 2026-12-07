TITLE = "Poké Ball wheel never shows black tiles: a label shows at once, and a photo that never arrives falls back"
# Owner's report, 7 Dec 2026 (screenshot, weak 4G): several black tiles in the wheel, "it wasn't loading well".


def run(w):
    a = w.alice
    pg = a.go("case.html", 6000)
    pg.click("#ballBtn"); pg.wait_for_timeout(400)
    tiles = pg.evaluate("[...document.querySelectorAll('#wheelItems .w-item')].filter(b => b.dataset.id).map(b => ({ id: b.dataset.id, ph: ((b.querySelector('.w-ph') || {}).textContent || '').trim() }))")
    assert tiles, "no slabs in the wheel"
    empty = [t["id"] for t in tiles if not t["ph"]]
    assert not empty, "tiles with nothing to show while the photo loads: " + str(empty)
    # a photo that never loads (no load, no error) must give up so the drawn slab is used instead
    r = pg.evaluate("""async () => { const Real = window.Image; window.Image = function () { const o = {}; Object.defineProperty(o, 'src', { set() {}, get() { return ''; } }); return o; };
        const t0 = Date.now(); let out; try { await loadImage('https://example.invalid/never.jpg'); out = 'loaded'; } catch (e) { out = 'gave up'; }
        window.Image = Real; return { out, s: (Date.now() - t0) / 1000 }; }""")
    assert r["out"] == "gave up" and r["s"] < 12, "a photo that never arrives must time out: " + str(r)
    pg.wait_for_timeout(3000)
    shown = pg.evaluate("[...document.querySelectorAll('#wheelItems .w-item')].filter(b => b.dataset.id).every(b => b.classList.contains('w-ok'))")
    assert shown, "photos that did load are still hidden behind the label"
