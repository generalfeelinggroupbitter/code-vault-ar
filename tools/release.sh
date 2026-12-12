#!/usr/bin/env bash
# The only way an update goes out: syntax checks, then every permanent check, then commit and push.
# Usage: tools/release.sh "What changed"            (full Final Checklist, ~10 min)
#        CHECKS="039 040" tools/release.sh "What changed"   (quick: only those areas + 201 sign-in and pages load, ~2 min; owner, 8 Dec 2026)
# The full Final Checklist also runs every night (scheduled task) and the owner is told about any failure.
set -euo pipefail
cd "$(dirname "$0")/.."
MSG="${1:?say what changed}"

echo "1/4  syntax"
python3 - <<'PY'
import re, subprocess, sys
def grab(f, pick):
    s = open(f, encoding="utf8").read()
    blocks = re.findall(r"<script(?: type=\"module\")?>(.*?)</script>", s, re.S)
    return pick(blocks)
jobs = {
  "/tmp/rel_hub.mjs": grab("hub.html", lambda b: next(x for x in b if "renderHomeRoom" in x)),
  "/tmp/rel_index.mjs": grab("index.html", lambda b: max(b, key=len)),
  "/tmp/rel_case.mjs": grab("case.html", lambda b: next(x for x in b if "async function dbSync" in x)),
}
bad = 0
for path, code in jobs.items():
    open(path, "w").write(code)
    r = subprocess.run(["node", "--check", path], capture_output=True, text=True)
    if r.returncode: print(r.stderr[:600]); bad = 1
for js in ["social.js", "foil.js", "config.js", "sync.js", "gallery.js", "sw.js"]:
    r = subprocess.run(["node", "--check", js], capture_output=True, text=True)
    if r.returncode: print(js, r.stderr[:400]); bad = 1
sys.exit(bad)
PY

echo "2/4  cache name bumped?"
git diff --quiet HEAD -- sw.js && { echo "STOP: bump const V in sw.js so phones get the new files"; exit 1; } || true

if [ -n "${CHECKS:-}" ]; then
  echo "3/4  quick checks: 201 $CHECKS (full checklist runs tonight)"
  git fetch -q origin main || true
  python3 tests/run.py --lock 201 $CHECKS
else
  echo "3/4  Final Checklist"
  git fetch -q origin main || true
  python3 tests/run.py --lock
fi

echo "4/4  release"
git add -A
git -c user.name="Claude" -c user.email="noreply@anthropic.com" commit -q -m "$MSG

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01T48sBamyTEyqW14nrhFdKa"
# 9 Dec 18:08: a push can clash with the Miners' saves; retry, and never say RELEASED unless it reached GitHub
ok=0; for i in 1 2 3 4 5; do git pull -q --rebase origin main && git -c push.negotiate=true push -q origin main && { ok=1; break; }; sleep 4; done
[ "$ok" = 1 ] || { echo "NOT RELEASED: the push to GitHub failed. Run tools/release.sh again."; exit 1; }
echo "RELEASED"
