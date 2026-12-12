TITLE = "Prices and the market box: market rules, hand-set prices, sales and live tabs, confidence bar, not-advice line, slim tabs that clear the pill"
# Owner, 12 Dec 2026 21:13: "condense the checks ... only 10 checks". One of the 10 areas; runs every part below, unchanged.
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from group import run_parts

PARTS = "084_hand_set_price 085_market_rules 086_display_market_tab 091_sales_tab 017_live_tab_never_empty 036_confidence_bar_colours 112_not_financial_advice 126_market_box_tabs_slim 127_market_box_clears_pill".split()


def run(w):
    return run_parts(w, PARTS)
