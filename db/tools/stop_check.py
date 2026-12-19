#!/usr/bin/env python3
"""THE STOP SWITCH (owner, 8 Dec 2026 21:55). Every shift runs this at the start (M1) and after every batch (apply_batch.py runs it for you).
   The switch is the file db/STOP on GitHub main: its first line is a Unix time. A shift whose /tmp/shift_start is at or before that
   time must stop now: cvMachine.stop(), save what is left, write the shift log with STOPPED BECAUSE: owner stop, release the lock, end.
   Shifts that start later are not affected. Exit code 3 = stop, 0 = carry on."""
import os, subprocess, sys, time
subprocess.run(["git", "fetch", "-q", "origin", "main"], capture_output=True, timeout=60)
r = subprocess.run(["git", "show", "FETCH_HEAD:db/STOP"], capture_output=True, text=True)
if r.returncode != 0 and os.path.exists("db/STOP"): r = subprocess.CompletedProcess([], 0, open("db/STOP").read(), "")
try: cutoff = int(r.stdout.split()[0]) if r.returncode == 0 else 0
except Exception: cutoff = 0
try: start = int(open("/tmp/shift_start").read().split()[0])
except Exception: start = 0
# 19 Dec 2026 13:18 (owner: "stop the miners now and the next shifts, then start again"): db/PAUSE_UNTIL holds a Unix time;
# every shift that starts before it ends at once without opening Alt.
pr = subprocess.run(["git", "show", "FETCH_HEAD:db/PAUSE_UNTIL"], capture_output=True, text=True)
try: until = int(pr.stdout.split()[0]) if pr.returncode == 0 else 0
except Exception: until = 0
if until and time.time() < until:
    print("MINERS PAUSED BY THE OWNER until " + time.strftime("%H:%M", time.gmtime(until + 8 * 3600)) + " Singapore time: do NOT open Alt. "
          "If cvMachine is running, run cvMachine.stop() and save what is left. Write your shift log line with STOPPED BECAUSE: owner pause, "
          "rm -f /tmp/miner_lock_v2, close the tab and end now.")
    sys.exit(3)
if cutoff and start and start <= cutoff:
    print("STOP SWITCH IS ON (the owner asked to stop this shift): run cvMachine.stop(), save what is left, write your shift log line "
          "with STOPPED BECAUSE: owner stop, rm -f /tmp/miner_lock_v2, close the tab and end now.")
    sys.exit(3)
# A shift that starts AFTER the switch was turned on waits until the stopped shift has written its log line (or 15 minutes have passed), so two shifts never overlap.
import time
if cutoff and start > cutoff and time.time() - cutoff < 900:
    log = subprocess.run(["git", "show", "FETCH_HEAD:db/shift-log.txt"], capture_output=True, text=True).stdout
    if "owner stop" not in log.split(str(cutoff))[-1] and not any("owner stop" in l for l in log.splitlines()[-3:]):
        print("WAIT: the stopped shift is still finishing. Do not open Alt yet: wait 60 seconds (sleep 60) and run python3 db/tools/stop_check.py again until it says carry on.")
        sys.exit(4)
print("stop switch: off, carry on")
