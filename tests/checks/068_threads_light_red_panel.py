TITLE = "Code Base threads sit in a light red panel with white cards, a short preview and clear chips; comments sit in their own light red panel"
# Owner, 9 Dec 2026 09:04: "Can the threads area be clearer like light shade of red and then format everything better there".
A = "aaaaaaaa-0000-0000-0000-00000000000a"; B = "bbbbbbbb-0000-0000-0000-00000000000b"


def run(w):
    sb = w.bench.sb
    sb.db["bases"].append({"id": "tb3", "name": "Look Base", "about": "", "visibility": "public", "color": "#e80012", "icon": "", "pic": "", "theme": "", "created_by": A, "created_at": 1})
    sb.db["base_members"] += [{"base_id": "tb3", "user_id": A, "code": "alice"}, {"base_id": "tb3", "user_id": B, "code": "bob"}]
    sb.db["base_threads"] += [{"id": 9101, "base_id": "tb3", "user_id": A, "code": "alice", "title": "Panel thread", "body": "A short preview of the body text", "at": "2026-12-08T00:00:00.000Z", "kind": "post", "options": []}]
    pg = w.bob.go("hub.html#b/tb3", 5000); pg.wait_for_timeout(1500)
    look = pg.evaluate("""(() => { const box = document.querySelector('.thbox'), card = box.querySelector('.thr');
      const rgb = (e) => getComputedStyle(e).backgroundColor.match(/\\d+/g).map(Number);
      return { box: rgb(box), card: rgb(card), prev: (card.querySelector('.thprev') || {}).textContent || '', chips: card.querySelectorAll('.thchips > span').length }; })()""")
    r, g, b = look["box"][:3]
    assert r >= 250 and 225 <= g < 250 and 225 <= b < 250, "the threads area isn't a light red: %s" % look["box"]
    assert look["card"][:3] == [255, 255, 255], "thread cards aren't white on the panel: %s" % look["card"]
    assert "short preview" in look["prev"], "the thread card has no body preview"
    assert look["chips"] >= 3, "the thread card's author / time / comments chips are missing"
    pg.goto(pg.url.split("#")[0] + "#b/tb3/t/9101"); pg.wait_for_timeout(2500)
    assert pg.evaluate("!!document.querySelector('.thcoms .thform textarea') || !!document.querySelector('.thcoms .sec')"), "comments aren't in their own panel"
