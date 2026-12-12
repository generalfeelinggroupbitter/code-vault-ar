"""12 Dec 2026 (owner: "condense it ... only 10 checks"): the checks are grouped into 10 areas of the app.
A group runs every part it covers (the original checks, unchanged and still locked) and fails if any part fails,
naming the part, so nothing that was tested before stops being tested."""
import importlib.util, os, traceback

HERE = os.path.dirname(__file__)


def run_parts(w, parts):
    failed, done = [], 0
    for name in parts:
        path = os.path.join(HERE, "checks", name + ".py")
        spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        for ph in w.bench.phones: ph.errors.clear()
        try:
            m.run(w)
            errs = [e for ph in w.bench.phones for e in ph.errors]
            if errs and not getattr(m, "ALLOW_PAGE_ERRORS", False): raise AssertionError("page errors: " + "; ".join(errs[:3]))
            done += 1
        except Exception as e:
            msg = str(e) if isinstance(e, AssertionError) else traceback.format_exc(limit=2)
            failed.append("%s (%s): %s" % (name[:3], m.TITLE[:70], msg.strip()[:240]))
    for ph in w.bench.phones: ph.errors.clear()
    assert not failed, "%d of %d parts failed:\n" % (len(failed), len(parts)) + "\n".join(failed)
    return "%d parts passed" % done
