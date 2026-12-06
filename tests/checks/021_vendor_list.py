"""Check 021: vendor list. list.html exists with the invoice total, vendor percentage options and upload; the display case and AR
views offer "Add to vendor list"; the service worker caches the page."""
import os

TITLE = "Vendor list: page, upload, vendor %, invoice total, add-to-list buttons, offline cache"
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def run(w):
    rd = lambda f: open(os.path.join(ROOT, f), encoding="utf-8").read()
    page, vl, sw = rd("list.html"), rd("vlist.js"), rd("sw.js")
    for need in ("INVOICE", "Upload a slab", "From my vault", "Your price", "Last "):
        assert need in page, "list.html is missing: " + need
    assert "PCTS = [70, 75, 80, 85, 90, 95]" in vl, "vendor percentage options 70 to 95"
    assert "CVList.button" in rd("case.html") or "CVList.button(" in rd("case.html"), "case.html needs the Add to vendor list button"
    assert "CVList.button" in rd("index.html"), "index.html needs the Add to vendor list button"
    assert "list.html" in sw and "vlist.js" in sw, "service worker must cache the list page"
