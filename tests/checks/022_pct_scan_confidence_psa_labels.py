"""Check 022: vendor list has a Scan button and no Auto pill, a % pill overrides a typed price; the market tabs show the
price-confidence bar; PSA's shortened set names ("CLASH/BLUE SKY") still match the database (Gold Star Rayquaza)."""
import os

TITLE = "Vendor list scan button and % toggle, confidence bar, PSA short set names match"
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def run(w):
    rd = lambda f: open(os.path.join(ROOT, f), encoding="utf-8").read()
    page, mk = rd("list.html"), rd("market.js")
    assert 'id="scanGo"' in page and "go=scan" in page, "list.html needs a Scan button beside Upload"
    assert '"Auto "' not in page, "the Auto percentage pill was removed"
    assert "pct: p, price: 0" in page, "picking a % must replace a typed price"
    assert "confBar" in mk and "Price confidence" in mk, "market.js needs the confidence bar"
    assert "confBar" in rd("case.html") and "confBar" in rd("index.html") and "confBar" in page, "confidence bar on every market view"
    for f in ("index.html", "case.html", "foil.js", "list.html"):
        assert "tw.indexOf" in rd(f), f + " must accept PSA's shortened set names"
