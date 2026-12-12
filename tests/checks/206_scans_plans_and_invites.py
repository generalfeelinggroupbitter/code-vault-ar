TITLE = "Scans, plans and invites: 3 free scans, Creator unlimited, plans page wording and colours, scans badge, invite friends"
# Owner, 12 Dec 2026 21:13: "condense the checks ... only 10 checks". One of the 10 areas; runs every part below, unchanged.
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from group import run_parts

PARTS = "120_free_scans_and_creator 121_free_scans_plans_group 123_plans_colours_yourplan 124_plans_wording_creator 125_badge_hides_when_server_says_creator 128_invite_friends".split()


def run(w):
    return run_parts(w, PARTS)
