TITLE = "Did you know?: hero shows the latest post with its image; its headline opens that post; the tile opens a random post; tapping the image shows another; no Surprise me button; only posts from their date"
# Owner, 8 Dec 2026 02:12, and 10:08: "remove that surprise me button" (tapping the image shows the next fact). Replaces 042.
import datetime, json, os


def run(w):
    t = datetime.date.today()
    posts = [{"id": "a", "date": (t - datetime.timedelta(days=5)).isoformat(), "pokemon": "Mew", "title": "Older fact", "fact": "x", "source": "", "photo": ""},
             {"id": "b", "date": (t - datetime.timedelta(days=1)).isoformat(), "pokemon": "Rhydon", "title": "Newest fact", "fact": "y", "source": "", "photo": "https://example.com/rhydon.jpg"},
             {"id": "c", "date": (t - datetime.timedelta(days=3)).isoformat(), "pokemon": "Pikachu", "title": "Middle fact", "fact": "z", "source": "", "photo": ""},
             {"id": "d", "date": (t + datetime.timedelta(days=3)).isoformat(), "pokemon": "Lugia", "title": "Future fact", "fact": "q", "source": "", "photo": ""}]
    jpg = open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "slabs", "dark-charizard-front.jpg"), "rb").read()
    pg = w.alice.page
    pg.route("https://example.com/**", lambda route: route.fulfill(status=200, content_type="image/jpeg", body=jpg))
    pg.route("**/db/dyk.json*", lambda route: route.fulfill(status=200, content_type="application/json", body=json.dumps({"posts": posts})))
    pg = w.alice.go("hub.html#red", 8000)
    hero = pg.evaluate("(() => { const s = document.querySelectorAll('.cwhero > *')[2]; return s ? { t: s.innerText, img: (s.querySelector('img') || {}).src || '' } : null; })()")
    assert hero and "Newest fact" in hero["t"] and "rhydon.jpg" in hero["img"], "hero must show the latest post with its image: " + str(hero)
    pg.evaluate("document.querySelectorAll('.cwhero > *')[2].click()"); pg.wait_for_timeout(2000)
    one = pg.evaluate("[...document.querySelectorAll('.cwdyk h3')].map(e => e.textContent)")
    assert one == ["Newest fact"], "the hero headline must open that post: " + str(one)
    assert not pg.evaluate("!!document.querySelector('.cwsurprise')"), "the Surprise me button should be gone"
    seen = set()
    for i in range(8):
        b = pg.evaluate("(() => { const b = document.querySelector('.cwdykslot .cwdykph'); if (!b) return null; const before = document.querySelector('.cwdyk h3').textContent; b.click(); return before; })()")
        assert b is not None, "no tappable image on the post"
        pg.wait_for_timeout(300)
        now = pg.evaluate("document.querySelector('.cwdyk h3').textContent")
        assert now != b, "tapping the image must show a different post"
        seen.add(now)
    assert "Future fact" not in seen and len(seen) >= 2, "tapping the image must pick among posts already out: " + str(seen)
    titles = set()
    for i in range(10):
        pg = w.alice.go("hub.html#red", 4000)
        pg.evaluate("[...document.querySelectorAll('.cwpic')].find(b => /Did you know/.test(b.innerText)).click()"); pg.wait_for_timeout(1200)
        titles.add(pg.evaluate("document.querySelector('.cwdyk h3').textContent"))
    assert len(titles) >= 2 and "Future fact" not in titles, "the tile must open a random post: " + str(titles)
    pg.unroute("**/db/dyk.json*"); pg.unroute("https://example.com/**")
