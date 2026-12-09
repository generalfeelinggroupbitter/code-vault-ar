#!/usr/bin/env python3
"""HEARTBEAT (owner, 9 Dec 12:50: "so I can see what the shift is doing").
   python3 db/tools/beat.py "<cvMachine.status() text>"
   Writes db/HEARTBEAT (time, shift start, minutes, status) and pushes it, so the manager can see a running shift from outside."""
import subprocess, sys, time
R = lambda *a: subprocess.run(list(a), capture_output=True, text=True)
try: start = int(open("/tmp/shift_start").read().split()[0])
except Exception: start = 0
now = time.time(); hm = lambda t: time.strftime("%H:%M", time.gmtime(t + 8 * 3600))
open("db/HEARTBEAT", "w").write("%s | shift started %s | minute %d | %s\n" % (hm(now), hm(start) if start else "?", (now - start) // 60 if start else -1, " ".join(sys.argv[1:])[:300]))
R("git", "add", "db/HEARTBEAT")
R("git", "-c", "user.name=Claude", "-c", "user.email=noreply@anthropic.com", "commit", "-q", "-m", "Heartbeat\n\nCo-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>")
for _ in range(3):
    if R("git", "push", "-q").returncode == 0: print("beat sent"); break
    R("git", "pull", "-q", "--rebase")
