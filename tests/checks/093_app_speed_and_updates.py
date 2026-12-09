TITLE = "App speed and updates: pages open from the phone's copy, a new version keeps that copy, and new versions show at once"
# Owner, 9 Dec 2026 21:27: "look through all the checks and reduce and concise everything ... Delete repetitive and conflicting ones".
# Runs the older checks below as one; their files stay (retired) so nothing they checked is lost.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from group import run_parts

PARTS = ['062_pages_open_from_phone_copy', '069_update_keeps_phone_copy', '080_new_version_loads_at_once']


def run(w):
    run_parts(w, PARTS)
