TITLE = "Every page opens without errors for the owner, a friend and a brand-new user"


def run(w):
    pages = ["case.html", "index.html?go=vault", "index.html?go=hold", "index.html?go=scan", "hub.html#base", "hub.html#base/crew", "hub.html#@alice", "case.html?vault=alice"]
    newbie = w.bench.phone("newbie", signed_in=False)
    bad = []
    for ph in (w.alice, w.bob, newbie):
        for p in pages:
            ph.errors.clear(); pg = ph.go(p, 2500)
            if ph.errors: bad.append("%s on %s: %s" % (ph.code, p, ph.errors[0][:120]))
            if not pg.inner_text("body").strip(): bad.append("%s on %s: blank page" % (ph.code, p))
        ph.errors.clear()
    assert not bad, "; ".join(bad[:5])
