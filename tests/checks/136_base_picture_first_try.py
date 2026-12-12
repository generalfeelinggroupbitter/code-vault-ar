TITLE = "Choosing a base picture works on the first try: it shows at once and stays after the bases reload, even while the server still has the old one"
# Owner, 13 Dec 2026 04:31: "when I try to change the base photo it doesn't until second try" (the page re-read the bases right after,
# the server still had the old picture, and the new one was swapped back).
import os
A = "aaaaaaaa-0000-0000-0000-00000000000a"
PHOTO = os.path.join(os.path.dirname(__file__), "..", "..", "slabs", "dark-charizard-front.jpg")


def run(w):
    sb = w.bench.sb
    sb.db["bases"].append({"id": "pb1", "name": "Pic Base", "about": "", "visibility": "public", "color": "#e80012", "icon": "", "pic": "", "theme": "", "created_by": A, "created_at": 1})
    sb.db["base_members"].append({"base_id": "pb1", "user_id": A, "code": "alice"})
    a = w.alice
    # the server is slow to take the new picture: it answers the save but still hands back the old (empty) one for now
    slow = lambda route, req: route.fulfill(status=204, body="") if req.method == "PATCH" else route.fallback()
    a.ctx.route("**/rest/v1/bases*", slow)
    try:
        pg = a.go("hub.html#b/pb1", 5000)
        btn = pg.query_selector(".piclink")
        assert btn, "the base owner has no button to add a picture"
        with pg.expect_file_chooser() as fc: btn.click()
        fc.value.set_files(PHOTO); pg.wait_for_timeout(1200)
        pg.evaluate("[...document.querySelectorAll('.crop button')].find((b) => /Save/.test(b.textContent)).click()"); pg.wait_for_timeout(800)
        shown = lambda: pg.evaluate("(() => { const t = document.querySelector('.picbtn .btile, .picbtn img'); if (!t) return ''; return t.src || (/url\\(/.test(t.style.background + getComputedStyle(t).backgroundImage) ? 'pic' : ''); })()")
        pic = pg.evaluate("localStorage.getItem('cv.social.bpic.pb1') || ''")
        assert shown() and pic, "the chosen picture didn't show after choosing it once"
        # coming back from the photo picker the app is shown again, and the bases reload from the server (twice, to be sure)
        for _ in range(2): pg.evaluate("document.dispatchEvent(new Event('visibilitychange', { bubbles: true }))"); pg.wait_for_timeout(1500)
        assert pg.evaluate("localStorage.getItem('cv.social.bpic.pb1') || ''"), "after the bases reloaded, the new picture was swapped back to the old one"
        pg.evaluate("location.hash = '#base'"); pg.wait_for_timeout(800); pg.evaluate("location.hash = '#b/pb1'"); pg.wait_for_timeout(1500)
        assert shown(), "after the bases reloaded, the base no longer shows the new picture"
    finally:
        a.ctx.unroute("**/rest/v1/bases*", slow)
