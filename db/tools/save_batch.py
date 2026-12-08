#!/usr/bin/env python3
"""ONE command to save a batch (owner, 9 Dec 2026 00:55). Put the take() text in /tmp/batch.txt first, then:
   python3 db/tools/save_batch.py
   Saves the cards (apply_batch.py), commits, pushes, and says if the stop switch is on (exit 3)."""
import subprocess, sys, time
R = lambda *a: subprocess.run(list(a), capture_output=True, text=True)
a = subprocess.run([sys.executable, "db/tools/apply_batch.py", "@/tmp/batch.txt"], capture_output=True, text=True)
out = (a.stdout + "\n" + a.stderr).strip().splitlines()
saved = next((l for l in out if l.startswith("saved ")), "saved ?")
n = saved.split()[1] if len(saved.split()) > 1 else "?"
R("git", "add", "-A", "db")
R("git", "-c", "user.name=Claude", "-c", "user.email=noreply@anthropic.com", "commit", "-q", "-m",
  "Full check %s: %s cards (machine, pop)\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>" % (time.strftime("%Y-%m-%d %H:%M"), n))
for _ in range(3):
    if R("git", "push", "-q").returncode == 0: break
    R("git", "pull", "-q", "--rebase")
ahead = "ahead" in R("git", "status", "-sb").stdout.splitlines()[0]
for l in out:
    if l.startswith(("STRAYS", "     STRAYS", "BATCH", "SKIP")) or "STOP SWITCH" in l: print(l[:200])
if not saved.split()[1:2] or saved.split()[1] == "?":
    print("NOT SAVED: the batch text was damaged. In javascript_tool run cvMachine.retake(), then take(8) again in its own call and write the text with cat > /tmp/batch.txt <<'EOF' exactly.")
    for l in out[-3:]: print("  " + l[:200])
    sys.exit(2)
print(saved + (" | NOT PUSHED, run again" if ahead else " | pushed"))
sys.exit(a.returncode)
