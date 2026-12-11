TITLE = 'Free scans and Subscription plans: 3 free scans (Creator unlimited), gentle pop-up to the plans, plan colours, wording, Silver/Gold start'
# Owner, 12 Dec 2026 04:22: replaces 092 (whose 008 part tested the removed owner mode) with 120 in its place.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from group import run_parts

PARTS = ['120_free_scans_and_creator', '074_free_scans_popup_to_plans', '123_plans_colours_yourplan', '124_plans_wording_creator']


def run(w):
    run_parts(w, PARTS)
