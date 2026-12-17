# Owner, 17 Dec 2026 15:23: "change basic to free 10 scans and you can move up those tiers ... change it everywhere on the app" (Plus 50 scans and 50 slabs). Copy of 123_plans_colours_yourplan.py with the new numbers.
TITLE = "(12 Dec: Your plan box) " + "Code Name › 'Subscription plans': each plan has its own colour and highlights what it adds; Plus starts you at Silver and Unlimited at Gold in every base"
# Owner, 9 Dec 2026 17:55: "plus gets you to silver and then joining unlimited gets you to gold right away";
# "highlight the difference in another color for the different plans"; 17:56: "just call it subscription plans",
# 18:01: "Say crack the hidden code"; "You are on plus plan, just like that", "for the plus plan ... a slight pink tone to it instead of white".
A = "aaaaaaaa-0000-0000-0000-00000000000a"; B = "bbbbbbbb-0000-0000-0000-00000000000b"


def run(w):
    # start from a plain Free bob (earlier checks may have left bob on Creator/Unlimited or without his Code Name)
    sb = w.bench.sb; sb.db["code_redemptions"] = [r for r in sb.db.setdefault("code_redemptions", []) if r.get("user_id") != w.bob.uid]
    pg0 = w.bob.go("tests/blank.html", 300)
    pg0.evaluate("['cv.plan','cv.planUntil','cv.planCheck','cv.ref'].forEach((k) => localStorage.removeItem(k)); const me = JSON.parse(localStorage.getItem('cv.social.me') || '{}'); me.code = 'bob'; me.onboarded = true; localStorage.setItem('cv.social.me', JSON.stringify(me));")
    pg = w.bob.go("hub.html#me", 3500)
    row = pg.query_selector(".setrow.planrow")
    assert row and "Subscription plans" in row.inner_text(), "the Code Name row isn't called 'Subscription plans'"
    row.click(); pg.wait_for_timeout(800)
    assert pg.inner_text("main h2") == "Subscription plans", "the page title isn't 'Subscription plans'"
    assert "Crack the hidden code" in pg.inner_text("main"), "the page doesn't say 'Crack the hidden code'"
    st = pg.inner_text("main .yourplan b")   # 12 Dec 2026 (owner): the plan line became a "Your plan" box
    assert st.strip() == "Free", "the Your plan box should just say the plan: " + repr(st)
    rgb = pg.evaluate("getComputedStyle(document.querySelector('.plan.p-plus')).backgroundImage")
    import re
    cols = [tuple(map(int, m)) for m in re.findall(r"rgb\((\d+), (\d+), (\d+)\)", rgb)]
    assert cols and all(r >= 240 and r - b >= 8 and r - g >= 8 for r, g, b in cols), "the Plus card isn't a slight pink: " + rgb
    hl = {k: pg.evaluate("[...document.querySelectorAll('.plan.p-%s li.hl')].map(e => [e.textContent, getComputedStyle(e).color])" % k) for k in ("plus", "unlimited")}
    assert any("50 scans" in t for t, _ in hl["plus"]) and any("Silver" in t for t, _ in hl["plus"]), "Plus doesn't highlight what it adds: " + str(hl["plus"])
    assert any("Unlimited scans" in t for t, _ in hl["unlimited"]) and any("Gold" in t for t, _ in hl["unlimited"]), "Unlimited doesn't highlight what it adds: " + str(hl["unlimited"])
    assert hl["plus"][0][1] != hl["unlimited"][0][1], "Plus and Unlimited highlight in the same colour"
    bg = pg.evaluate("['free','plus'].map(k => getComputedStyle(document.querySelector('.plan.p-' + k)).backgroundImage)")
    assert bg[0] != bg[1], "Plus doesn't have its own colour"
    # badges: Unlimited jumps to Gold, Plus to Silver
    sb = w.bench.sb
    sb.db["bases"].append({"id": "tb7", "name": "Plan Base", "about": "", "visibility": "public", "color": "#e80012", "icon": "", "pic": "", "theme": "", "created_by": A, "created_at": 1})
    sb.db["base_members"] += [{"base_id": "tb7", "user_id": A, "code": "alice"}, {"base_id": "tb7", "user_id": B, "code": "bob"}]
    for plan, tier in (("unlimited", "GOLD"), ("plus", "SILVER")):
        pg.evaluate("localStorage.setItem('cv.plan', '%s')" % plan)
        pg = w.bob.go("hub.html#b/tb7/members", 5000)
        m = pg.inner_text("main").upper()
        assert tier in m, "on " + plan + " bob doesn't start at " + tier + ": " + m[:300]
    pg.evaluate("localStorage.removeItem('cv.plan')")
