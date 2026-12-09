TITLE = 'Poké Ball wheel: every slab shows its photo, never a black tile'
# Owner, 9 Dec 2026 21:27: "look through all the checks and reduce and concise everything ... Delete repetitive and conflicting ones".
# Runs the older checks below as one; their files stay (retired) so nothing they checked is lost.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from group import run_parts

PARTS = ['014_pokeball_wheel', '035_wheel_no_black_tiles']


def run(w):
    run_parts(w, PARTS)
