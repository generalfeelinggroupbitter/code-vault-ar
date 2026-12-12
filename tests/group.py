"""12 Dec 2026 (owner: "condense it ... only 10 checks"): the checks are grouped into 10 areas of the app.
A group runs every part it covers (the original checks, unchanged and still locked) and fails if any part fails,
naming the part, so nothing that was tested before stops being tested."""
import importlib.util, os, signal, time, traceback

PART_LIMIT = int(os.environ.get("CV_PART_LIMIT", "300"))   # 13 Dec 2026 (owner): a hung check fails after ~5 minutes instead of freezing the run


class TimeUp(Exception): pass


def limited(seconds, fn, *a):
    def up(sig, frm): raise TimeUp("took longer than %d s (hung?)" % seconds)
    old = signal.signal(signal.SIGALRM, up); left = signal.alarm(0); t0 = time.time(); signal.alarm(min(seconds, left) if left else seconds)
    try: return fn(*a)
    finally:
        signal.alarm(0); signal.signal(signal.SIGALRM, old)
        if left: signal.alarm(max(1, int(left - (time.time() - t0))))   # an outer limit keeps counting

HERE = os.path.dirname(__file__)


def run_parts(w, parts):
    failed, done = [], 0
    for name in parts:
        path = os.path.join(HERE, "checks", name + ".py")
        spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        for ph in w.bench.phones: ph.errors.clear()
        try:
            limited(PART_LIMIT, m.run, w)
            errs = [e for ph in w.bench.phones for e in ph.errors]
            if errs and not getattr(m, "ALLOW_PAGE_ERRORS", False): raise AssertionError("page errors: " + "; ".join(errs[:3]))
            done += 1
        except Exception as e:
            msg = str(e) if isinstance(e, (AssertionError, TimeUp)) else traceback.format_exc(limit=2)
            failed.append("%s (%s): %s" % (name[:3], m.TITLE[:70], msg.strip()[:240]))
    for ph in w.bench.phones: ph.errors.clear()
    assert not failed, "%d of %d parts failed:\n" % (len(failed), len(parts)) + "\n".join(failed)
    return "%d parts passed" % done
