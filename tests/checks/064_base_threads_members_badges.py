TITLE = "Code Base: members on their own page (no showcase), Reddit-style threads with comments and upvotes, owner pins a topic of the day and starts a poll, tiered badges"
# Owner, 9 Dec 2026 02:47: "The gym room ... can I hide the members in another page when I click I see who. Remove the showcase as well.
# I want threads like Reddit, members can start or comment on threads to earn badges." 02:48: "Owners can pin topic of the day which is one of
# the threads or start a poll. Badges awarded can be tiered for how active the users are."
A = "aaaaaaaa-0000-0000-0000-00000000000a"; B = "bbbbbbbb-0000-0000-0000-00000000000b"


def run(w):
    sb = w.bench.sb
    sb.db["bases"].append({"id": "tb1", "name": "Test Base", "about": "", "visibility": "public", "color": "#e80012", "icon": "", "pic": "", "theme": "", "created_by": A, "created_at": 1})
    sb.db["base_members"] += [{"base_id": "tb1", "user_id": A, "code": "alice"}, {"base_id": "tb1", "user_id": B, "code": "bob"}]
    pg = w.bob.go("hub.html#b/tb1", 5000)
    txt = pg.inner_text("main")
    assert "SHOWCASE" not in txt.upper(), "the base page still has a Showcase"
    assert "@alice" not in txt, "members are still listed on the base page (they belong on their own page)"
    assert pg.query_selector(".mlink"), "no Members link on the base page"
    pg.click(".mlink"); pg.wait_for_timeout(2500)
    assert "/members" in pg.url and "@alice" in pg.inner_text("main"), "the Members page doesn't list the members: " + pg.url
    # bob starts a thread
    pg.goto(pg.url.split("#")[0] + "#b/tb1/new"); pg.wait_for_timeout(2500)
    pg.fill(".thform input", "Best Gold Star to grade?"); pg.fill(".thform textarea", "Thinking about sending some in."); pg.click(".thform button[type=submit]"); pg.wait_for_timeout(3000)
    assert "/t/" in pg.url and "Best Gold Star to grade?" in pg.inner_text("main"), "the new thread didn't open: " + pg.url
    assert len(sb.db["base_threads"]) == 1 and sb.db["base_threads"][0]["code"] == "bob", "the thread wasn't saved for everyone"
    tid = sb.db["base_threads"][0]["id"]
    pg.fill(".thform textarea", "Gold Star Umbreon!"); pg.click(".thform button[type=submit]"); pg.wait_for_timeout(3000)
    assert len(sb.db["thread_comments"]) == 1, "the comment wasn't saved"
    # alice sees it, upvotes, pins it as topic of the day and starts a poll
    pa = w.alice.go("hub.html#b/tb1/t/%d" % tid, 5000)
    assert "Gold Star Umbreon!" in pa.inner_text("main"), "alice doesn't see bob's comment"
    pa.click(".thbar .thup"); pa.wait_for_timeout(2000)
    assert len(sb.db["thread_votes"]) == 1, "the upvote wasn't saved"
    pa.evaluate("[...document.querySelectorAll('.thbar button')].find(b => /Pin as topic/.test(b.innerText)).click()"); pa.wait_for_timeout(2000)
    assert any(b.get("pinned") == tid for b in sb.db["bases"] if b["id"] == "tb1"), "the topic of the day wasn't pinned"
    pa.goto(pa.url.split("#")[0] + "#b/tb1/poll"); pa.wait_for_timeout(2500)
    ins = pa.query_selector_all(".thform input")
    ins[0].fill("Which era do you collect?"); ins[1].fill("Vintage"); ins[2].fill("Modern"); pa.click(".thform button[type=submit]"); pa.wait_for_timeout(3000)
    polls = [t for t in sb.db["base_threads"] if t.get("kind") == "poll"]
    assert polls, "the owner's poll wasn't created"
    # bob sees the pinned topic of the day first, votes in the poll, and his badge reflects his activity
    pg = w.bob.go("hub.html#b/tb1", 5000); pg.wait_for_timeout(1500)
    first = pg.inner_text(".thbox .thr")
    assert "TOPIC OF THE DAY" in first.upper() and "Best Gold Star" in first, "the pinned topic of the day isn't first: " + first[:120]
    pg.goto(pg.url.split("#")[0] + "#b/tb1/t/%d" % polls[0]["id"]); pg.wait_for_timeout(3000)
    pg.click(".poll .popt"); pg.wait_for_timeout(2500)
    assert len(sb.db["poll_votes"]) == 1, "bob's poll vote wasn't saved"
    pg.goto(pg.url.split("#")[0] + "#b/tb1/members"); pg.wait_for_timeout(3000)
    m = pg.inner_text("main")
    # bob: thread 5 + comment 2 + upvote received 1 + poll vote 1 = 9 points: Bronze, with the First thread badge
    assert "BRONZE · 9 PTS" in m.upper() and "First thread" in m, "bob's tiered badge is wrong: " + m[:400]
    # a non-member can't start a poll or thread: the poll page tells bob only the owner can
    pg.goto(pg.url.split("#")[0] + "#b/tb1/poll"); pg.wait_for_timeout(2000)
    assert "Only the base owner" in pg.inner_text("main"), "a member could open the poll form"
