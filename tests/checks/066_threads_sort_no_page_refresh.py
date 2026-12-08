TITLE = "Code Base threads: tapping New or Top (or an upvote) only re-orders the threads; the page doesn't refresh or jump"
# Owner, 9 Dec 2026 03:12: "When I pick new or top, the whole page shouldn't refresh".
A = "aaaaaaaa-0000-0000-0000-00000000000a"; B = "bbbbbbbb-0000-0000-0000-00000000000b"


def run(w):
    sb = w.bench.sb
    sb.db["bases"].append({"id": "tb2", "name": "Sort Base", "about": "", "visibility": "public", "color": "#e80012", "icon": "", "pic": "", "theme": "", "created_by": A, "created_at": 1})
    sb.db["base_members"] += [{"base_id": "tb2", "user_id": A, "code": "alice"}, {"base_id": "tb2", "user_id": B, "code": "bob"}]
    sb.db["base_threads"] += [{"id": 9001, "base_id": "tb2", "user_id": A, "code": "alice", "title": "Older but popular", "body": "", "at": "2026-12-01T00:00:00.000Z", "kind": "post", "options": []},
                              {"id": 9002, "base_id": "tb2", "user_id": B, "code": "bob", "title": "Newest thread", "body": "", "at": "2026-12-08T00:00:00.000Z", "kind": "post", "options": []}]
    sb.db["thread_votes"] += [{"thread_id": 9001, "base_id": "tb2", "user_id": B, "code": "bob"}]
    pg = w.bob.go("hub.html#b/tb2", 5000)
    pg.evaluate("document.querySelector('main').dataset.mark = 'same-page'; document.querySelector('.thsort').scrollIntoView(); window.__y = scrollY")
    first = lambda: pg.inner_text(".thlist .thr .thtx b")
    pg.evaluate("[...document.querySelectorAll('.thsort button')].find(b => b.dataset.k === 'new').click()"); pg.wait_for_timeout(600)
    assert "Newest thread" in first(), "New doesn't put the newest thread first"
    pg.evaluate("[...document.querySelectorAll('.thsort button')].find(b => b.dataset.k === 'top').click()"); pg.wait_for_timeout(600)
    assert "Older but popular" in first(), "Top doesn't put the most upvoted thread first"
    same = pg.evaluate("document.querySelector('main').dataset.mark === 'same-page' && Math.abs(scrollY - window.__y) < 5")
    assert same, "picking New / Top refreshed the whole page (or jumped)"
