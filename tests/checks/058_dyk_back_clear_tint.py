TITLE = "Did you know?: the Back button never touches the tap hint; the fact area is a light shade of the picture's colour"
# Owner, 8 Dec 2026 17:49: "Back button is still overlapping a little on the tip" / "the bottom white part ... light ... colours of the photo colour".


def run(w):
    pg = w.alice.go("hub.html#red", 8000)
    pg.evaluate("[...document.querySelectorAll('.cwpic')].find(b => /Did you know/.test(b.innerText)).click()"); pg.wait_for_timeout(2000)
    r = pg.evaluate("""(() => { const b = document.querySelector('.dykv .cwback').getBoundingClientRect(), h = document.querySelector('.dykv .cwdykhint').getBoundingClientRect(), c = document.querySelector('.dykv .cwdyk');
      return { gap: h.top - b.bottom, bg: getComputedStyle(c).backgroundColor, tint: c.dataset.tint || '' }; })()""")
    assert r["gap"] >= 4, "the Back button touches the tap hint (gap %spx)" % r["gap"]
    assert r["tint"] == "1" and r["bg"] not in ("rgb(255, 255, 255)", "rgba(0, 0, 0, 0)"), "the fact area isn't tinted with the picture's colour: " + str(r)
