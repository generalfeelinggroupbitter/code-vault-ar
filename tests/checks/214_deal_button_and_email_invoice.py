TITLE = "Vendor list: 'We have a deal' saves to History (with a line saying so), the invoice says it acknowledges the deal, and it can be emailed"
# Owner, 16 Dec 2026 01:34: "Change the red to We have a deal. Then the line will explain it will be saved to history. Add one tab which we
# can email the invoice ... Explain this invoice is just to show the dealings between both parties as an acknowledgment ... Make it emailable"


def run(w):
    a = w.alice
    pg = a.go("list.html", 2500)
    pg.evaluate("""() => { CVList.add({ id: 'cert-77001', name: '2000 Pokémon Neo Genesis 1st Edition Typhlosion #17/111 Holo', grader: 'CGC', grade: '10', cert: '77001', sales: [{d:'2026-11-26',g:'CGC 10',usd:11233,v:'Alt'}] }); }""")
    pg = a.go("list.html", 2500)
    t = pg.evaluate("""() => ({ save: document.getElementById('saveDeal').innerText, note: (document.querySelector('.savenote') || {}).innerText || '', ack: (document.querySelector('.ack') || {}).innerText || '', mail: !!document.getElementById('mailInv') })""")
    assert t["save"].strip() == "Save this deal to records", "the red button doesn't say Save this deal to records: " + t["save"]   # owner 01:56
    assert not t["note"], "the line under the button should be gone (owner 01:56: Remove bottom words)"
    assert "acknowledges" in t["ack"] and "both parties" in t["ack"], "the invoice doesn't say it acknowledges the deal between both parties"
    assert t["mail"], "no Email invoice button"
    img = pg.evaluate("async () => { const b = await window.__cvInv.img('INV-TEST', 100); return b ? b.size : 0; }")
    assert img > 10000, "the invoice picture wasn't made"
    txt = pg.evaluate("window.__cvInv.text('INV-TEST', 100)")
    assert "Typhlosion" in txt and "acknowledges" in txt and "TOTAL" in txt, "the emailed invoice text is missing the slab, total or acknowledgement"
    pg.evaluate("localStorage.setItem('cv.vlist.email', 'friend@example.com')")
    pg.click("#saveDeal"); pg.wait_for_timeout(1200)
    # Owner, 16 Dec 2026 01:59: "Allow me also to email again when save in history"
    pg.click("#histView .card.deal"); pg.wait_for_timeout(300)
    h = pg.evaluate("""() => { const d = document.querySelector('#histView .card.deal'); const b = [...d.querySelectorAll('button')].find(x => /Email invoice again/.test(x.innerText)); const i = d.querySelector('.hmail input'); return { btn: !!b, email: i ? i.value : null }; }""")
    assert h["btn"], "a saved deal in History has no Email invoice again button"
    assert h["email"] == "friend@example.com", "the saved deal didn't keep their email: " + str(h["email"])
    ht = pg.evaluate("window.__cvInv.hist(0)")
    assert "Typhlosion" in ht and "TOTAL" in ht and "acknowledges" in ht, "the saved deal's invoice text is incomplete"

    # Owner, 16 Dec 2026 02:03: "Can it be personalised to user?" -> CODENAME-YYMMDD-NN, counting up with each saved deal that day
    pg.evaluate("localStorage.setItem('cv.social.me', JSON.stringify({ code: 'alice' }))")
    pg.evaluate("""() => CVList.add({ id: 'cert-77002', name: 'Test Slab', grader: 'PSA', grade: '9', cert: '77002', price: 50, sales: [] })""")
    pg = a.go("list.html", 2500)
    import re as _re
    n1 = _re.search(r"[A-Z0-9]+-\d{6}-\d{2}", pg.inner_text("#inv"))
    assert n1 and n1.group(0).startswith("ALICE-"), "the invoice number isn't the member's Code Name + date + count: " + str(n1 and n1.group(0))
    pg.click("#saveDeal"); pg.wait_for_timeout(1000)
    pg.evaluate("""() => CVList.add({ id: 'cert-77003', name: 'Test Slab 2', grader: 'PSA', grade: '9', cert: '77003', price: 50, sales: [] })""")
    pg = a.go("list.html", 2500)
    n2 = _re.search(r"[A-Z0-9]+-\d{6}-\d{2}", pg.inner_text("#inv")).group(0)
    assert n2 != n1.group(0) and int(n2[-2:]) == int(n1.group(0)[-2:]) + 1, "the next deal that day didn't get the next number: " + n1.group(0) + " then " + n2
