TITLE = "Scans, plans and invites: 10 free scans, Creator unlimited, plans page wording and colours (Plus 50 scans and 50 slabs), scans badge, invite friends"
# Owner, 17 Dec 2026 15:23: "change basic to free 10 scans and you can move up those tiers ... change it everywhere on the app". Replaces 206 (3 free scans, Plus 15) as one of the 10 area checks.
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from group import run_parts

PARTS = "217_free_10_scans_and_creator 218_free_scans_popup_at_10 219_plans_colours_plus_50 220_plans_wording_10_and_50 125_badge_hides_when_server_says_creator 128_invite_friends".split()


def run(w):
    return run_parts(w, PARTS)
