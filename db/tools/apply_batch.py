#!/usr/bin/env python3
"""Save a batch of cards read by THE MACHINE (db/tools/alt_machine.js). Owner, 8 Dec 2026 19:50.
   python3 db/tools/apply_batch.py "<text from cvMachine.take()>"      (or put the text in a file and pass @file)
   It unpacks the batch and saves every card with apply_oneread.py (same rules: 16 newest sales per grade from any date (owner 16 Dec "Last 16 sales"), pop, strays),
   then runs dbtool list + validate once. Prints one short line per card."""
import base64, gzip, json, subprocess, sys
arg = sys.argv[1]
text = open(arg[1:]).read() if arg.startswith("@") else arg
try:
    cards = json.loads(gzip.decompress(base64.b64decode("".join(text.split()))))
except Exception as e:
    sys.exit(f"BATCH TEXT DAMAGED ({e}): run cvMachine.take() again is not possible for these cards; re-run them with cvMachine.start([...])")
extra = [a for a in sys.argv[2:] if a.startswith("--")]
ok = 0
for c in cards:
    r = subprocess.run([sys.executable, "db/tools/apply_oneread.py", c["id"], c["rows"], c["url"], *extra], capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip().splitlines()
    print(("OK   " if r.returncode == 0 else "SKIP ") + c["id"] + " | " + (out[-1][:150] if out else ""))
    for line in out:
        if line.startswith("STRAYS"): print("     " + line[:200])
    ok += r.returncode == 0
subprocess.run([sys.executable, "db/tools/dbtool.py", "list"], capture_output=True)
v = subprocess.run([sys.executable, "db/tools/dbtool.py", "validate"], capture_output=True, text=True)
print(f"saved {ok} of {len(cards)} | validate: {(v.stdout or v.stderr).strip().splitlines()[-1] if (v.stdout or v.stderr).strip() else '?'}")
# THE STOP SWITCH (owner, 8 Dec 2026 21:55): checked after every batch
sys.exit(subprocess.run([sys.executable, "db/tools/stop_check.py"]).returncode)
