TITLE = "Vendor list: upload, vendor %, invoice total, scan button, Buy/Sell and History"
# Owner, 12 Dec 2026 21:13: "condense the checks ... only 10 checks". One of the 10 areas; runs every part below, unchanged.
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from group import run_parts

PARTS = "087_vendor_list 215_vendor_list_history".split()   # 16 Dec 2026: 130 retired for 215 (owner OK 01:37)


def run(w):
    return run_parts(w, PARTS)
