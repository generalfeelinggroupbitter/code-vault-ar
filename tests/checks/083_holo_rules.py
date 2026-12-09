TITLE = "Holo follows the card: set rules (Base/Jungle/Fossil classic, Neo cosmos, Gold Star cosmos, older sets cosmos), and a saved slab takes the database's holo, even one saved as 'My slab'"
# Owner, 9 Dec 2026 21:27: "look through all the checks and reduce and concise everything ... Delete repetitive and conflicting ones".
# Runs the older checks below as one; their files stay (retired) so nothing they checked is lost.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from group import run_parts

PARTS = ['018_holo_pattern_by_set', '024_gold_star_cosmos_rule', '025_older_holo_cosmos_fallback', '073_saved_slab_takes_db_foil', '079_nameless_slab_finds_comps_and_holo']


def run(w):
    run_parts(w, PARTS)
