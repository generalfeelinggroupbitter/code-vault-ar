TITLE = "A slab the database can't place (named 'My slab', only part of its label read) has its label read again, then gets its comps and holo"
# Owner, 9 Dec 2026 21:47, after the 21:23 fix: "I still don't have my Lapras comps or holo pattern" (his slab had only part of its label read, so the re-read was skipped).


def run(w):
    w.bench.worker.read_label = {"grader": "PSA", "grade": "8", "cert": "68201239", "year": "1999", "set": "Pokemon Fossil", "name": "Lapras - Holo 1st Edition", "num": "10",
                                 "lines": ["1999 POKEMON FOSSIL", "LAPRAS - HOLO", "1ST EDITION", "NM-MT 8", "68201239"]}
    w.alice.add_slab("s-lapras2", {"name": "My slab", "grader": "PSA", "grade": "", "cert": ""}, info={"lines": ["PSA", "GE"], "pending": True})
    w.alice.go("index.html?slab=s-lapras2", 9000)
    t = w.alice.page.evaluate("(id) => window.__cvSlab(id)", "s-lapras2") or {}
    s = w.alice.saved("s-lapras2")
    assert s and "Lapras" in s.get("name", ""), "the label wasn't read again: " + str(s and s.get("name"))
    assert not s["info"].get("pending") and len(s["info"].get("sales") or []) > 20, "no comps from the database: pending=" + str(s["info"].get("pending"))
    f = (t.get("foil") or {}).get("front") or {}
    assert f.get("pattern") == "classic", "the holo isn't the database's Starlight (classic) foil: " + str(f.get("pattern"))
    w.bench.worker.read_label = None
