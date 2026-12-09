TITLE = "Disco test prints (and the 8-bit Venusaur) keep only a gentle colour lift everywhere: grid, showcase and the 3D slab"
# Owner, 9 Dec 2026 09:37: "the saturation and the contrast for some cards, like the disco cards, are a little bit too strong. On all the areas".
import os, re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def run(w):
    for f in ("index.html", "case.html"):
        s = open(os.path.join(ROOT, f)).read()
        for m in re.finditer(r'img\[src\*="disco-"\][^{]*\{ filter: saturate\(([\d.]+)\)[^}]*contrast\(([\d.]+)\)', s):
            assert float(m.group(1)) <= 1.2 and float(m.group(2)) <= 1.0, f + ": the disco picture filter is too strong again: " + m.group(0)
        for m in re.finditer(r'mix\(vec3\(lu\), col, ([\d.]+)\)', s):
            assert float(m.group(1)) <= 1.2, f + ": the 3D disco slab saturation is too strong again: " + m.group(0)
        assert 'img[src*="disco-"]' in s and "mix(vec3(lu), col," in s, f + ": the disco colour rule is missing"
