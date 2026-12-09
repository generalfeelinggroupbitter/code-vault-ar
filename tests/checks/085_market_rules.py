TITLE = 'Market rules: last-month rule, and a higher grade never priced at or below the grade under it'
# Owner, 9 Dec 2026 21:27: "look through all the checks and reduce and concise everything ... Delete repetitive and conflicting ones".
# Runs the older checks below as one; their files stay (retired) so nothing they checked is lost.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from group import run_parts

PARTS = ['055_market_higher_grade_above_lower', '056_market_last_month_rule']


def run(w):
    run_parts(w, PARTS)
