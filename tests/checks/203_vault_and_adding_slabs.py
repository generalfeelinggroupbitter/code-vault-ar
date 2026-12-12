TITLE = "Vault and adding slabs: old and new slabs, photos, delete, add-slab page, label reading, comps found, no duplicates"
# Owner, 12 Dec 2026 21:13: "condense the checks ... only 10 checks". One of the 10 areas; runs every part below, unchanged.
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from group import run_parts

PARTS = "001_vault_page_old_and_new 007_vault_list_thumbnails 011_checking_not_no_comps 012_delete_slab 057_add_slab_full_page_crop 094_slab_with_partial_label_finds_comps 095_add_slab_grey_until_read 107_no_duplicate_slab".split()


def run(w):
    return run_parts(w, PARTS)
