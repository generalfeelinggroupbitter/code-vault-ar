TITLE = "Did you know?: Pokémon fact posts from db/dyk.json, newest first, only from their date, with the owner's photo; the hero shows the latest"
# Owner, 8 Dec 2026: "It should be an interesting Pokemon fact with the Pokemon photo", 3 posts a week, owner's own photos.
import datetime, json


def run(w):
    t = datetime.date.today()
    posts = [{"id": "a", "date": (t - datetime.timedelta(days=5)).isoformat(), "pokemon": "Mew", "title": "Older fact", "fact": "x", "source": "", "photo": ""},
             {"id": "b", "date": (t - datetime.timedelta(days=1)).isoformat(), "pokemon": "Rhydon", "title": "Newest fact", "fact": "y", "source": "", "photo": "https://example.com/rhydon.jpg"},
             {"id": "c", "date": (t + datetime.timedelta(days=3)).isoformat(), "pokemon": "Lugia", "title": "Future fact", "fact": "z", "source": "", "photo": ""}]
    pg = w.alice.page
    import os
    jpg = open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "slabs", "dark-charizard-front.jpg"), "rb").read()
    pg.route("https://example.com/**", lambda route: route.fulfill(status=200, content_type="image/jpeg", body=jpg))
    pg.route("**/db/dyk.json*", lambda route: route.fulfill(status=200, content_type="application/json", body=json.dumps({"posts": posts})))
    pg = w.alice.go("hub.html#red", 8000)
    hero = pg.evaluate("(() => { const s = document.querySelectorAll('.cwhero > *')[2]; return s ? { t: s.innerText, bg: getComputedStyle(s).backgroundImage } : null; })()")
    assert hero and "Newest fact" in hero["t"] and "rhydon.jpg" in hero["bg"], "hero must show the latest post with its photo: " + str(hero)
    pg.evaluate("[...document.querySelectorAll('.cwpic')].find(b => /Did you know/.test(b.innerText)).click()"); pg.wait_for_timeout(2500)
    titles = pg.evaluate("[...document.querySelectorAll('.cwdyk h3')].map(e => e.textContent)")
    assert titles == ["Newest fact", "Older fact"], "posts newest first, future ones hidden: " + str(titles)
    img = pg.evaluate("(() => { const i = document.querySelector('.cwdyk img'); return i ? i.src : ''; })()")
    assert "rhydon.jpg" in img, "the post's photo must show: " + img
