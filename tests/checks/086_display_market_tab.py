TITLE = 'Display Market tab: only the top price, vendor price only in Scan & Check, AR and vendor-list buttons at the bottom, Red tab in red'
# Owner, 9 Dec 2026 21:27: "look through all the checks and reduce and concise everything ... Delete repetitive and conflicting ones".
# Runs the older checks below as one; their files stay (retired) so nothing they checked is lost.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from group import run_parts

PARTS = ['038_market_top_vendor_only_scan', '039_ar_and_list_buttons_red_tab']


def run(w):
    run_parts(w, PARTS)
