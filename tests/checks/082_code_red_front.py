TITLE = 'Code Red front page: three centred tiles and a swipeable hero, with no Code Base / Code Name tabs at the top'
# Owner, 9 Dec 2026 21:27: "look through all the checks and reduce and concise everything ... Delete repetitive and conflicting ones".
# Runs the older checks below as one; their files stay (retired) so nothing they checked is lost.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from group import run_parts

PARTS = ['040_red_three_tiles_swipe_hero', '053_red_no_codebase_tabs', '060_red_tiles_centred']


def run(w):
    run_parts(w, PARTS)
