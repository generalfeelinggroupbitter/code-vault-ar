#!/usr/bin/env python3
"""THE STOP SWITCH (owner, 8 Dec 2026 21:55). Every shift runs this at the start (M1) and after every batch (apply_batch.py runs it for you).
   The switch is the file db/STOP on GitHub main: its first line is a Unix time. A shift whose /tmp/shift_start is at or before that
   time must stop now: cvMachine.stop(), save what is left, write the shift log with STOPPED BECAUSE: owner stop, release the lock, end.
   Shifts that start later are not affected. Exit code 3 = stop, 0 = carry on."""
import os, subprocess, sys
subprocess.run(["git", "fetch", "-q", "origin", "main"], capture_output=True, timeout=60)
r = subprocess.run(["git", "show", "origin/main:db/STOP"], capture_output=True, text=True)
if r.returncode != 0 and os.path.exists("db/STOP"): r = subprocess.CompletedProcess([], 0, open("db/STOP").read(), "")
try: cutoff = int(r.stdout.split()[0]) if r.returncode == 0 else 0
except Exception: cutoff = 0
try: start = int(open("/tmp/shift_start").read().split()[0])
except Exception: start = 0
if cutoff and start and start <= cutoff:
    print("STOP SWITCH IS ON (the owner asked to stop this shift): run cvMachine.stop(), save what is left, write your shift log line "
          "with STOPPED BECAUSE: owner stop, rm -f /tmp/miner_lock_v2, close the tab and end now.")
    sys.exit(3)
print("stop switch: off, carry on")
