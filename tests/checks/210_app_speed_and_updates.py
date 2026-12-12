TITLE = "App speed and updates: pages open from the phone's copy, a new version keeps it and shows at once"
# Owner, 12 Dec 2026 21:13: "condense the checks ... only 10 checks". One of the 10 areas; runs every part below, unchanged.
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from group import run_parts

PARTS = "093_app_speed_and_updates".split()


def run(w):
    return run_parts(w, PARTS)
