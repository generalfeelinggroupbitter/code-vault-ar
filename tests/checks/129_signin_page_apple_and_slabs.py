TITLE = "Sign-in page: a fan of real slabs above the headline, Face ID in red, and 'Log in with Apple' above Google (Apple switched on 12 Dec)"
# Owner, 12 Dec 2026 14:14: "can we also do the Apple ID login thing?"; "can you make the sign in page nicer?"


def run(w):
    pg = w.alice.go("case.html", 6000)
    pg.set_viewport_size({"width": 393, "height": 852}); pg.wait_for_timeout(300)
    # 12 Dec 17:10: Apple is switched on in Supabase, so the button shows by default
    pg.evaluate("window.__cvGate.showGate('signup')"); pg.wait_for_timeout(700)
    imgs = pg.evaluate("[...document.querySelectorAll('#gate .ghero img')].map(i => i.naturalWidth)")
    assert len(imgs) == 3 and all(x > 0 for x in imgs), "the sign-in page doesn't show the three slab photos: " + str(imgs)
    a, g = pg.query_selector("#gApple"), pg.query_selector("#gGoogle")
    assert a and "Sign up with Apple" in a.inner_text(), "no 'Sign up with Apple' button"
    assert a.bounding_box()["y"] < g.bounding_box()["y"], "Apple should sit above Google"
    hero = pg.query_selector("#gate .ghero").bounding_box(); h2 = pg.query_selector("#gate h2").bounding_box()
    assert hero["y"] + hero["height"] <= h2["y"] + 2, "the slabs overlap the headline"
    pg.evaluate("window.__cvGate.showGate('login')"); pg.wait_for_timeout(500)
    assert pg.query_selector("#gApple") and "Log in with Apple" in pg.inner_text("#gApple"), "no 'Log in with Apple' on the log-in page"
