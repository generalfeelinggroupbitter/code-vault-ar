"""Check 026: the Sales tab always shows a chip for the grade being looked at, even with 0 sales, so a PSA 9 slab with no PSA 9 sale on file
is not left looking as if the grade is missing."""
import os

TITLE = "Sales tab shows the scanned grade even with 0 sold"
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def run(w):
    s = open(os.path.join(ROOT, "market.js"), encoding="utf-8").read()
    assert "by[me] = { g: me, n: 0 }" in s, "the card's own grade needs a chip even with 0 sales"
    assert 'grade: me ? me : "all"' in s, "the Sales tab opens on the card's own grade"
    assert "Tap All to see the other grades" in s, "an empty grade must point to the other grades"
