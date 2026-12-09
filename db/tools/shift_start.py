#!/usr/bin/env python3
"""ONE command to start a Miner shift (owner, 9 Dec 2026 00:55: faster start-up).
   python3 db/tools/shift_start.py
   Pulls, checks the stop switch, picks the next 120 cards, pushes them as db/queue-now.json and prints the ONE line to run in
   javascript_tool on the Alt tab. Exit 3 = stop switch on (end the shift), 4 = wait 60 s and run again."""
import json, os, subprocess, sys, time
R = lambda *a: subprocess.run(list(a), capture_output=True, text=True)
if not os.path.exists("/tmp/shift_start") or time.time() - os.path.getmtime("/tmp/shift_start") > 8000:
    open("/tmp/shift_start", "w").write(str(int(time.time())))
R("git", "pull", "-q", "--rebase")
s = subprocess.run([sys.executable, "db/tools/stop_check.py"], capture_output=True, text=True)
if s.returncode: print(s.stdout.strip()); sys.exit(s.returncode)
# 9 Dec 12:20 (owner): ONE SHIFT AT A TIME, across machines. db/SHIFT_LOCK holds the start time of the shift that is running.
# Another shift that starts while it runs (an early start plus the scheduled one) ends at once and touches nothing.
mine = int(open("/tmp/shift_start").read().split()[0])
try: lock = int(open("db/SHIFT_LOCK").read().split()[0])
except Exception: lock = 0
if lock and lock != mine and time.time() - lock < 110 * 60:
    print("ANOTHER SHIFT IS ALREADY RUNNING (started %s). Do not open Alt. End now: no tab, no log line, nothing to save." % time.strftime("%H:%M", time.localtime(lock)))
    sys.exit(5)
open("db/SHIFT_LOCK", "w").write("%d\nThe shift that is running started at this time (shift_start.py). One shift at a time.\n" % mine)
R("git", "add", "db/SHIFT_LOCK")
q = R(sys.executable, "db/tools/machine_queue.py", "120").stdout.strip()
cards = json.loads(q)
open("db/queue-now.json", "w").write(q + "\n")
R("git", "add", "db/queue-now.json")
R("git", "-c", "user.name=Claude", "-c", "user.email=noreply@anthropic.com", "commit", "-q", "-m",
  "Shift queue: %d cards\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>" % len(cards))
for _ in range(3):
    if R("git", "push", "-q").returncode == 0: break
    R("git", "pull", "-q", "--rebase")
sha = R("git", "rev-parse", "HEAD").stdout.strip()
base = "https://raw.githubusercontent.com/generalfeelinggroupbitter/code-vault-ar/" + sha
print("%d cards queued. Open ONE Alt tab (preview_start https://alt.xyz/browse), wait 5 s, then run this ONE line in javascript_tool:" % len(cards))
print('(0,eval)(await (await fetch("%s/db/tools/alt_machine.js")).text()); cvMachine.start(await (await fetch("%s/db/queue-now.json")).json())' % (base, base))
