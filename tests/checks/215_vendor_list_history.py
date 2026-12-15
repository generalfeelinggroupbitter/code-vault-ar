TITLE = "(16 Dec 2026 copy of 130, We have a deal wording) Vendor list: Buy/Sell deals; Save keeps the invoice under a History tab (date, slabs, prices, total) and starts a fresh list"
# Owner, 12 Dec 2026 17:35: "Can I have a history tab also at a vendor list whereby people can see what they have bought after they have pressed save?"


def run(w):
    pg = w.bob.go("list.html", 2500)
    pg.evaluate("""localStorage.removeItem('cv.vlist.history'); localStorage.setItem('cv.vlist', JSON.stringify([
      {id:'t1', name:'Lugia Neo Genesis', grader:'PSA', grade:'9', cert:'111', price:500, sales:[]},
      {id:'t2', name:'Pikachu Vending', grader:'PSA', grade:'10', cert:'222', price:250, sales:[]}]));""")
    pg = w.bob.go("list.html", 2500)
    assert pg.query_selector("#tabHist"), "the vendor list has no History tab"
    pg.click("#saveDeal"); pg.wait_for_timeout(1200)
    assert pg.is_visible("#histView") and not pg.is_visible("#listView"), "after saving, the History tab isn't showing"
    h = pg.inner_text("#histView")
    assert "$750" in h and "2 slabs" in h and "Bought" in h, "the saved deal doesn't show its total and slab count: " + h[:300]
    pg.click("#histView .deal"); pg.wait_for_timeout(300)
    h = pg.inner_text("#histView")
    assert "Lugia Neo Genesis" in h and "$500" in h and "Cert 222" in h, "opening the deal doesn't list its slabs and prices: " + h[:400]
    assert pg.evaluate("JSON.parse(localStorage.getItem('cv.vlist') || '[]').length") == 0, "the list wasn't cleared after saving the deal"
    assert "History (1)" in pg.inner_text("#tabHist"), "the History tab doesn't count the saved deal"
    pg = w.bob.go("list.html#history", 2500)   # still there after reopening
    assert pg.is_visible("#histView") and "Lugia" in pg.content(), "the saved deal is gone after reopening the page"
    pg.click("#tabList"); pg.wait_for_timeout(300)
    assert pg.is_visible("#listView"), "the List tab doesn't switch back"
    # 12 Dec 17:54 (owner: "add a tab to show buy or sell"): a sale is saved as Sold, and History filters Bought / Sold
    pg.evaluate("localStorage.setItem('cv.vlist', JSON.stringify([{id:'t3', name:'Mewtwo Promo', grader:'PSA', grade:'10', price:300, sales:[]}]))")
    pg = w.bob.go("list.html", 2500)
    pg.click('#dealKind button[data-kind="sell"]'); pg.wait_for_timeout(200)
    assert "sale" in pg.inner_text(".savenote"), "picking I'm selling doesn't change the line under We have a deal"   # 16 Dec 2026: the button says "We have a deal" (owner)
    pg.click("#saveDeal"); pg.wait_for_timeout(1200)
    f = pg.inner_text("#histFilter")
    assert "All (2)" in f and "Bought (1)" in f and "Sold (1)" in f, "History doesn't count bought and sold deals: " + f
    pg.click('#histFilter button[data-f="sell"]'); pg.wait_for_timeout(200)
    h = pg.inner_text("#histView")
    assert "$300" in h and "$750" not in h, "the Sold filter doesn't show only the sale: " + h[:300]
