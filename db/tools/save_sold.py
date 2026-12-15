#!/usr/bin/env python3
"""ONE command to save a Sold Reader batch (16 Dec 2026). Put the take() text in /tmp/sold.txt, then:
   python3 db/tools/save_sold.py
   Saves (apply_sold.py), commits and pushes. If the Miner pushed at the same time and files clash, it keeps their files,
   joins the two logs, and saves the batch again on top (saving twice adds nothing), so no sale is lost or doubled."""
import subprocess, sys
R = lambda *a: subprocess.run(list(a), capture_output=True, text=True)
GIT = ["git", "-c", "user.name=Claude", "-c", "user.email=noreply@anthropic.com"]
def apply():
    a = R(sys.executable, "db/tools/apply_sold.py", "@/tmp/sold.txt"); print((a.stdout + a.stderr).strip().splitlines()[-1]); return a.returncode == 0
if not apply(): sys.exit(2)
R("git", "add", "-A", "db"); R(*GIT, "commit", "-q", "-m", "Sold reader: new sales from Alt's sold listings\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>")
for _ in range(3):
    if R("git", "-c", "push.negotiate=true", "push", "-q", "origin", "HEAD:main").returncode == 0: print("pushed"); sys.exit(0)
    m = R(*GIT, "pull", "-q", "--no-rebase", "origin", "main")
    if m.returncode != 0:
        bad = [f for f in R("git", "diff", "--name-only", "--diff-filter=U").stdout.split() if f]
        for f in bad:
            if f.endswith(".txt"):   # logs: keep both sides' lines
                for i, n in ((1, "/tmp/m.base"), (2, "/tmp/m.ours"), (3, "/tmp/m.theirs")): open(n, "w").write(R("git", "show", f":{i}:{f}").stdout)
                R("git", "merge-file", "--union", "/tmp/m.ours", "/tmp/m.base", "/tmp/m.theirs"); open(f, "w").write(open("/tmp/m.ours").read())
            else: R("git", "checkout", "--theirs", f)
        apply(); R("git", "add", "-A", "db"); R(*GIT, "commit", "-q", "--no-edit")
print("NOT PUSHED"); sys.exit(1)
