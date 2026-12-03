TITLE = "Vault list: every slab's photo shows (no blank thumbnails), with its value"


def run(w):
    pg = w.alice.go("index.html?go=vault", 6000)
    rows = pg.evaluate("[...document.querySelectorAll('.vt:not(.add)')].map(t => ({ name: (t.querySelector('b')||{}).innerText || '', w: (t.querySelector('.ph img')||{}).naturalWidth || 0, val: (t.querySelector('.val')||{}).innerText || '' }))")
    assert rows, "vault list is empty"
    blank = [r["name"] for r in rows if not r["w"]]
    assert not blank, "blank thumbnails: " + ", ".join(blank)
    for want in ("Charizard", "Milotic"):
        r = next((r for r in rows if want in r["name"]), None)
        assert r, want + " missing from the vault list"
        assert r["val"] and "pending" not in r["val"].lower(), want + " shows no value in the vault list (" + r["val"] + ")"
