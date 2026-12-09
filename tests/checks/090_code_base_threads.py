TITLE = 'Code Base threads: members page, threads with comments and votes, polls and badges, edit/delete, admins and bans, smooth sorting, no keyboard pop-up, light red panel'
# Owner, 9 Dec 2026 21:27: "look through all the checks and reduce and concise everything ... Delete repetitive and conflicting ones".
# Runs the older checks below as one; their files stay (retired) so nothing they checked is lost.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from group import run_parts

PARTS = ['064_base_threads_members_badges', '065_chat_keyboard_not_on_scroll', '066_threads_sort_no_page_refresh', '067_threads_edit_delete_admins_bans', '068_threads_light_red_panel']


def run(w):
    run_parts(w, PARTS)
