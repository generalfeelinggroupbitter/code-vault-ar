"""The Final Checklist: runs every permanent check. A release goes out only if this passes.

    python3 tests/run.py          run all checks
    python3 tests/run.py --lock   also lock any NEW check files (existing ones are never re-locked)

The lock (tests/LOCK.json) records each check file's fingerprint. Locked checks can't be
changed or deleted: if one is, this run fails before testing anything. Entries can only be
added. The lock is compared with the copy already published on GitHub (origin/main), so
editing the lock file itself to "unlock" a check is caught too.
"""
import glob, hashlib, importlib.util, json, os, subprocess, sys, time, traceback

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
LOCK = os.path.join(HERE, "LOCK.json")
RETIRED = os.path.join(HERE, "RETIRED.json")   # {check: "why, and when the owner OK'd it"}: kept, unchanged and locked, but no longer run
sys.path.insert(0, HERE)


def sha(path): return hashlib.sha256(open(path, "rb").read()).hexdigest()


def published_lock():
    try:
        out = subprocess.run(["git", "-C", ROOT, "show", "origin/main:tests/LOCK.json"], capture_output=True, text=True)
        return json.loads(out.stdout) if out.returncode == 0 else {}
    except Exception: return {}


def check_lock(write_new):
    lock = json.load(open(LOCK)) if os.path.exists(LOCK) else {}
    pub = published_lock(); bad = []
    for name, h in pub.items():   # nothing already published may change or go
        if lock.get(name) != h: bad.append("lock entry for %s was changed or removed" % name)
    files = sorted(os.path.basename(p) for p in glob.glob(os.path.join(HERE, "checks", "[0-9]*.py")))
    for name, h in lock.items():
        path = os.path.join(HERE, "checks", name)
        if not os.path.exists(path): bad.append("locked check %s was deleted" % name)
        elif sha(path) != h: bad.append("locked check %s was edited" % name)
    new = [f for f in files if f not in lock]
    retired = json.load(open(RETIRED)) if os.path.exists(RETIRED) else {}
    files = [f for f in files if f not in retired]
    if write_new and new and not bad and os.environ.get('CV_ALL_PASSED'):
        for f in new: lock[f] = sha(os.path.join(HERE, "checks", f))
        json.dump(lock, open(LOCK, "w"), indent=1, sort_keys=True); open(LOCK, "a").write("\n")
    return bad, files, new


def main():
    write_new = "--lock" in sys.argv
    only = [a for a in sys.argv[1:] if not a.startswith("--")]
    bad, files, new = check_lock(write_new)
    if bad:
        print("STOP: the permanent checks were tampered with:"); [print("  - " + b) for b in bad]; sys.exit(2)
    if only: files = [f for f in files if any(o in f for o in only)]
    from playwright.sync_api import sync_playwright
    from harness import World
    from group import limited, PART_LIMIT
    results = []; t0 = time.time()
    with sync_playwright() as p:
        world = None
        try:
            for f in files:
                # 13 Dec 2026: each area starts from a fresh world (alice, bob, their slabs and crew). The ~130 older checks were
                # written to run in number order on one shared world; grouped into areas they ran in a new order, and one check's
                # leftovers (e.g. 133 renames alice to @applereview) broke later areas. A fresh world per area keeps them apart.
                if world:
                    try: limited(60, world.close)
                    except Exception: pass
                try: world = limited(180, World, p)
                except Exception as e:
                    world = None; results.append((f, False, f, "the test world didn't start: " + str(e)[:200])); print("  FAIL  " + f[:3], flush=True); continue
                spec = importlib.util.spec_from_file_location(f[:-3], os.path.join(HERE, "checks", f)); m = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(m)
                for ph in world.bench.phones: ph.errors.clear()
                try:
                    parts = len(getattr(m, "PARTS", [])) or 1
                    notes = limited(PART_LIMIT * parts, m.run, world) or ""
                    errs = [e for ph in world.bench.phones for e in ph.errors]
                    if errs and not getattr(m, "ALLOW_PAGE_ERRORS", False): raise AssertionError("page errors: " + "; ".join(errs[:3]))
                    results.append((f, True, m.TITLE, notes)); print("  PASS  " + f[:3] + "  (%.0fs so far)" % (time.time() - t0), flush=True)
                except Exception as e:
                    msg = str(e) if isinstance(e, AssertionError) else traceback.format_exc(limit=2)
                    results.append((f, False, m.TITLE, msg.strip()[:400])); print("  FAIL  " + f[:3] + "  (%.0fs so far)" % (time.time() - t0), flush=True)
        finally:
            if world:
                try: limited(60, world.close)
                except Exception: pass
    ok = all(r[1] for r in results)
    print("\nFINAL CHECKLIST  (%d checks, %.0fs)" % (len(results), time.time() - t0))
    for f, passed, title, note in results:
        print(("  PASS  " if passed else "  FAIL  ") + f[:3] + "  " + title + (("\n          " + note.replace("\n", "\n          ")) if note and not passed else ""))
    if new: print("\n  new checks: " + ", ".join(new) + ("" if ok and write_new else " (not locked yet)"))
    if ok and write_new and new and not only:   # new checks are locked only once everything passes
        os.environ["CV_ALL_PASSED"] = "1"; check_lock(True); print("  locked: " + ", ".join(new))
    print("\nRESULT: " + ("ALL PASSED" if ok else "FAILED, do not release"))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
