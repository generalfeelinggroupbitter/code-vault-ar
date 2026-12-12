TITLE = "Code Red: front page, Card of the Week, Picks, magazine editions, Did you know?"
# Owner, 12 Dec 2026 21:13: "condense the checks ... only 10 checks". One of the 10 areas; runs every part below, unchanged.
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from group import run_parts

PARTS = "082_code_red_front 019_card_of_week 063_picks_page_four_bands 020_magazine_editions 044_dyk_images_exist 045_red_no_bar_dyk_no_date 047_dyk_no_tiles 049_dyk_one_screen 050_dyk_no_fine_print 051_dyk_tap_image_no_scroll 052_dyk_tap_image_random 058_dyk_back_clear_tint 059_dyk_tile_peek 061_dyk_light_shade_everywhere".split()   # 21:16 repeats sweep: 081 minus 046 (its "fits one screen" is 049 and its "no jump" is 051)


def run(w):
    return run_parts(w, PARTS)
