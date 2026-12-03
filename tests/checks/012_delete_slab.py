TITLE = "(replaces 009) Removing a slab takes it off the phone, the shared vault friends see, and the room wall"


def run(w):
    a = w.alice
    a.add_slab("tmp1", {"name": "Temporary Test Slab", "grader": "PSA", "grade": "8", "cert": ""}, None)   # no cert, so the database can't rename it
    a.go("hub.html#base", 3000)
    a.page.evaluate("() => { const m = JSON.parse(localStorage.getItem('cv.social.me') || '{}'); m.featureId = 'tmp1'; localStorage.setItem('cv.social.me', JSON.stringify(m)); window.CVSocial && CVSocial.republish(); }")
    assert w.wait_published(["tmp1"]), "the new slab never reached the shared vault"
    pg = a.go("index.html?go=vault", 5000)
    pg.evaluate("() => { const t = [...document.querySelectorAll('.vt')].find(e => /Temporary Test Slab/.test(e.innerText)); if (!t) throw new Error('the slab is not in the vault list'); const b = t.querySelector('.rm'); b.click(); b.click(); }")
    pg.wait_for_timeout(6000)
    assert a.saved("tmp1") is None, "the slab is still saved on the phone"
    show = [s.get("id") for s in (w.bench.sb.person("alice") or {}).get("showcase", [])]
    assert "tmp1" not in show, "friends can still see the removed slab"
    assert w.OLD in show and w.NEW in show, "removing one slab took others off the shared vault"
    me = a.page.evaluate("JSON.parse(localStorage.getItem('cv.social.me') || '{}')")
    assert me.get("featureId") != "tmp1", "the removed slab is still on the room wall"
