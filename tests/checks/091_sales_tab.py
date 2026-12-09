TITLE = 'Sales tab: the scanned grade shows even with 0 sold, and source chips are short (eBay, Fanatics)'
# Owner, 9 Dec 2026 21:27: "look through all the checks and reduce and concise everything ... Delete repetitive and conflicting ones".
# Runs the older checks below as one; their files stay (retired) so nothing they checked is lost.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from group import run_parts

PARTS = ['026_own_grade_chip', '030_sales_source_label']


def run(w):
    run_parts(w, PARTS)
