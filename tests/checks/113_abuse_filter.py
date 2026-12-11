TITLE = "Code Base blocks hate and harassment (slurs, disguised with l33t letters, dots or spaces): a thread or chat with one isn't saved and the person is told why; normal card talk (class, assassin, Dickens) still posts"
# (uses alice: check 110 deletes bob's account)
# Owner, 11 Dec 2026 18:58: "add like a filter kind of thing when people are being nasty on the app, like racism or sexism ... we can ban them".
A = "aaaaaaaa-0000-0000-0000-00000000000a"; B = "bbbbbbbb-0000-0000-0000-00000000000b"


def run(w):
    sb = w.bench.sb
    sb.db["bases"].append({"id": "mb1", "name": "Mod Base", "about": "", "visibility": "public", "color": "#e80012", "icon": "", "pic": "", "theme": "", "created_by": A, "created_at": 1})
    sb.db["base_members"] += [{"base_id": "mb1", "user_id": A, "code": "alice"}, {"base_id": "mb1", "user_id": B, "code": "bob"}]
    pg = w.alice.go("hub.html#b/mb1/new", 5000)
    before = len(sb.db["base_threads"])
    pg.fill(".thform input", "You r3t4rd"); pg.fill(".thform textarea", "go k.y.s"); pg.click(".thform button[type=submit]")
    pg.wait_for_function("() => /rules/.test(document.getElementById('toast').textContent)", timeout=6000)
    assert len(sb.db["base_threads"]) == before, "a thread with a slur was saved"
    # the filter itself: disguised slurs are caught, ordinary words aren't
    r = pg.evaluate("""() => ({
      block: ['n1gg3r', 'N.I.G.G.E.R', 'f a g g o t', 'heil Hitler!!', 'you are a wh0re', 'kill yourself'].filter(t => !CVMod.bad(t)),
      allow: ['Charizard PSA 10 for sale', 'class act', 'Scunthorpe', 'Dickens', 'assassin card', 'PSA 9!! nice', '$500 obo', 'grass type'].filter(t => CVMod.bad(t))
    })""")
    assert not r["block"], "slurs got through: " + str(r["block"])
    assert not r["allow"], "normal words were blocked: " + str(r["allow"])
    # a normal thread still posts
    pg = w.alice.go("hub.html#b/mb1/new", 5000)
    pg.fill(".thform input", "Trading my Lugia"); pg.fill(".thform textarea", "Class act card, PSA 9"); pg.click(".thform button[type=submit]")
    for _ in range(20):
        if len(sb.db["base_threads"]) > before: break
        pg.wait_for_timeout(500)
    assert len(sb.db["base_threads"]) == before + 1, "a normal thread didn't post"
