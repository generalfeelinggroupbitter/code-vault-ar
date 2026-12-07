TITLE = "Did you know?: the whole fact fits on one phone screen above the Surprise me button, no scrolling"
# Owner, 8 Dec 2026 03:36: "I don't want to scroll to reach surprise me / Or to read the full facts".
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def run(w):
    posts = json.load(open(os.path.join(ROOT, "db", "dyk.json")))["posts"]
    longest = max(posts, key=lambda p: len(p["fact"]) + len(p["title"]))
    pg = w.alice.page
    pg.route("**/db/dyk.json*", lambda route: route.fulfill(status=200, content_type="application/json", body=json.dumps({"posts": [{**longest, "date": "2026-01-01"}]})))
    pg = w.alice.go("hub.html#red", 6000)
    pg.set_viewport_size({"width": 375, "height": 667})
    pg.evaluate("[...document.querySelectorAll('.cwpic')].find(b => /Did you know/.test(b.innerText)).click()"); pg.wait_for_timeout(2000)
    r = pg.evaluate("(() => { const c = document.querySelector('.cwdyk').getBoundingClientRect(), b = document.querySelector('.cwsurprise').getBoundingClientRect(); const q = (s) => { const e = document.querySelector(s); return e ? Math.round(e.getBoundingClientRect().top) + '-' + Math.round(e.getBoundingClientRect().bottom) : null; }; return { card: c.bottom, btn: b.top, sy: scrollY, top: q('.top'), back: q('.dykv .cwback'), mast: q('.dykv .cwmast'), ph: q('.cwdyk .cwdykph'), h3: q('.cwdyk h3'), p: q('.cwdyk p'), src: q('.cwdyk .cwsrc') }; })()")
    assert r["card"] <= r["btn"] + 2, "the longest fact (" + longest["id"] + ") runs under the button: " + str(r)
