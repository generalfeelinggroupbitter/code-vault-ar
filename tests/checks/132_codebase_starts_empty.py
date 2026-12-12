TITLE = "Code Base starts empty: Crew lists only your own crew (no strangers' vaults), Messages only offers your crew, Discover shows public bases only when you search"
# Owner, 12 Dec 2026 18:24: "They shouldn't be able to see crews that they're not friends with ... The crew list should be empty.
# Everything should be empty from the start for everyone to use." 18:25: "Not just this category. Everything should be empty."


def run(w):
    ph = w.bench.phone("emptynew", uid="emptynew-0000-0000-0000-000000000000")
    pg = ph.go("hub.html#base/crew", 4000)
    t = pg.inner_text("main")
    assert "Public vaults" not in t and "Add to crew" not in t, "a new member's Crew page lists other people's vaults: " + t[:300]
    assert "Your crew is empty" in t, "the empty Crew page doesn't say so: " + t[:200]
    pg = ph.go("hub.html#base/messages", 4000)
    t = pg.inner_text("main")
    assert "Start a chat" not in t, "a new member is offered chats with strangers: " + t[:300]
    pg = ph.go("hub.html#base/discover", 4000)
    t = pg.inner_text("main")
    assert "Public bases" not in t and "Picked for you" not in t, "Discover lists bases before searching: " + t[:300]
    names = w.bench.sb.db.get("bases", [])
    pub = next((b for b in names if b.get("visibility") == "public"), None)
    if pub:
        pg.fill("main .search input", pub["name"][:4]); pg.wait_for_timeout(500)
        assert pub["name"] in pg.inner_text("main"), "searching doesn't find the public base " + pub["name"]
    pg = ph.go("hub.html#base", 4000)
    assert "Picked for you" not in pg.inner_text("main"), "the Bases tab suggests bases to a new member"
