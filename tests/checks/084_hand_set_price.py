TITLE = 'Hand-set prices: Disco Charizard CGC AU about $23,100 with no recent sale, also on the real slab; a real recent sale wins'
# Owner, 9 Dec 2026 21:27: "look through all the checks and reduce and concise everything ... Delete repetitive and conflicting ones".
# Runs the older checks below as one; their files stay (retired) so nothing they checked is lost.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from group import run_parts

PARTS = ['033_hand_set_price', '034_hand_set_matches_slab']


def run(w):
    run_parts(w, PARTS)
