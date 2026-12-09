"""Runs several older checks as one (owner, 9 Dec 2026 21:27: "reduce and concise everything ... delete repetitive ones").
The older files stay as they are (retired, locked); a group check runs each of them in turn, so nothing they checked is lost."""
import importlib.util, os

HERE = os.path.dirname(os.path.abspath(__file__))


def run_parts(w, parts):
    for name in parts:
        spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, "checks", name + ".py")); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        for ph in w.bench.phones: ph.errors.clear()
        try:
            m.run(w)
        except AssertionError as e:
            raise AssertionError("[" + name[:3] + " " + m.TITLE[:60] + "] " + str(e))
        errs = [e for ph in w.bench.phones for e in ph.errors]
        if errs and not getattr(m, "ALLOW_PAGE_ERRORS", False):
            raise AssertionError("[" + name[:3] + "] page errors: " + "; ".join(errs[:3]))
        for ph in w.bench.phones: ph.errors.clear()
