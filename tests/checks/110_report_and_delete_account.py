TITLE = "Report a thread, a comment and a person (saved for review, reason picked from a list); Code Name has Delete my account, which takes two steps and removes the account and everything on the phone"
# Owner, 11 Dec 2026 14:33: "add that in the profile area and a report button for post ... add that at the profile part as well" (Apple needs both).
A = "aaaaaaaa-0000-0000-0000-00000000000a"; B = "bbbbbbbb-0000-0000-0000-00000000000b"


def run(w):
    sb = w.bench.sb
    sb.db["bases"].append({"id": "rb1", "name": "Report Base", "about": "", "visibility": "public", "color": "#e80012", "icon": "", "pic": "", "theme": "", "created_by": A, "created_at": 1})
    sb.db["base_members"] += [{"base_id": "rb1", "user_id": A, "code": "alice"}, {"base_id": "rb1", "user_id": B, "code": "bob"}]
    pg = w.bob.go("hub.html#b/rb1/new", 5000)
    pg.fill(".thform input", "Selling cheap"); pg.fill(".thform textarea", "DM me"); pg.click(".thform button[type=submit]"); pg.wait_for_timeout(3000)
    pg.fill(".thcoms .thform textarea", "Real deal"); pg.click(".thcoms .thform button[type=submit]"); pg.wait_for_timeout(2500)
    assert not pg.query_selector(".thpost .reportbtn, .card .thmod .reportbtn"), "you can report your own thread"
    tid = sb.db["base_threads"][-1]["id"]
    # alice reports bob's thread and comment
    pa = w.alice.go("hub.html#b/rb1/t/%s" % tid, 5000)
    btns = pa.query_selector_all(".reportbtn")
    assert len(btns) >= 2, "no Report on someone else's thread and comment: %d" % len(btns)
    btns[0].click(); pa.wait_for_timeout(300)
    assert "Report this thread" in pa.inner_text("#sheetIn"), "the report sheet doesn't open"
    pa.click("#sheetIn .repwhy >> nth=0"); pa.wait_for_timeout(800)
    pa.query_selector_all(".reportbtn")[1].click(); pa.wait_for_timeout(300); pa.click("#sheetIn .repwhy >> nth=1"); pa.wait_for_timeout(800)
    rep = sb.db.get("reports", [])
    kinds = sorted(r["kind"] for r in rep)
    assert kinds == ["comment", "thread"], "reports weren't saved: " + str(rep)
    assert all(r["about_code"] == "bob" and r["reason"] for r in rep), "a report is missing who or why: " + str(rep)
    # report a person from their profile
    pa = w.alice.go("hub.html#@bob", 5000)
    pa.click(".reportbtn"); pa.wait_for_timeout(300)
    assert "Report @bob" in pa.inner_text("#sheetIn"), "no Report on a profile"
    pa.click("#sheetIn .repwhy >> nth=2"); pa.wait_for_timeout(800)
    assert any(r["kind"] == "person" for r in sb.db["reports"]), "the person report wasn't saved"
    # bob deletes his account
    pb = w.bob.go("hub.html#me", 5000)
    pb.click(".delacct"); pb.wait_for_timeout(200)
    assert "can't be undone" in pb.inner_text(".delbox"), "deleting doesn't warn first"
    pb.click(".delbox .danger"); pb.wait_for_timeout(300)
    assert B not in sb.db.get("deleted_accounts", []), "one tap deleted the account"
    pb.click(".delbox .danger"); pb.wait_for_timeout(2500)
    assert B in sb.db.get("deleted_accounts", []), "the account wasn't deleted"
    assert not any(t.get("user_id") == B for t in sb.db["base_threads"]), "bob's threads are still there"
