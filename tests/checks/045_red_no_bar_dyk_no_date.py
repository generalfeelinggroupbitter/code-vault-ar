TITLE = "Code Red: no bottom tab bar; Did you know? posts show no date (a fact game: tap the image for another)"
# Owner, 8 Dec 2026 03:13-03:14.
import re


def run(w):
    pg = w.alice.go("hub.html#red", 8000)
    assert pg.evaluate("document.querySelectorAll('.cwbar2').length") == 0, "the Code Red bottom tab bar must be gone"
    pg.evaluate("[...document.querySelectorAll('.cwpic')].find(b => /Did you know/.test(b.innerText)).click()"); pg.wait_for_timeout(2000)
    small = pg.evaluate("(document.querySelector('.cwdyk small') || {}).textContent || ''")
    assert small and not re.search(r"\b(19|20)\d\d\b|\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\b", small), "no date on a Did you know? post: " + small
    assert pg.evaluate("!!document.querySelector('.cwdykslot .cwdykph[role=button]')"), "the tappable image is missing"
