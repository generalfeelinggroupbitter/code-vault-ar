TITLE = "Miner live page (hub.html#miner) opens and shows the shift panel, status, recent activity and last shifts"
# Owner, 9 Dec 2026 12:55: "can I see what the shift is doing" (the Miner's own browser can't be mirrored to the phone).


def run(w):
    pg = w.bob.go("hub.html#miner", 5000); pg.wait_for_timeout(2500)
    t = pg.inner_text("main")
    assert "Miner live" in t, "the Miner live page didn't open: " + t[:200]
    for part in ("Latest status", "Recent activity", "Last shifts"):
        assert part.upper() in t.upper(), "the Miner live page is missing '" + part + "': " + t[:300]
    assert pg.query_selector(".mnr .mnrtop"), "the shift panel is missing"
