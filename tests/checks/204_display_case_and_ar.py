TITLE = "Display case and AR: your and a friend's slabs, holo, Poke Ball wheel, nothing cut off, shortcuts, guide, AR for own and friend's slabs, sharp AR photos"
# Owner, 12 Dec 2026 21:13: "condense the checks ... only 10 checks". One of the 10 areas; runs every part below, unchanged.
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from group import run_parts

PARTS = "003_display_own 004_display_friend 002_ar_own_slabs 005_ar_friend 070_disco_colour_softer 083_holo_rules 088_pokeball_wheel 089_nothing_cut_off 104_shortcuts_open_on_tap 105_add_slab_shortcut 106_guide_covers_main_screen 108_wheel_one_row_and_market_info 109_wheel_tip_fits 135_ar_photo_full_sharpness".split()


def run(w):
    return run_parts(w, PARTS)
