TITLE = "Sales tab: the source chip is short and clean (eBay, Fanatics), never 'Alt-repo...'"
# Owner, 7 Dec 2026: the Alt-reported label at the side of each sale was messy.
def run(w):
    pg = w.alice.go("case.html", 3000)
    out = pg.evaluate("""(() => { const h = document.createElement('div'); const d = { grader: 'PSA', grade: '8', sales: [
      { g: 'PSA 8', usd: 13670, d: '2026-03-24', v: 'Alt-reported eBay (auction)' },
      { g: 'PSA 8', usd: 2640, d: '2023-10-15', v: 'Alt-reported PWCC/Fanatics Collect (auction)' }] };
      CVMarket.salesView(h, d, 'x'); return h.innerText; })()""")
    assert "Alt-report" not in out, "label still shows Alt-reported: " + out[:200]
    assert "eBay" in out and "Fanatics" in out, "clean labels missing: " + out[:200]
