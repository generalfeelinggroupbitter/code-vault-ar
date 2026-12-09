TITLE = 'Free scans and Subscription plans: 3 free scans, gentle pop-up to the plans, plan colours, wording, Silver/Gold start'
# Owner, 9 Dec 2026 21:27: "look through all the checks and reduce and concise everything ... Delete repetitive and conflicting ones".
# Runs the older checks below as one; their files stay (retired) so nothing they checked is lost.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from group import run_parts

PARTS = ['008_free_scans', '074_free_scans_popup_to_plans', '077_subscription_plans_colours_badges', '078_plans_vault_and_ar_wording']


def run(w):
    run_parts(w, PARTS)
