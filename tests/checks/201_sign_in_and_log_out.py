TITLE = "Sign in and log out: Google, Apple and Face ID, remember me, stay signed in, log out, unique Code Names, legal links, settings account row"
# Owner, 12 Dec 2026 21:13: "condense the checks ... only 10 checks". One of the 10 areas; runs every part below, unchanged.
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from group import run_parts

PARTS = "010_pages_load_clean 111_legal_links 114_remember_me 115_log_out 118_stay_signed_in 119_code_name_unique 122_face_id_login 129_signin_page_apple_and_slabs 133_settings_account_row_fits".split()


def run(w):
    return run_parts(w, PARTS)
