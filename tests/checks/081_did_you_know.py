TITLE = 'Did you know?: images exist, no date, bar or tiles, fits one screen with no scrolling, tap the image for another fact, light colour shades, Back clear, tile peek'
# Owner, 9 Dec 2026 21:27: "look through all the checks and reduce and concise everything ... Delete repetitive and conflicting ones".
# Runs the older checks below as one; their files stay (retired) so nothing they checked is lost.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from group import run_parts

PARTS = ['044_dyk_images_exist', '045_red_no_bar_dyk_no_date', '046_dyk_surprise_no_jump', '047_dyk_no_tiles', '049_dyk_one_screen', '050_dyk_no_fine_print', '051_dyk_tap_image_no_scroll', '052_dyk_tap_image_random', '058_dyk_back_clear_tint', '059_dyk_tile_peek', '061_dyk_light_shade_everywhere']


def run(w):
    run_parts(w, PARTS)
