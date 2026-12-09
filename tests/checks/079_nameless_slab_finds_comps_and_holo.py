TITLE = "A slab saved as 'My slab' (label not read yet) gets its label read from its photo, then its comps and holo come from the database"
# Owner, 9 Dec 2026 21:19 (his PSA Lapras Fossil 1st Edition showed "My slab", "Checking... new card · checked tonight" and no holo):
# "This card is in data base why no holo applied why no comps applied".


def run(w):
    w.bench.worker.read_label = {"grader": "PSA", "grade": "8", "cert": "68201234", "year": "1999", "set": "Pokemon Fossil", "name": "Lapras - Holo 1st Edition", "num": "10",
                                 "lines": ["1999 POKEMON FOSSIL", "LAPRAS - HOLO", "1ST EDITION", "NM-MT 8", "68201234"]}
    w.alice.add_slab("s-lapras", {"name": "My slab", "grader": "", "grade": "", "cert": ""}, info={"lines": [], "pending": True})
    pg = w.alice.go("index.html?go=vault", 9000)
    s = w.alice.saved("s-lapras")
    assert s and s["name"] != "My slab" and "Lapras" in s["name"], "the slab's label wasn't read again: " + str(s and s.get("name"))
    assert "Fossil 1st Edition Lapras" in s["info"].get("name", "") or s["info"].get("sales"), "no comps from the database: " + str({k: s["info"].get(k) for k in ("name", "pending", "verified")})
    assert not s["info"].get("pending"), "still says it's waiting for comps"
    assert len(s["info"].get("sales") or []) > 20, "the database's sales weren't applied"
    pg = w.alice.go("index.html?slab=s-lapras", 9000)   # open the slab, as the owner did
    t = pg.evaluate("(id) => window.__cvSlab(id)", "s-lapras") or {}
    assert "Checking" not in w.alice.text(), "the slab still says Checking…"
    f = (t.get("foil") or {}).get("front") or {}
    assert f.get("pattern") == "classic", "the holo isn't the database's Starlight (classic) foil: " + str(f.get("pattern")) + " / " + str(f.get("resolved"))
