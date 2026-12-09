TITLE = 'Vendor list: page, upload, vendor %, invoice total, scan button, confidence bar, short PSA set names'
# Owner, 9 Dec 2026 21:27: "look through all the checks and reduce and concise everything ... Delete repetitive and conflicting ones".
# Runs the older checks below as one; their files stay (retired) so nothing they checked is lost.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from group import run_parts

PARTS = ['021_vendor_list', '022_pct_scan_confidence_psa_labels']


def run(w):
    run_parts(w, PARTS)
