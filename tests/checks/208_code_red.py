TITLE = "Code Red: front page, Card of the Week, Picks, magazine editions, Did you know?"
# Owner, 12 Dec 2026 21:13: "condense the checks ... only 10 checks". One of the 10 areas; runs every part below, unchanged.
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from group import run_parts

PARTS = "082_code_red_front 019_card_of_week 063_picks_page_four_bands 020_magazine_editions 081_did_you_know".split()


def run(w):
    return run_parts(w, PARTS)
