TITLE = "Price confidence bar: High fills most of the bar in green, Moderate about half in black, Low a little in red"
# Owner, 7 Dec 2026: "when the price confidence is high the bar should lean more that side and green indications, moderate is black, low is red".
import datetime


def day(n): return (datetime.date.today() - datetime.timedelta(days=n)).isoformat()


def run(w):
    pg = w.alice.go("case.html", 3000)
    probe = """(d) => { const m = CVMarket.of(d); const c = CVMarket.confidence(m); const el = CVMarket.confBar(m); document.body.append(el);
        const f = el.querySelector('.mkconf-fill'), t = el.querySelector('.mkconf-track');
        const r = { level: c.level, w: f.getBoundingClientRect().width / t.getBoundingClientRect().width, bg: getComputedStyle(f).backgroundColor }; el.remove(); return r; }"""
    hi = pg.evaluate(probe, {"name": "Test card (1999)", "grader": "PSA", "grade": "9", "sales": [{"g": "PSA 9", "usd": u, "d": day(n), "v": "eBay"} for u, n in ((100, 5), (102, 12), (98, 20), (101, 30), (99, 40))]})
    assert hi["level"] == "High" and hi["w"] >= 0.75 and hi["bg"] == "rgb(26, 155, 75)", "High must be a long green bar: " + str(hi)
    mo = pg.evaluate(probe, {"name": "Test card (1999)", "grader": "PSA", "grade": "9", "sales": [{"g": "PSA 8", "usd": 50, "d": day(20), "v": "eBay"}]})
    assert mo["level"] == "Moderate" and 0.4 <= mo["w"] <= 0.65 and mo["bg"] == "rgb(17, 17, 17)", "Moderate must be a half black bar: " + str(mo)
    lo = pg.evaluate(probe, {"name": "Test card (1999)", "grader": "PSA", "grade": "9", "sales": [{"g": "PSA 9", "usd": 80, "d": day(300), "v": "eBay"}]})
    assert lo["level"] == "Low" and lo["w"] <= 0.35 and lo["bg"] == "rgb(209, 42, 34)", "Low must be a short red bar: " + str(lo)
