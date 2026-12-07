TITLE = "Did you know?: the Surprise me button is always on screen, without scrolling"
# Owner, 8 Dec 2026 03:36: "I don't want to scroll to reach surprise me".


def run(w):
    pg = w.alice.go("hub.html#red", 8000)
    pg.set_viewport_size({"width": 375, "height": 667})
    pg.evaluate("[...document.querySelectorAll('.cwpic')].find(b => /Did you know/.test(b.innerText)).click()"); pg.wait_for_timeout(2000)
    for y in (0, 400):
        pg.evaluate("window.scrollTo(0, %d)" % y); pg.wait_for_timeout(200)
        r = pg.evaluate("(() => { const b = document.querySelector('.cwsurprise').getBoundingClientRect(); return [b.top, b.bottom]; })()")
        assert r[0] >= 0 and r[1] <= 667, "Surprise me must be visible without scrolling: " + str(r)
