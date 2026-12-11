TITLE = "Wherever a slab's price shows (display case and vault), a line says it's from past sales, for information only, not financial advice; the website says it too"
# Owner, 11 Dec 2026 15:01: "say anywhere that this is not financial advice ... the data we collected is just purely for" information.
import os


def run(w):
    w.alice.add_slab("s-nfa", {"name": "Lapras", "grader": "PSA", "grade": "10", "cert": "49999998"},
                     {"sales": [{"g": "PSA 10", "usd": 120, "d": "2026-12-01", "v": "eBay"}]})
    pg = w.alice.go("case.html", 7000)
    pg.click("#ballBtn"); pg.wait_for_timeout(1200)
    pg.evaluate("[...document.querySelectorAll('#wheelItems .w-item')].find(b => (b._name || '').includes('Lapras')).focus()")
    pg.keyboard.press("Enter"); pg.wait_for_timeout(1500)
    t = pg.evaluate("window.__cvOpen('value')")
    assert "not financial advice" in t, "the display case price has no 'not financial advice' line"
    root = os.path.join(os.path.dirname(__file__), "..", "..")
    for f in ("index.html", "support.html", "terms.html"):
        assert "financial advice" in open(os.path.join(root, "site", f)).read(), "site/" + f + " doesn't say it's not financial advice"
    assert "CVMarket.nfaLine" in open(os.path.join(root, "index.html")).read(), "the vault slab page has no 'not financial advice' line"
