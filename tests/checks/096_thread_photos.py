TITLE = "Code Base threads take photos: up to 4 on a thread and 2 on a comment, shrunk on the phone first (1280 px max, small files), shown on the thread, its comments and the thread list"
# Owner, 10 Dec 2026 12:30: "Can we make sure users can upload photos in the threads too" and "make sure it's not as high res so the files wouldn't be too big".
import io, os, tempfile
from PIL import Image

A = "aaaaaaaa-0000-0000-0000-00000000000a"; B = "bbbbbbbb-0000-0000-0000-00000000000b"


def big_photo(name, colour):
    p = os.path.join(tempfile.gettempdir(), name); im = Image.new("RGB", (4032, 3024), colour)
    for x in range(0, 4032, 64): im.paste((255 - colour[0], 120, 30), (x, 0, x + 20, 3024))   # some detail, so the file isn't trivially small
    im.save(p, quality=95); return p


def run(w):
    sb = w.bench.sb
    sb.db["bases"].append({"id": "tb9", "name": "Photo Base", "about": "", "visibility": "public", "color": "#e80012", "icon": "", "pic": "", "theme": "", "created_by": A, "created_at": 1})
    sb.db["base_members"] += [{"base_id": "tb9", "user_id": A, "code": "alice"}, {"base_id": "tb9", "user_id": B, "code": "bob"}]
    p1, p2 = big_photo("cv_t1.jpg", (200, 30, 40)), big_photo("cv_t2.jpg", (30, 90, 200))
    before = set(sb.files)
    pg = w.bob.go("hub.html#b/tb9/new", 5000)
    pg.fill(".thform input", "My new grails"); pg.fill(".thform textarea", "Just landed these.")
    pg.set_input_files(".picadd input[type=file]", [p1, p2]); pg.wait_for_timeout(2500)
    assert len(pg.query_selector_all(".picadd .pv img")) == 2, "the two photos don't show before posting"
    pg.click(".thform button[type=submit]"); pg.wait_for_timeout(4000)
    t = sb.db["base_threads"][-1]
    assert t["title"] == "My new grails" and len(t.get("pics") or []) == 2, "the thread wasn't saved with its 2 photos: " + str(t.get("pics"))
    new = [k for k in sb.files if k not in before]
    assert len(new) == 2 and all(k.startswith("gallery/" + B + "/threads/") for k in new), "photos weren't stored in the poster's own gallery folder: " + str(new)
    for k in new:
        b = sb.files[k][0]; im = Image.open(io.BytesIO(b))
        assert max(im.size) <= 1280, "a photo was stored too big: " + str(im.size)
        assert len(b) < 400_000, "a photo file is too large: %d bytes" % len(b)
    assert len(pg.query_selector_all(".thpost .thpics img, .thpics img")) >= 2, "the photos don't show on the thread"
    # a comment with one photo
    pg.set_input_files(".thcoms .picadd input[type=file]", [p1]); pg.wait_for_timeout(2000)
    pg.fill(".thcoms .thform textarea", "Close-up"); pg.click(".thcoms .thform button[type=submit]"); pg.wait_for_timeout(3500)
    c = sb.db["thread_comments"][-1]
    assert c["text"] == "Close-up" and len(c.get("pics") or []) == 1, "the comment wasn't saved with its photo: " + str(c)
    assert pg.query_selector(".thcom .thpics img"), "the comment's photo doesn't show"
    # alice sees the photos, and the list says there are photos
    pg2 = w.alice.go("hub.html#b/tb9", 5000)
    assert "2 photos" in pg2.inner_text("main"), "the thread list doesn't show it has photos"
    pg2 = w.alice.go("hub.html#b/tb9/t/" + str(t["id"]), 5000)
    assert len(pg2.query_selector_all(".thpics img")) >= 3, "a friend doesn't see the thread and comment photos"
