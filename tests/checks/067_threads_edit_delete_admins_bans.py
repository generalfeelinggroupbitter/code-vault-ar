TITLE = "Code Base: people edit or delete their own threads and comments; the owner makes admins; the owner and admins delete threads, remove and ban members (a banned member can't rejoin)"
# Owner, 9 Dec 2026 03:15: "I also want to be able to edit or delete threads as a user and owners able to make users admin to ban or delete threads and users".
A = "aaaaaaaa-0000-0000-0000-00000000000a"; B = "bbbbbbbb-0000-0000-0000-00000000000b"


def run(w):
    sb = w.bench.sb
    sb.db["bases"].append({"id": "tb3", "name": "Mod Base", "about": "", "visibility": "public", "color": "#e80012", "icon": "", "pic": "", "theme": "", "created_by": A, "created_at": 1})
    sb.db["base_members"] += [{"base_id": "tb3", "user_id": A, "code": "alice", "role": "member"}, {"base_id": "tb3", "user_id": B, "code": "bob", "role": "member"}]
    pg = w.bob.go("hub.html#b/tb3/new", 5000)
    pg.fill(".thform input", "Tpyo title"); pg.fill(".thform textarea", "first try"); pg.click(".thform button[type=submit]"); pg.wait_for_timeout(3000)
    tid = sb.db["base_threads"][-1]["id"]
    # bob edits his own thread
    pg.evaluate("[...document.querySelectorAll('.thmod button')].find(b => /Edit/.test(b.innerText)).click()"); pg.wait_for_timeout(4000)
    assert "/edit" in pg.url, "no Edit on your own thread"
    pg.fill(".thform input", "Typo title fixed"); pg.click(".thform button[type=submit]"); pg.wait_for_timeout(3000)
    assert sb.db["base_threads"][-1]["title"] == "Typo title fixed" and "edited" in pg.inner_text("main"), "the edit wasn't saved"
    # bob comments, edits and deletes his comment
    pg.fill(".thform textarea", "my comment"); pg.click(".thform button[type=submit]"); pg.wait_for_timeout(4000)
    pg.evaluate("[...document.querySelectorAll('.thcmod button')].find(b => b.innerText === 'Edit').click()"); pg.wait_for_timeout(500)
    pg.fill(".thcom textarea", "my comment, edited"); pg.evaluate("[...document.querySelectorAll('.thcom button')].find(b => b.innerText === 'Save').click()"); pg.wait_for_timeout(4000)
    assert [c for c in sb.db["thread_comments"] if c["base_id"] == "tb3"][-1]["text"] == "my comment, edited", "the comment edit wasn't saved"
    pg.evaluate("() => { const b = [...document.querySelectorAll('.thcmod button')].find(b => b.innerText === 'Delete'); b.click(); b.click(); }"); pg.wait_for_timeout(4000)
    assert not [c for c in sb.db["thread_comments"] if c["base_id"] == "tb3"], "the comment wasn't deleted"
    # the owner makes bob an admin
    pa = w.alice.go("hub.html#b/tb3/members", 5000)
    pa.evaluate("[...document.querySelectorAll('.modbtn')].find(b => /Make admin/.test(b.innerText)).click()"); pa.wait_for_timeout(4000)
    assert any(m["user_id"] == B and m.get("role") == "admin" for m in sb.db["base_members"] if m["base_id"] == "tb3"), "bob wasn't made an admin"
    # an admin gets no tools against the owner
    pg = w.bob.go("hub.html#b/tb3/members", 5000)
    assert "admin" in pg.inner_text("main").lower(), "bob's admin tag doesn't show"
    assert not pg.query_selector_all(".modbtn"), "an admin can remove or ban the owner"
    # the owner deletes bob's thread, then bans bob
    pa = w.alice.go("hub.html#b/tb3/t/%d" % tid, 5000)
    pa.evaluate("() => { const b = [...document.querySelectorAll('.thmod button')].find(b => /Delete thread/.test(b.innerText)); b.click(); b.click(); }"); pa.wait_for_timeout(4000)
    assert not any(t["id"] == tid for t in sb.db["base_threads"]), "the owner couldn't delete a member's thread"
    pa = w.alice.go("hub.html#b/tb3/members", 5000)
    pa.evaluate("() => { const b = [...document.querySelectorAll('.modbtn')].find(b => /Ban/.test(b.innerText)); b.click(); b.click(); }"); pa.wait_for_timeout(3500)
    assert any(x["user_id"] == B for x in sb.db["base_bans"]), "the ban wasn't saved"
    assert not any(m["user_id"] == B for m in sb.db["base_members"] if m["base_id"] == "tb3"), "a banned member is still in the base"
    pg = w.bob.go("hub.html#b/tb3", 5000)
    j = pg.query_selector(".acts .mini")
    if j: j.click(); pg.wait_for_timeout(4000)
    assert not any(m["user_id"] == B for m in sb.db["base_members"] if m["base_id"] == "tb3"), "a banned member could rejoin"
    pa = w.alice.go("hub.html#b/tb3/members", 5000)
    assert "Banned" in pa.inner_text("main") or "BANNED" in pa.inner_text("main"), "the owner doesn't see the banned list"
