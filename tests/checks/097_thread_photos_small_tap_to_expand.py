TITLE = "Thread photos show as small thumbnails; tapping one opens it big inside the app, and ✕ closes it"
# Owner, 10 Dec 2026 13:06: "The photo ... should be small for people to click in and it expands".
A = "aaaaaaaa-0000-0000-0000-00000000000a"; B = "bbbbbbbb-0000-0000-0000-00000000000b"


def run(w):
    sb = w.bench.sb; u = "https://example.supabase.co/storage/v1/object/public/gallery/" + B + "/threads/x.jpg"
    sb.files["gallery/" + B + "/threads/x.jpg"] = (open("slabs/dark-charizard-front.jpg", "rb").read(), "image/jpeg")
    sb.db["bases"].append({"id": "tb8", "name": "Thumb Base", "about": "", "visibility": "public", "color": "#e80012", "icon": "", "pic": "", "theme": "", "created_by": A, "created_at": 1})
    sb.db["base_members"] += [{"base_id": "tb8", "user_id": A, "code": "alice"}, {"base_id": "tb8", "user_id": B, "code": "bob"}]
    src = w.bench.sb_url if hasattr(w.bench, "sb_url") else None
    pg = w.bob.go("hub.html#b/tb8/new", 5000)
    import os, tempfile
    from PIL import Image
    p = os.path.join(tempfile.gettempdir(), "cv_t3.jpg"); Image.new("RGB", (3000, 2000), (180, 40, 60)).save(p)
    pg.fill(".thform input", "Thumbs"); pg.set_input_files(".picadd input[type=file]", [p, p]); pg.wait_for_timeout(2000)
    pg.click(".thform button[type=submit]"); pg.wait_for_timeout(4000)
    imgs = pg.query_selector_all(".thpics img")
    assert len(imgs) == 2, "the thread's photos don't show"
    box = imgs[0].bounding_box()
    assert box and box["width"] <= 100 and box["height"] <= 100, "the photos aren't small thumbnails: " + str(box)
    imgs[0].click(); pg.wait_for_timeout(500)
    v = pg.query_selector("#picView img")
    assert v and v.bounding_box()["width"] > 300, "tapping a photo doesn't open it big"
    assert "1 / 2" in pg.inner_text("#picView"), "the big view doesn't say which photo it is"
    pg.click("#picView button"); pg.wait_for_timeout(300)
    assert not pg.query_selector("#picView"), "✕ doesn't close the big view"
