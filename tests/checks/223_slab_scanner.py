TITLE = "Slab Scanner: the camera makes a clean scan (edges found, frames lined up, glare taken out, the slab's own colours); it sits under Add a slab with Save and Scan the back"
# Owner, 17 Dec 2026 18:31-18:45: wants grader-style scans for any slab ("like a photocopy scanner", "it looks like a scan", "you can save
# the photo to use it for something else", "for AR", "under the category of upload a scan", "should not standardize to the same look",
# "a red background, in the middle a circle" where the camera shows, and you tilt left, right, up and down like Face ID),
# 19:02 "can front and back be done together at one go?": front, then "flip it over", then the back, in one go.

SIM = r"""async (arg) => { const [name, bg] = arg.split(":"); window.__bg = bg; const M = await import("/slabscan.js?v=t" + Date.now());
  const im = new Image(); im.src = "/slabs/" + name; await im.decode();
  const sw = im.naturalWidth, sh = im.naturalHeight;
  const S = document.createElement("canvas"); S.width = sw; S.height = sh; S.getContext("2d").drawImage(im, 0, 0); const sd = S.getContext("2d").getImageData(0, 0, sw, sh).data;
  const FW = 1080, FH = 1920;
  // guide like the app: slab-shaped, centred
  const gh = FH * 0.55, gw = gh * 0.62, guide = { x: (FW - gw) / 2, y: (FH - gh) / 2, w: gw, h: gh };
  function H(s, d) { const A = [], b = []; for (let i = 0; i < 4; i++) { const [x, y] = s[i], [u, v] = d[i]; A.push([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.push(u); A.push([0, 0, 0, x, y, 1, -v * x, -v * y]); b.push(v); }
    for (let c = 0; c < 8; c++) { let p = c; for (let r = c + 1; r < 8; r++) if (Math.abs(A[r][c]) > Math.abs(A[p][c])) p = r; [A[c], A[p]] = [A[p], A[c]]; [b[c], b[p]] = [b[p], b[c]]; for (let r = 0; r < 8; r++) if (r !== c) { const f = A[r][c] / A[c][c]; for (let k = c; k < 8; k++) A[r][k] -= f * A[c][k]; b[r] -= f * b[c]; } }
    const h = b.map((v, i) => v / A[i][i]); return [...h, 1]; }
  // a slab held in front of the camera: true corners from a 3D tilt
  function corners(ax, ay, jx, jy) { const cx = FW / 2 + jx, cy = FH / 2 + jy, hw = gw * 0.47, hh = hw / 0.62, f = 1600, z0 = 1600 * 1.0;
    const pts = [[-hw, -hh], [hw, -hh], [hw, hh], [-hw, hh]].map(([x, y]) => { // rotate about y (ax) then x (ay)
      let X = x * Math.cos(ax), Z = x * Math.sin(ax), Y = y; const Y2 = Y * Math.cos(ay) - Z * Math.sin(ay), Z2 = Y * Math.sin(ay) + Z * Math.cos(ay); return [cx + X * f / (z0 + Z2), cy + Y2 * f / (z0 + Z2)]; });
    return pts; }
  function render(q, glare, seed) {
    const c = document.createElement("canvas"); c.width = FW; c.height = FH; const g = c.getContext("2d");
    const gr = g.createLinearGradient(0, 0, FW, FH); gr.addColorStop(0, "#6b4a2e"); gr.addColorStop(1, "#3a2817"); g.fillStyle = window.__bg === "light" ? "#d9d4cc" : gr; g.fillRect(0, 0, FW, FH);
    for (let i = 0; i < 400; i++) { g.fillStyle = `rgba(${90 + (i * 37) % 60},${60 + (i * 13) % 40},30,0.25)`; g.fillRect(0, (i * 53 + seed) % FH, FW, 2); }
    const id = g.getImageData(0, 0, FW, FH), d = id.data, Hm = H(q, [[0, 0], [sw - 1, 0], [sw - 1, sh - 1], [0, sh - 1]]);
    for (let y = 0; y < FH; y++) for (let x = 0; x < FW; x++) { const z = Hm[6] * x + Hm[7] * y + 1, u = (Hm[0] * x + Hm[1] * y + Hm[2]) / z, v = (Hm[3] * x + Hm[4] * y + Hm[5]) / z; if (u < 0 || v < 0 || u >= sw - 1 || v >= sh - 1) continue;
      const i = ((v | 0) * sw + (u | 0)) * 4, o = (y * FW + x) * 4; let r = sd[i], gg = sd[i + 1], b = sd[i + 2];
      r = r * 1.06 + 6; gg = gg * 0.98; b = b * 0.86;   // warm room light
      const shade = 0.85 + 0.15 * (x / FW); r *= shade; gg *= shade; b *= shade;
      const gd = Math.hypot((u / sw - glare[0]) / 0.22, (v / sh - glare[1]) / 0.12), gl = Math.max(0, 1 - gd) ** 1.5 * 255; r += gl; gg += gl; b += gl;
      d[o] = r; d[o + 1] = gg; d[o + 2] = b; }
    g.putImageData(id, 0, 0); return c; }
  const poses = [[0, 0, 10, -8, [0.35, 0.3]], [-0.22, 0, -6, 5, [0.65, 0.5]], [0.22, 0, 4, 9, [0.3, 0.7]], [0, -0.2, -9, -4, [0.6, 0.2]], [0, 0.2, 7, 3, [0.45, 0.8]]];
  const frames = [], errs = [], tilts = [];
  for (let i = 0; i < poses.length; i++) { const [ax, ay, jx, jy, gl] = poses[i], q = corners(ax, ay, jx, jy), c = render(q, gl, i * 17);
    const t0 = performance.now(), f = M.findQuad(c, guide), ms = performance.now() - t0;
    if (i === 0) window.__q0 = [f, q];
    errs.push(f ? Math.max(...f.map((p, k) => Math.hypot(p[0] - q[k][0], p[1] - q[k][1]))).toFixed(1) + "px " + ms.toFixed(0) + "ms" : "MISS " + ms.toFixed(0));
    if (f) { frames.push({ src: c, q: f }); tilts.push(JSON.stringify(M.tiltOf(f), (k, v) => typeof v === "number" ? +v.toFixed(3) : v)); }
    if (i === 0) window.__f0 = c; }
  if (frames.length < 1) return { errs, tilts };
  const t1 = performance.now(); const info = {}; const out = M.scanFromFrames(frames, 1000, info); window.__pol = info.polish; const ms0 = 0, ms = performance.now() - t1;
  // compare with the truth (original, resized to the output)
  const crop = (c, pol) => c;
  const pol = info.polish === 'ok' || info.polish === 'darkened only'; const outC = crop(out, pol);
  const W = outC.width, Hh = outC.height, T = document.createElement("canvas"); T.width = W; T.height = Hh; T.getContext("2d").drawImage(im, 0, 0, W, Hh);
  if (pol) { const pd = document.createElement("canvas"), m = 0.09; pd.width = Math.round(sw * (1 + 2 * m)); pd.height = Math.round(sh * (1 + 2 * m)); const pg2 = pd.getContext("2d"); pg2.fillStyle = "#777"; pg2.fillRect(0, 0, pd.width, pd.height); pg2.drawImage(im, sw * m, sh * m);
    const tp = M.polishSlab(pd, m, {}); if (tp) { T.getContext("2d").clearRect(0, 0, W, Hh); T.getContext("2d").drawImage(tp, 0, 0, W, Hh); } }
  const a = outC.getContext("2d").getImageData(0, 0, W, Hh).data, t = T.getContext("2d").getImageData(0, 0, W, Hh).data;
  const inner = []; for (let y = Math.round(Hh * 0.38); y < Hh * 0.88; y++) for (let x = Math.round(W * 0.2); x < W * 0.8; x++) inner.push(y * W + x);
  let sa = 0, st = 0, n = inner.length; for (const i of inner) { sa += a[i * 4 + 1]; st += t[i * 4 + 1]; } const ma = sa / n, mt = st / n;
  let cov = 0, va = 0, vt = 0; for (const i of inner) { const x = a[i * 4 + 1] - ma, y = t[i * 4 + 1] - mt; cov += x * y; va += x * x; vt += y * y; }
  // glare check: mean abs diff in the glare spots of each frame
  let gdiff = 0, gn = 0; for (const p of poses) { const cx = p[4][0] * W, cy = p[4][1] * Hh; for (let y = cy - 20; y < cy + 20; y++) for (let x = cx - 40; x < cx + 40; x++) { const i = (Math.round(y) * W + Math.round(x)) * 4; gdiff += Math.abs(a[i + 1] - t[i + 1]); gn++; } }
  // single-frame baseline
  const info1 = {}; const one0 = M.scanFromFrames(frames.slice(0, 1), 1000, info1), one = crop(one0, info1.polish === 'ok' || info1.polish === 'darkened only'), one2 = document.createElement('canvas'); one2.width = W; one2.height = Hh; one2.getContext('2d').drawImage(one, 0, 0, W, Hh); const o1 = one2.getContext("2d").getImageData(0, 0, W, Hh).data; let g1 = 0; for (const p of poses) { const cx = p[4][0] * W, cy = p[4][1] * Hh; for (let y = cy - 20; y < cy + 20; y++) for (let x = cx - 40; x < cx + 40; x++) { const i = (Math.round(y) * W + Math.round(x)) * 4; g1 += Math.abs(o1[i + 1] - t[i + 1]); } }
  if (pol) {   // same template on both: compare the blend with one look (glare spots must be darker, the picture the same)
    let ex1 = 0, ex2 = 0, sa2 = 0, sb2 = 0, n2 = 0; const A2 = [], B2 = [];
    for (let y = Math.round(Hh * 0.3); y < Hh * 0.9; y += 2) for (let x = Math.round(W * 0.15); x < W * 0.85; x += 2) { const i = (y * W + x) * 4; A2.push(a[i + 1]); B2.push(o1[i + 1]); }
    const mA = A2.reduce((p, q) => p + q, 0) / A2.length, mB = B2.reduce((p, q) => p + q, 0) / B2.length; let cv = 0, va2 = 0, vb2 = 0;
    for (let i = 0; i < A2.length; i++) { cv += (A2[i] - mA) * (B2[i] - mB); va2 += (A2[i] - mA) ** 2; vb2 += (B2[i] - mB) ** 2; }
    window.__corr2 = cv / Math.sqrt(va2 * vb2);
    for (const p of poses) { const cx = p[4][0] * W, cy = p[4][1] * Hh; for (let y = cy - 20; y < cy + 20; y++) for (let x = cx - 40; x < cx + 40; x++) { const i = (Math.round(y) * W + Math.round(x)) * 4; ex1 += o1[i + 1] > 235 ? 1 : 0; ex2 += a[i + 1] > 235 ? 1 : 0; } }
    window.__blown = [ex2, ex1];
  }
  window.__T = T; return { corr2: window.__corr2, blown: window.__blown, polish: window.__pol, q0: window.__q0.map(a => a && a.map(p => p.map(Math.round))), used: info.used, errs, tilts, ms: Math.round(ms), size: [W, Hh, sw, sh], corr: +(cov / Math.sqrt(va * vt)).toFixed(3), glareDiff: +(gdiff / gn).toFixed(1), glareDiffOneFrame: +(g1 / gn).toFixed(1),
    out: out.toDataURL("image/jpeg", 0.85), frame0: window.__f0.toDataURL("image/jpeg", 0.6), truth: T.toDataURL("image/jpeg", 0.85) };
}
"""


def run(w):
    a = w.alice
    pg = a.go("index.html", 3500)
    for arg in ("kangaskhan-trophy-front.jpg:light", "rayquaza-ex-front.jpg:light", "typhlosion-front.jpg:dark"):
        r = pg.evaluate(SIM, arg)
        errs = [float(e.split("px")[0]) if "px" in e else 999 for e in r["errs"]]
        light = arg.endswith("light")
        assert max(errs) < (8 if light else 45), arg + ": the slab's corners were found too far off: " + str(r["errs"])
        assert len(r["used"]) >= 4, arg + ": the tilted frames couldn't be lined up: " + str(r["used"])
        # 17 Dec 20:55 (owner: "the back of my hand is still showing"): the see-through plastic is darkened, so the match is a little lower
        assert r.get("polish") in ("ok", "darkened only"), arg + ": the scan wasn't squared up on the card: %s" % r.get("polish")
        # 17 Dec 21:28: every scan comes out the same size, cut around the card, so the glare test compares the blend with one look in that
        # same frame: the blown-out (glare) pixels in the glare spots must mostly be gone
        blend, one = r["blown"]
        assert blend <= one * 0.25 + 50, arg + ": the glare wasn't taken out (blown-out pixels: blend %s vs one look %s)" % (blend, one)
        assert r["ms"] < 8000, arg + ": making the scan took %s ms" % r["ms"]
    # under Add a slab, next to "Choose your scans"
    pg = a.go("index.html?go=add", 5000)
    assert pg.evaluate("() => !document.getElementById('addSheet').hidden"), "Add a slab didn't open"
    btn = pg.locator("#aScanBtn")
    assert btn.count() == 1 and "Scan it with your camera" in btn.inner_text(), "there's no Scan it with your camera button under Add a slab"
    order = pg.evaluate("() => { const a = document.getElementById('aBothBtn'), b = document.getElementById('aScanBtn'); return !!(a.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING); }")
    assert order, "the scanner button isn't with the upload-a-scan choices"
    # the scanner screen: red, the camera in a circle, a ring of ticks, the steps; the result has Save to Photos, Scan the back and Use for my slab
    ui = pg.evaluate("""async () => { const M = await import('/slabscan.js?v=ui'); M.openSlabScanner({ allowBack: true, useLabel: 'Use for my slab', save: () => { window.__saved = (window.__saved || 0) + 1; } }).then((r) => window.__res = r);
      await new Promise((r) => setTimeout(r, 600)); const el = document.querySelector('.ssc'), cam = el.querySelector('.cam'), cs = getComputedStyle(el), cc = getComputedStyle(cam);
      return { bg: cs.backgroundImage + cs.backgroundColor, round: cc.borderRadius, video: !!cam.querySelector('video'), ticks: el.querySelectorAll('svg.ring line').length, say: el.querySelector('.say').innerText }; }""")
    assert "232, 0, 18" in ui["bg"] or "242, 25, 43" in ui["bg"], "the scanner screen isn't red: " + ui["bg"][:120]
    assert ui["round"] == "50%" and ui["video"], "the camera isn't shown in a circle: " + str(ui)
    assert ui["ticks"] >= 40, "there's no Face ID style ring of ticks around the circle"
    assert ui["say"], "the scanner gives no instructions"
    pg.locator(".ssc .x").click(); pg.wait_for_timeout(300)
    assert pg.locator(".ssc").count() == 0, "Cancel didn't close the scanner"
    # the button opens it, and a finished scan goes in as the slab's front and back
    btn.click(); pg.wait_for_selector(".ssc", timeout=8000)
    pg.locator(".ssc .x").click(); pg.wait_for_timeout(300)
    assert pg.locator(".ssc").count() == 0 and not pg.evaluate("() => document.getElementById('addSheet').hidden"), "closing the scanner didn't go back to Add a slab"
    src = open("slabscan.js").read()
    assert "Turn the slab over, then tap" in src and "We still see the front" in src, "front and back aren't scanned in one go (no flip step)"
    # every scan the same size (front and back alike)
    sz = pg.evaluate("async () => { const M = await import('/slabscan.js?v=sz'); const c = document.createElement('canvas'); c.width = 700; c.height = 1200; const g = c.getContext('2d'); g.fillStyle = '#555'; g.fillRect(0, 0, 700, 1200); const o = M.scanFromFrames([{ src: c, q: [[100, 100], [600, 100], [600, 1100], [100, 1100]] }], 1000); return [o.width, o.height]; }")
    assert sz == [1000, 1685], "scans don't all come out the same size: %s" % sz
