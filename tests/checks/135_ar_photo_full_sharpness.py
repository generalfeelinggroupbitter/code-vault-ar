TITLE = "An AR photo is saved at the phone's full sharpness: on a 3x iPhone the snap is at least 2x the screen width (not the 1.5x live view)"
# Owner, 13 Dec 2026 04:32: "why the ar photo saved is reduced in size" (the live view draws at 1.5x to stay smooth, so photos came out ~590 px wide).


def run(w):
    ph = w.bench.phone("snap3x", dpr=3)
    pg = ph.go("index.html?go=hold", 8000)
    pg.evaluate("""() => { window.__snaps = []; const tb = HTMLCanvasElement.prototype.toBlob;
        HTMLCanvasElement.prototype.toBlob = function (...a) { window.__snaps.push([this.width, this.height]); return tb.apply(this, a); }; }""")
    pg.evaluate("document.getElementById('snapBtn').click()"); pg.wait_for_timeout(2500)
    snaps, inner = pg.evaluate("window.__snaps"), pg.evaluate("innerWidth")
    assert snaps, "tapping the shutter didn't make a photo"
    wd = max(s[0] for s in snaps)
    assert wd >= 2 * inner, "the AR photo is only %d px wide on a %d px wide 3x screen (needs at least %d)" % (wd, inner, 2 * inner)
