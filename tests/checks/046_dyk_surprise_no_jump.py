TITLE = "Did you know?: Surprise me swaps the fact in place (the page does not jump) and the post fits on one screen"
# Owner, 8 Dec 2026 03:25: "when click surprise me the page jumps, maybe condense everything to one page".


def run(w):
    pg = w.alice.go("hub.html#red", 8000)
    pg.set_viewport_size({"width": 390, "height": 844})
    pg.evaluate("[...document.querySelectorAll('.cwpic')].find(b => /Did you know/.test(b.innerText)).click()"); pg.wait_for_timeout(2000)
    bottom = pg.evaluate("document.querySelector('.cwsurprise').getBoundingClientRect().bottom")
    assert bottom <= 844 + 260, "the post and Surprise me should fit about one screen, button bottom at " + str(bottom)
    pg.evaluate("window.scrollTo(0, 120)"); pg.wait_for_timeout(200)
    y0 = pg.evaluate("scrollY")
    for i in range(3):
        pg.evaluate("document.querySelector('.cwsurprise').click()"); pg.wait_for_timeout(500)
        y = pg.evaluate("scrollY")
        assert abs(y - y0) < 5, "the page jumped from " + str(y0) + " to " + str(y)
