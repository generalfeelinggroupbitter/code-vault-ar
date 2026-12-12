TITLE = "Your account stays yours: a new account starts empty, nothing of another account shows or uploads, crew and Code Base start empty, report and delete account, plan from the server"
# Owner, 12 Dec 2026 21:13: "condense the checks ... only 10 checks". One of the 10 areas; runs every part below, unchanged.
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from group import run_parts

PARTS = "116_crew_belongs_to_account 131_new_account_starts_clean 132_codebase_starts_empty 134_old_leftovers_cleared 110_report_and_delete_account 117_plan_from_server_first_time".split()


def run(w):
    return run_parts(w, PARTS)
