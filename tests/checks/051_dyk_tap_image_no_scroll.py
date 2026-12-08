TITLE = "Did you know?: the page never scrolls, a 'Tap the image' line shows from the start, tapping the image shows another fact, and the image wiggles every 5 seconds"
# Owner, 8 Dec 2026 09:48: "I don't want to have to scroll the page ... the image wiggles after 5 seconds, and then write a line on top says tap the image
# to surprise you with another fact, but that one stays there from the start".


def run(w):
    for h in (667, 812):
        w.alice.page.unroute("**/db/dyk.json*")   # earlier checks stub dyk.json with a single post; this one needs the real 50
        pg = w.alice.go("hub.html#red", 6000)
        pg.set_viewport_size({"width": 375, "height": h})
        pg.evaluate("[...document.querySelectorAll('.cwpic')].find(b => /Did you know/.test(b.innerText)).click()"); pg.wait_for_timeout(2000)
        r = pg.evaluate("""(() => { const hint = document.querySelector('.cwdykhint'), ph = document.querySelector('.cwdykslot .cwdykph'), img = ph && ph.querySelector('img');
            window.scrollTo(0, 500);
            return { hint: hint ? hint.innerText : '', hintTop: hint ? hint.getBoundingClientRect().top : -1, hintBelowCard: hint && ph ? hint.getBoundingClientRect().top > ph.getBoundingClientRect().top : true,
                     scrolled: scrollY, anim: img ? getComputedStyle(img).animationName + ' ' + getComputedStyle(img).animationDuration : '', title: document.querySelector('.cwdyk h3').innerText }; })()""")
        assert r["scrolled"] == 0, f"the Did you know? page scrolls at 375x{h}"
        assert "tap the image" in r["hint"].lower(), "the 'Tap the image' line is missing"
        assert 0 <= r["hintTop"] < h and not r["hintBelowCard"], "the 'Tap the image' line must sit above the post, on screen from the start"
        assert r["anim"] == "dykwiggle 5s", "the image must wiggle every 5 seconds, got " + r["anim"]
        before = r["title"]
        pg.click(".cwdykslot .cwdykph"); pg.wait_for_timeout(700)
        after = pg.evaluate("document.querySelector('.cwdyk h3').innerText")
        assert after != before, "tapping the image did not show another fact: " + pg.evaluate("(() => { const r = document.querySelector('.cwdykslot .cwdykph').getBoundingClientRect(); const e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return JSON.stringify([r.top, r.bottom, e && e.className, e && e.tagName]); })()")
        assert pg.evaluate("!!document.querySelector('.cwdykhint')"), "the 'Tap the image' line disappeared after a tap"
