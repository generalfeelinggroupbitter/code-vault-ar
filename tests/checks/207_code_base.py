TITLE = "Code Base: friends' collections, threads with comments, votes, photos and moderation, abuse filter, base picture on the first try"
# Owner, 12 Dec 2026 21:13: "condense the checks ... only 10 checks". One of the 10 areas; runs every part below, unchanged.
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from group import run_parts

PARTS = "006_codebase_friend_collection 090_code_base_threads 096_thread_photos 097_thread_photos_small_tap_to_expand 113_abuse_filter 136_base_picture_first_try".split()


def run(w):
    return run_parts(w, PARTS)
