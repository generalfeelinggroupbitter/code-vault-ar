#!/usr/bin/env python3
"""ONE command to start a Miner shift (owner, 9 Dec 2026 00:55: faster start-up).
   python3 db/tools/shift_start.py
   Pulls, checks the stop switch, picks the next 120 cards, pushes them as db/queue-now.json and prints the ONE line to run in
   javascript_tool on the Alt tab. Exit 3 = stop switch on (end the shift), 4 = wait 60 s and run again."""
import json, os, subprocess, sys, time
R = lambda *a: subprocess.run(list(a), capture_output=True, text=True)
if not os.path.exists("/tmp/shift_start") or time.time() - os.path.getmtime("/tmp/shift_start") > 4200:
    open("/tmp/shift_start", "w").write(str(int(time.time())))
R("git", "pull", "-q", "--rebase")
s = subprocess.run([sys.executable, "db/tools/stop_check.py"], capture_output=True, text=True)
if s.returncode: print(s.stdout.strip()); sys.exit(s.returncode)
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
