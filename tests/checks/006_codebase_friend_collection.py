TITLE = "Code Base: a friend sees the owner's added slabs in her collection, and tapping one opens her display on that slab"


def run(w):
    assert w.wait_published(), "the owner's added slabs never reached the shared vault"
    pg = w.bob.go("hub.html#@alice", 4000)
    cards = pg.query_selector_all(".cgrid .ccard")
    assert len(cards) >= 2, "friend sees %d slabs in alice's collection" % len(cards)
    txt = pg.inner_text(".cgrid")
    assert "Milotic" in txt or "Charizard" in txt, "the added slabs aren't in the collection grid"
    imgs = pg.evaluate("[...document.querySelectorAll('.cgrid .ccard img')].map(i => i.naturalWidth)")
    assert imgs and all(n > 0 for n in imgs), "some collection photos didn't load: " + str(imgs)
    # tap the Milotic
    pg.evaluate("() => { const c = [...document.querySelectorAll('.cgrid .ccard')].find(e => /Milotic/.test(e.innerText)) || document.querySelector('.cgrid .ccard'); c.click(); }")
    pg.wait_for_timeout(2500)
    assert "case.html" in pg.url and "vault=alice" in pg.url and "show=" in pg.url, "tapping a crew slab went to " + pg.url
