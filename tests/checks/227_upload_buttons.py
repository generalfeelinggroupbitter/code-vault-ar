TITLE = "Upload is tappable: the scanner's Photo and Upload buttons take a real finger tap (the see-through guide bar no longer lets taps fall through), and the main display has an Upload shortcut to the vendor list"
# Owner, 21 Dec 2026 02:30: "I can't click on the upload button for scans, add one as an option in the main display top options and one in scans"


def run(w):
    a = w.alice
    pg = a.go("index.html?go=scan", 5000)
    hit = pg.evaluate("""() => ['realUp', 'realPhoto'].map((id) => { const b = document.getElementById(id), r = b.getBoundingClientRect(), e = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2); return id + ':' + (e && (e === b || b.contains(e))); })""")
    assert all(h.endswith("true") for h in hit), "a finger tap on the scanner's buttons lands on the camera instead: " + str(hit)
    with pg.expect_file_chooser(timeout=5000):
        pg.locator("#realPhoto").click()
    pg.locator("#realUp").click()
    pg.wait_for_url("**/list.html?upload=1**", timeout=8000)
    pg = a.go("case.html", 5000)
    if pg.locator("#scToggle").is_visible(): pg.locator("#scToggle").click(); pg.wait_for_timeout(400)
    up = pg.locator('#shortBar [data-sc="upload"]')
    assert up.count() == 1 and up.is_visible(), "there's no Upload shortcut at the top of the main display"
    assert "list.html?upload=1" in (up.get_attribute("href") or ""), "the Upload shortcut doesn't open the vendor list upload"
