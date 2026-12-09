TITLE = "Display case: a friend's @name and a slab's set line always show in full"
# Owner, 9 Dec 2026 21:27: "look through all the checks and reduce and concise everything ... Delete repetitive and conflicting ones".
# Runs the older checks below as one; their files stay (retired) so nothing they checked is lost.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from group import run_parts

PARTS = ['054_visitor_name_full', '072_display_set_line_not_cut']


def run(w):
    run_parts(w, PARTS)
