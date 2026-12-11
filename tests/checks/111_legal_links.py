TITLE = "Apple-ready wording: the log-in screen says you agree to the Terms and Privacy policy; Code Name and the plans page link to Terms, Privacy and Support; the plans page explains auto-renew; the website has a Terms page with zero tolerance for abuse"
# Owner, 11 Dec 2026 14:56: "Check through all your wording and make sure Apple is going to be very happy about this."
import os


def run(w):
    root = os.path.join(os.path.dirname(__file__), "..", "..")
    terms = open(os.path.join(root, "site", "terms.html")).read()
    for need in ("no tolerance for objectionable content or abusive users", "Report", "renews automatically", "not financial advice".replace("not", "aren't") if False else "financial advice", "Delete my account", "Standard End User License Agreement"):
        assert need in terms, "terms page is missing: " + need
    for f in ("index.html", "privacy.html", "support.html", "terms.html"):
        assert 'href="terms.html"' in open(os.path.join(root, "site", f)).read(), f + " doesn't link to the Terms page"
    priv = open(os.path.join(root, "site", "privacy.html")).read()
    assert "Delete my account" in priv and "backed up privately" in priv, "privacy page doesn't explain in-app deletion and the vault backup"
    pg = w.alice.go("hub.html#me", 5000)
    links = pg.evaluate("[...document.querySelectorAll('.legal a')].map(a => a.href)")
    assert any(l.endswith("/terms") for l in links) and any(l.endswith("/privacy") for l in links), "Code Name has no Terms / Privacy links: " + str(links)
    pg = w.alice.go("hub.html#me/plans", 5000)
    t = pg.inner_text("main") if pg.query_selector("main") else pg.inner_text("body")
    assert "renew automatically" in t, "the plans page doesn't explain auto-renew"
    assert pg.query_selector(".legal a[href$='/terms']"), "the plans page has no Terms link"
    html = open(os.path.join(root, "case.html")).read()
    assert 'class="glegal"' in html and "crackthehiddencode.com/terms" in html, "the log-in screen doesn't mention the Terms"
