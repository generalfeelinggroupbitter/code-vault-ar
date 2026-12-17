// Slab Scanner (owner, 17 Dec 2026: "creating like a photocopy scanner", "it looks like a scan", "you can save the photo to use it for something else").
// Hold the slab up to the camera and tilt it left, right, up and down (like setting up Face ID). Each angle moves the glare to a
// different place, so the frames are flattened square to the slab, lined up, and blended keeping only the parts without glare.
// Then the label's white sets the colour balance, the tones are stretched, the picture is sharpened and set on clean white.
// Pure image steps are exported for the checks: findQuad, warpQuad, fuseFrames, finishScan, scanFromFrames.

import { pyramid as kPyr, lk as kLk, corners as kCorners } from "./klt.js?v=2";
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);

// ---------- greyscale + edges ----------
export function grayOf(src, maxSide) {   // src: canvas/video/image; returns {g, w, h, k} where k = picture px per grey px
  const sw = src.videoWidth || src.naturalWidth || src.width, sh = src.videoHeight || src.naturalHeight || src.height;
  const k = Math.max(1, Math.max(sw, sh) / maxSide), w = Math.round(sw / k), h = Math.round(sh / k);
  const c = document.createElement("canvas"); c.width = w; c.height = h; const x = c.getContext("2d", { willReadFrequently: true }); x.drawImage(src, 0, 0, w, h);
  const d = x.getImageData(0, 0, w, h).data, g = new Float32Array(w * h);
  for (let i = 0; i < w * h; i++) g[i] = 0.299 * d[i * 4] + 0.587 * d[i * 4 + 1] + 0.114 * d[i * 4 + 2];
  return { g, w, h, k: sw / w };
}
function sobel(g, w, h) {
  const gx = new Float32Array(w * h), gy = new Float32Array(w * h);
  for (let y = 1; y < h - 1; y++) for (let x = 1; x < w - 1; x++) {
    const i = y * w + x;
    gx[i] = (g[i - w + 1] + 2 * g[i + 1] + g[i + w + 1]) - (g[i - w - 1] + 2 * g[i - 1] + g[i + w - 1]);
    gy[i] = (g[i + w - 1] + 2 * g[i + w] + g[i + w + 1]) - (g[i - w - 1] + 2 * g[i - w] + g[i - w + 1]);
  }
  return { gx, gy };
}

// ---------- the slab's four edges ----------
// Each side is a straight line searched in a band around the guide frame: offset and slope, scored by the edge strength across it
// (only edges of the right direction count). The slab's plastic edge is the OUTERMOST strong line: the card's own border inside
// the slab is often stronger, so the outermost line scoring at least 55% of the best one wins.
function sideLine(E, w, h, side, guide, band) {
  const vert = side === "l" || side === "r", out = side === "l" || side === "t" ? -1 : 1;
  const along0 = vert ? guide.y + guide.h * 0.12 : guide.x + guide.w * 0.12, along1 = vert ? guide.y + guide.h * 0.88 : guide.x + guide.w * 0.88;
  const base = side === "l" ? guide.x : side === "r" ? guide.x + guide.w : side === "t" ? guide.y : guide.y + guide.h;
  const span = (vert ? guide.w : guide.h) * band, mid = (along0 + along1) / 2, G = vert ? E.gx : E.gy;
  const res = [];
  for (let s = -0.3; s <= 0.3001; s += 0.025) {   // a slab held in the hand is often turned a little
    for (let o = base - span; o <= base + span; o += 0.5) {
      let sc = 0, n = 0;
      for (let a = along0; a <= along1; a += 1.5) {
        const p = o + s * (a - mid), xi = vert ? p : a, yi = vert ? a : p;
        const x0 = xi | 0, y0 = yi | 0; if (x0 < 1 || y0 < 1 || x0 >= w - 2 || y0 >= h - 2) continue;
        const fx = xi - x0, fy = yi - y0, i = y0 * w + x0;
        const v = (G[i] * (1 - fx) + G[i + 1] * fx) * (1 - fy) + (G[i + w] * (1 - fx) + G[i + w + 1] * fx) * fy;
        sc += Math.abs(v); n++;
      }
      if (n > 10) res.push({ o, s, sc: sc / n });
    }
  }
  if (!res.length) return null;
  // candidates: the strongest few separate lines (local peaks); the slab's own shape picks among them (findQuad)
  const best = Math.max(...res.map((r) => r.sc)); if (best < 12) return null;
  const peak = res.filter((r) => r.sc >= best * 0.22 && !res.some((q) => Math.abs(q.o - r.o) <= 2.5 && q.sc > r.sc));
  peak.sort((p, q) => q.sc - p.sc);
  const keep = []; for (const r of peak) { if (keep.every((k) => Math.abs(k.o - r.o) > 3)) keep.push(r); if (keep.length >= 8) break; }
  return keep.map((r) => ({ vert, o: r.o, s: r.s, mid, sc: r.sc / best, out: out * r.o }));
}
function meet(a, b) {   // where a vertical-ish and a horizontal-ish line cross: x = a.o + a.s*(y - a.mid), y = b.o + b.s*(x - b.mid)
  const y = (b.o + b.s * (a.o - a.s * a.mid - b.mid)) / (1 - b.s * a.s), x = a.o + a.s * (y - a.mid);
  return [x, y];
}
const dist = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1]);
// guide: the frame the slab should be in, in the source picture's pixels. Returns [tl, tr, br, bl] in source pixels, or null.
// edges in colour, not just brightness: a yellow or blue card border against clear plastic can be the same brightness but a very
// different colour. Per pixel, the strongest of the red, green and blue edges (same picture size as G).
function colourEdges(src, G) {
  const c = document.createElement("canvas"); c.width = G.w; c.height = G.h; const x = c.getContext("2d", { willReadFrequently: true }); x.drawImage(src, 0, 0, G.w, G.h);
  const d = x.getImageData(0, 0, G.w, G.h).data, n = G.w * G.h, ch = [0, 1, 2].map((k) => { const a = new Float32Array(n); for (let i = 0; i < n; i++) a[i] = d[i * 4 + k]; return sobel(a, G.w, G.h); });
  const gx = new Float32Array(n), gy = new Float32Array(n);
  for (let i = 0; i < n; i++) { let bx = 0, by = 0; for (const e of ch) { if (Math.abs(e.gx[i]) > Math.abs(bx)) bx = e.gx[i]; if (Math.abs(e.gy[i]) > Math.abs(by)) by = e.gy[i]; } gx[i] = bx; gy[i] = by; }
  return { gx, gy };
}
export function findQuad(src, guide, opts = {}) {
  const G = grayOf(src, opts.maxSide || 360), k = G.k, gd = { x: guide.x / k, y: guide.y / k, w: guide.w / k, h: guide.h / k };
  const E = opts.colour ? colourEdges(src, G) : sobel(G.g, G.w, G.h);
  const L = sideLine(E, G.w, G.h, "l", gd, 0.34), R = sideLine(E, G.w, G.h, "r", gd, 0.34), T = sideLine(E, G.w, G.h, "t", gd, 0.26), B = sideLine(E, G.w, G.h, "b", gd, 0.26);
  if (!L || !R || !T || !B) return null;
  // every mix of candidate edges: the slab is the one with a slab's shape (width/height 0.6-0.66; a bare card is 0.72, so the card's
  // own border inside the slab never wins), strong edges, and the most outward lines
  let top = null; const gA = gd.w * gd.h, want = opts.aspect || 0.625;
  for (const l of L) for (const r of R) for (const t of T) for (const b of B) {
    // a rectangle seen nearly front-on: opposite sides nearly parallel, and the corners nearly square (a turn in the hand turns all four)
    const tol = opts.rectTol || 0.16; if (Math.abs(l.s - r.s) > tol || Math.abs(t.s - b.s) > tol || Math.abs((l.s + r.s) / 2 + (t.s + b.s) / 2) > Math.min(0.1, tol)) continue;
    const qq = [meet(l, t), meet(r, t), meet(r, b), meet(l, b)];
    const wT = dist(qq[0], qq[1]), wB = dist(qq[3], qq[2]), hL = dist(qq[0], qq[3]), hR = dist(qq[1], qq[2]), asp = (wT + wB) / (hL + hR);
    if (Math.abs(asp - want) > (opts.aspTol || 0.05) || wT < gd.w * 0.45 || hL < gd.h * 0.45 || Math.max(wT, wB) / Math.min(wT, wB) > 1.25 || Math.max(hL, hR) / Math.min(hL, hR) > 1.25) continue;
    const area = (wT + wB) * (hL + hR) / 4, sc = 0.5 * (l.sc + r.sc + t.sc + b.sc) - 12 * Math.abs(asp - want) + (opts.inner ? -(opts.sizeW || 6) * Math.abs(area / gA - 1) : 4 * Math.min(1.4, area / gA));   // the outermost slab-shaped box wins (for the card inside a slab: the one the expected size)
    const off = (Math.abs(l.o - gd.x) + Math.abs(r.o - gd.x - gd.w)) / gd.w + (Math.abs(t.o - gd.y) + Math.abs(b.o - gd.y - gd.h)) / gd.h;   // people line the slab up with the frame
    const scAll = sc - (opts.offW || 3) * off;
    if (!top || scAll > top.sc) top = { sc: scAll, qq };
  }
  findQuad.dbg = { L, R, T, B, top };
  if (!top) return null;
  let q = top.qq;
  q = q.map(([x, y]) => [x * k, y * k]);
  if (opts.refine !== false) q = refineQuad(src, q) || q;
  return q;
}
// a second, finer look at each edge at 3x the detail, in a narrow band around the first answer
function refineQuad(src, q) {
  const G = grayOf(src, 1100), k = G.k, E = sobel(G.g, G.w, G.h), p = q.map(([x, y]) => [x / k, y / k]);
  const sides = [["t", p[0], p[1]], ["r", p[1], p[2]], ["b", p[3], p[2]], ["l", p[0], p[3]]], lines = {};
  for (const [s, a, b] of sides) {
    const vert = s === "l" || s === "r", mid = vert ? (a[1] + b[1]) / 2 : (a[0] + b[0]) / 2;
    const s0 = vert ? (b[0] - a[0]) / (b[1] - a[1]) : (b[1] - a[1]) / (b[0] - a[0]), o0 = vert ? (a[0] + b[0]) / 2 : (a[1] + b[1]) / 2;
    const a0 = vert ? Math.min(a[1], b[1]) : Math.min(a[0], b[0]), a1 = vert ? Math.max(a[1], b[1]) : Math.max(a[0], b[0]), len = a1 - a0;
    let best = null; const Gd = vert ? E.gx : E.gy;
    for (let ds = -0.03; ds <= 0.0301; ds += 0.005) for (let o = o0 - 5; o <= o0 + 5; o += 0.25) {
      let sc = 0, n = 0; const ss = s0 + ds;
      for (let t = a0 + len * 0.1; t <= a1 - len * 0.1; t += 2) {
        const pp = o + ss * (t - mid), xi = vert ? pp : t, yi = vert ? t : pp, x0 = xi | 0, y0 = yi | 0;
        if (x0 < 1 || y0 < 1 || x0 >= G.w - 2 || y0 >= G.h - 2) continue;
        const fx = xi - x0, fy = yi - y0, i = y0 * G.w + x0;
        sc += Math.abs((Gd[i] * (1 - fx) + Gd[i + 1] * fx) * (1 - fy) + (Gd[i + G.w] * (1 - fx) + Gd[i + G.w + 1] * fx) * fy); n++;
      }
      if (n > 10 && (!best || sc / n > best.sc)) best = { o, s: ss, mid, sc: sc / n };
    }
    if (!best) return null; lines[s] = best;
  }
  const r = [meet(lines.l, lines.t), meet(lines.r, lines.t), meet(lines.r, lines.b), meet(lines.l, lines.b)].map(([x, y]) => [x * k, y * k]);
  for (let i = 0; i < 4; i++) if (dist(r[i], q[i]) > 12 * k) return null;   // the fine look wandered off: keep the first answer
  return r;
}
// 17 Dec 23:29 (owner's photo: a clear slab on a granite worktop, never picked up): the clear plastic edge can vanish into a busy
// background, but the card inside it never does (a printed border, exactly 63 x 88 mm). So the card is found first and the slab is
// worked out around it with the same proportions the scan is cut to (SLAB). Returns the slab's corners, or null.
export function findSlabByCard(src, guide) {
  const S = 1 + 2 * SLAB.side, T = 1 + SLAB.top + SLAB.bottom, cw = guide.w / S, ch = cw / 0.716;
  const cg = { x: guide.x + guide.w * SLAB.side / S, y: guide.y + ch * SLAB.top * (guide.h / (ch * T)), w: cw, h: ch };
  const card = findQuad(src, cg, { aspect: 0.716, aspTol: 0.03, rectTol: 0.1, inner: true, sizeW: 0.6, offW: 0.6, maxSide: 480, colour: true });   // the card's own strong border decides, not the size we expect (people hold the slab smaller or bigger than the box)
  if (!card) return null;
  const Hn = homography([[0, 0], [1, 0], [1, 1], [0, 1]], card); if (!Hn) return null;
  const sq = [[-SLAB.side, -SLAB.top], [1 + SLAB.side, -SLAB.top], [1 + SLAB.side, 1 + SLAB.bottom], [-SLAB.side, 1 + SLAB.bottom]].map(([x, y]) => applyH(Hn, x, y));
  findSlabByCard.card = card; findSlabByCard.lastSrc = src;
  // where the slab's own plastic edges CAN be seen near that, use them (exact for every grader); otherwise the worked-out shape
  const xs = sq.map((p) => p[0]), ys = sq.map((p) => p[1]), bx = { x: Math.min(...xs), y: Math.min(...ys), w: Math.max(...xs) - Math.min(...xs), h: Math.max(...ys) - Math.min(...ys) };
  const real = findQuad(src, bx, { maxSide: 480 });
  if (real && real.every((p, i) => dist(p, sq[i]) < bx.h * 0.06)) return real;
  return sq;
}
// how the slab is turned: + when its right edge is nearer (looks longer) / its bottom is nearer
export function tiltOf(q) {
  const hL = dist(q[0], q[3]), hR = dist(q[1], q[2]), wT = dist(q[0], q[1]), wB = dist(q[3], q[2]);
  return { lr: (hR - hL) / ((hR + hL) / 2), ud: (wB - wT) / ((wB + wT) / 2) };
}

// ---------- flatten ----------
function homography(s, d) {   // maps s[i] -> d[i]
  const A = [], b = [];
  for (let i = 0; i < 4; i++) { const [x, y] = s[i], [u, v] = d[i]; A.push([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.push(u); A.push([0, 0, 0, x, y, 1, -v * x, -v * y]); b.push(v); }
  for (let c = 0; c < 8; c++) {
    let piv = c; for (let r = c + 1; r < 8; r++) if (Math.abs(A[r][c]) > Math.abs(A[piv][c])) piv = r;
    if (Math.abs(A[piv][c]) < 1e-12) return null;
    [A[c], A[piv]] = [A[piv], A[c]]; [b[c], b[piv]] = [b[piv], b[c]];
    for (let r = 0; r < 8; r++) if (r !== c) { const f = A[r][c] / A[c][c]; for (let k = c; k < 8; k++) A[r][k] -= f * A[c][k]; b[r] -= f * b[c]; }
  }
  const h = b.map((v, i) => v / A[i][i]); return [h[0], h[1], h[2], h[3], h[4], h[5], h[6], h[7], 1];
}
function pixelsOf(src) {
  const w = src.videoWidth || src.naturalWidth || src.width, h = src.videoHeight || src.naturalHeight || src.height;
  if (src.getContext && src.__px) return src.__px;
  const c = document.createElement("canvas"); c.width = w; c.height = h; const x = c.getContext("2d", { willReadFrequently: true }); x.drawImage(src, 0, 0);
  const px = { d: x.getImageData(0, 0, w, h).data, w, h }; if (src.getContext) src.__px = px; return px;
}
const quadH = (q, W, H) => homography([[0, 0], [W - 1, 0], [W - 1, H - 1], [0, H - 1]], q);   // output px -> source px
const mulH = (A, B) => { const r = []; for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) r.push(A[i * 3] * B[j] + A[i * 3 + 1] * B[3 + j] + A[i * 3 + 2] * B[6 + j]); return r.map((v) => v / r[8]); };
const applyH = (Hm, x, y) => { const z = Hm[6] * x + Hm[7] * y + Hm[8]; return [(Hm[0] * x + Hm[1] * y + Hm[2]) / z, (Hm[3] * x + Hm[4] * y + Hm[5]) / z]; };
// the slab, flattened to W x H: returns RGBA Uint8ClampedArray
export function warpQuad(src, q, W, H) { const Hm = quadH(q, W, H); return Hm ? warpH(src, Hm, W, H) : null; }
export function warpH(src, Hm, W, H) {
  const P = pixelsOf(src), out = new Uint8ClampedArray(W * H * 4), d = P.d, sw = P.w, sh = P.h;
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const z = Hm[6] * x + Hm[7] * y + Hm[8], u = (Hm[0] * x + Hm[1] * y + Hm[2]) / z, v = (Hm[3] * x + Hm[4] * y + Hm[5]) / z, o = (y * W + x) * 4;
    const x0 = Math.floor(u), y0 = Math.floor(v);
    if (x0 < 0 || y0 < 0 || x0 >= sw - 1 || y0 >= sh - 1) { out[o] = out[o + 1] = out[o + 2] = 255; out[o + 3] = 0; continue; }
    const fx = u - x0, fy = v - y0, i = (y0 * sw + x0) * 4, j = i + sw * 4;
    for (let c = 0; c < 3; c++) out[o + c] = (d[i + c] * (1 - fx) + d[i + 4 + c] * fx) * (1 - fy) + (d[j + c] * (1 - fx) + d[j + 4 + c] * fx) * fy;
    out[o + 3] = 255;
  }
  return out;
}
// least-squares homography from point pairs (P -> Q), h33 = 1, points normalised for stability
function fitH(P, Q, idx) {
  const n = idx.length; if (n < 4) return null;
  let mx = 0, my = 0, ux = 0, uy = 0; for (const i of idx) { mx += P[i][0] / n; my += P[i][1] / n; ux += Q[i][0] / n; uy += Q[i][1] / n; }
  let sp = 0, sq = 0; for (const i of idx) { sp += Math.hypot(P[i][0] - mx, P[i][1] - my) / n; sq += Math.hypot(Q[i][0] - ux, Q[i][1] - uy) / n; }
  const kp = Math.SQRT2 / (sp || 1), kq = Math.SQRT2 / (sq || 1), M = Array.from({ length: 8 }, () => new Float64Array(8)), v = new Float64Array(8);
  for (const i of idx) {
    const x = (P[i][0] - mx) * kp, y = (P[i][1] - my) * kp, u = (Q[i][0] - ux) * kq, w = (Q[i][1] - uy) * kq;
    const r1 = [x, y, 1, 0, 0, 0, -u * x, -u * y], r2 = [0, 0, 0, x, y, 1, -w * x, -w * y];
    for (let a = 0; a < 8; a++) { v[a] += r1[a] * u + r2[a] * w; for (let b = 0; b < 8; b++) M[a][b] += r1[a] * r1[b] + r2[a] * r2[b]; }
  }
  for (let c = 0; c < 8; c++) { let piv = c; for (let r = c + 1; r < 8; r++) if (Math.abs(M[r][c]) > Math.abs(M[piv][c])) piv = r; if (Math.abs(M[piv][c]) < 1e-12) return null;
    [M[c], M[piv]] = [M[piv], M[c]]; [v[c], v[piv]] = [v[piv], v[c]];
    for (let r = 0; r < 8; r++) if (r !== c) { const f = M[r][c] / M[c][c]; for (let k = c; k < 8; k++) M[r][k] -= f * M[c][k]; v[r] -= f * v[c]; } }
  const h = Array.from(v, (x, i) => x / M[i][i]), Hn = [h[0], h[1], h[2], h[3], h[4], h[5], h[6], h[7], 1];
  const Tp = [kp, 0, -kp * mx, 0, kp, -kp * my, 0, 0, 1], Tqi = [1 / kq, 0, ux, 0, 1 / kq, uy, 0, 0, 1];
  return mulH(Tqi, mulH(Hn, Tp));
}
function ransacH(P, Q, thr, iters = 300) {
  const n = P.length; if (n < 8) return null; let best = null, bestIn = [];
  let seed = 12345; const rnd = () => ((seed = (seed * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff);
  for (let it = 0; it < iters; it++) {
    const pick = new Set(); while (pick.size < 4) pick.add(Math.floor(rnd() * n));
    const Hm = fitH(P, Q, [...pick]); if (!Hm) continue;
    const inl = []; for (let i = 0; i < n; i++) { const [x, y] = applyH(Hm, P[i][0], P[i][1]); if (Math.hypot(x - Q[i][0], y - Q[i][1]) < thr) inl.push(i); }
    if (inl.length > bestIn.length) { bestIn = inl; best = Hm; }
  }
  if (bestIn.length < Math.max(8, n * 0.3)) return null;
  for (let k = 0; k < 2; k++) { const Hm = fitH(P, Q, bestIn); if (!Hm) break; best = Hm; const inl = []; for (let i = 0; i < n; i++) { const [x, y] = applyH(best, P[i][0], P[i][1]); if (Math.hypot(x - Q[i][0], y - Q[i][1]) < thr) inl.push(i); } bestIn = inl; }
  return { H: best, inliers: bestIn.length, of: n };
}
const grayPx = (px, W, H) => { const g = new Float32Array(W * H); for (let i = 0; i < W * H; i++) g[i] = px[i * 4] * 0.299 + px[i * 4 + 1] * 0.587 + px[i * 4 + 2] * 0.114; return g; };
// how frame i lines up with the reference, inside the flattened slab: points followed from the reference's flattened picture to this
// frame's (glare spots don't follow and are thrown out), and the leftover perspective fitted to them. Returns a homography
// reference-flat px -> this-frame-flat px (at the small size), or null.
function alignFlat(refG, curG, w, h) {
  const pts = kCorners(refG, w, h, { x0: w * 0.04, y0: h * 0.03, x1: w * 0.96, y1: h * 0.97 }, 260);
  if (pts.length < 12) return null;
  const A = kPyr(refG, w, h, 4), B = kPyr(curG, w, h, 4), flat = []; for (const [x, y] of pts) flat.push(x, y);
  const fw = kLk(A, B, flat, 6, 14), bw = kLk(B, A, fw, 6, 14), P = [], Q = [];
  for (let i = 0; i < pts.length; i++) { const x = fw[2 * i], y = fw[2 * i + 1]; if (!isFinite(x) || !isFinite(bw[2 * i])) continue;
    if (Math.hypot(bw[2 * i] - pts[i][0], bw[2 * i + 1] - pts[i][1]) > 1) continue; P.push(pts[i]); Q.push([x, y]); }
  const r = ransacH(P, Q, 1.5); return r ? r.H : null;
}

// ---------- blend without glare ----------
// For every pixel: the frames' brightness is sorted; glare only ever makes a pixel brighter, so the reference is the second-darkest
// value (the darkest alone is noisy), and every frame within a small step of it is averaged. A glare spot is in a different place in
// each tilted frame, so it is dropped wherever another frame saw that spot clean.
export function fuseFrames(list, W, H) {
  // smooth weights, worked out at a quarter size and blurred, so the blend has no speckles where frames disagree by a little
  const n = list.length, out = new Uint8ClampedArray(W * H * 4); if (n === 1) return list[0].slice();
  const f = 4, w = Math.ceil(W / f), h = Math.ceil(H / f), Ls = list.map(() => new Float32Array(w * h)), cnt = new Float32Array(w * h);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const o = (y * W + x) * 4, j = ((y / f) | 0) * w + ((x / f) | 0); if (!list[0][o + 3]) continue; cnt[j]++; for (let i = 0; i < n; i++) { const p = list[i]; Ls[i][j] += p[o + 3] ? p[o] * 0.3 + p[o + 1] * 0.59 + p[o + 2] * 0.11 : 999; } }
  for (let i = 0; i < n; i++) for (let j = 0; j < w * h; j++) Ls[i][j] = cnt[j] ? Ls[i][j] / cnt[j] : 999;
  // 17 Dec 21:15 (owner: "I still see my fingers and like shadow"): the reference is a lower-middle look (~35%), so a finger's shadow
  // seen in one or two looks is left out just like glare is
  const refIdx = Math.min(n - 1, Math.round(0.35 * (n - 1))), Wt = list.map(() => new Float32Array(w * h)), tmp = new Float32Array(n);
  for (let j = 0; j < w * h; j++) {
    for (let i = 0; i < n; i++) tmp[i] = Ls[i][j]; const srt = Array.from(tmp).sort((p, q) => p - q), ref = srt[Math.min(refIdx, n - 1)];
    for (let i = 0; i < n; i++) { const e = Math.max(0, Ls[i][j] - ref - 6), dk = Math.max(0, ref - Ls[i][j] - 10); Wt[i][j] = Ls[i][j] > 900 ? 0 : 1 / (1 + (e / 9) ** 2) / (1 + (dk / 10) ** 2); }
  }
  const blur = (a) => { const t = new Float32Array(w * h), o = new Float32Array(w * h), R = 2;
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { let s = 0, c = 0; for (let k = -R; k <= R; k++) { const xx = x + k; if (xx >= 0 && xx < w) { s += a[y * w + xx]; c++; } } t[y * w + x] = s / c; }
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { let s = 0, c = 0; for (let k = -R; k <= R; k++) { const yy = y + k; if (yy >= 0 && yy < h) { s += t[yy * w + x]; c++; } } o[y * w + x] = s / c; } return o; };
  const Wb = Wt.map(blur);
  for (let y = 0; y < H; y++) {
    const fy = Math.min(h - 1.001, Math.max(0, y / f - 0.5)), y0 = fy | 0, ty = fy - y0;
    for (let x = 0; x < W; x++) {
      const fx = Math.min(w - 1.001, Math.max(0, x / f - 0.5)), x0 = fx | 0, tx = fx - x0, j = y0 * w + x0, o = (y * W + x) * 4;
      let r = 0, g = 0, b = 0, sw = 0;
      for (let i = 0; i < n; i++) { const p = list[i]; if (!p[o + 3]) continue; const A = Wb[i];
        const wt = (A[j] * (1 - tx) + A[j + 1] * tx) * (1 - ty) + (A[j + w] * (1 - tx) + A[j + w + 1] * tx) * ty + 1e-4;
        r += p[o] * wt; g += p[o + 1] * wt; b += p[o + 2] * wt; sw += wt; }
      if (!sw) { out[o] = out[o + 1] = out[o + 2] = 255; } else { out[o] = r / sw; out[o + 1] = g / sw; out[o + 2] = b / sw; }
      out[o + 3] = 255;
    }
  }
  return out;
}

// ---------- make it look scanned ----------
export function finishScan(px, W, H, opts = {}) {
  const d = new Uint8ClampedArray(px), n = W * H;
  // white balance from the label: the brightest, least coloured pixels in the top 22% (the label's white card stock)
  const cand = [];
  for (let y = Math.round(H * 0.02); y < H * 0.22; y += 2) for (let x = Math.round(W * 0.05); x < W * 0.95; x += 2) {
    const o = (y * W + x) * 4, r = d[o], g = d[o + 1], b = d[o + 2], mx = Math.max(r, g, b), mn = Math.min(r, g, b);
    if (mx > 90 && mx - mn < 0.25 * mx) cand.push([r + g + b, r, g, b]);
  }
  let gr = 1, gg = 1, gb = 1;
  if (cand.length > 50) {
    cand.sort((a, b) => b[0] - a[0]); const top = cand.slice(0, Math.max(20, Math.round(cand.length * 0.15)));
    const mr = top.reduce((s, c) => s + c[1], 0) / top.length, mg = top.reduce((s, c) => s + c[2], 0) / top.length, mb = top.reduce((s, c) => s + c[3], 0) / top.length;
    // owner, 17 Dec 18:37: "it should not standardize to the same look": only the room's colour cast is taken out (the label's white is
    // made neutral, half-way), never a set look; each slab keeps its own colours and brightness
    const avg = (mr + mg + mb) / 3, half = (v) => 1 + (avg / v - 1) * 0.6; gr = clamp(half(mr), 0.8, 1.25); gg = clamp(half(mg), 0.8, 1.25); gb = clamp(half(mb), 0.8, 1.25);
  }
  for (let i = 0; i < n; i++) { const o = i * 4; d[o] = d[o] * gr; d[o + 1] = d[o + 1] * gg; d[o + 2] = d[o + 2] * gb; }
  // tones: only a gentle lift when the photo is flat (dim room): at most half-way to full range, one curve for all colours
  const K = opts.keep, kn = K ? K.reduce((t, v) => t + v, 0) : n;
  const hist = new Uint32Array(256); for (let i = 0; i < n; i++) { if (K && !K[i]) continue; const o = i * 4; hist[Math.round(clamp(d[o] * 0.3 + d[o + 1] * 0.59 + d[o + 2] * 0.11, 0, 255))]++; }
  let lo = 0, hi = 255, acc = 0; for (; lo < 255; lo++) { acc += hist[lo]; if (acc > kn * 0.005) break; } acc = 0; for (; hi > 0; hi--) { acc += hist[hi]; if (acc > kn * 0.005) break; }
  const mix = opts.punch ? 0.75 : 0.5;   // 18 Dec 00:16 (owner: "up the contrast of the slab"): the tones are stretched most of the way, not half
  if (hi - lo > 60 && hi - lo < 245) { const a = 250 / (hi - lo); for (let i = 0; i < n; i++) { const o = i * 4; for (let c = 0; c < 3; c++) { const v = d[o + c]; d[o + c] = v + (((v - lo) * a + 3) - v) * mix; } } }
  if (opts.punch) for (let i = 0; i < n; i++) {   // a gentle S-curve and a touch more colour, like a scanner's output
    const o = i * 4, Lm = (d[o] * 0.3 + d[o + 1] * 0.59 + d[o + 2] * 0.11);
    for (let c = 0; c < 3; c++) { let v = clamp(d[o + c], 0, 255) / 255; v = v < 0.5 ? 0.5 * Math.pow(2 * v, 1.12) : 1 - 0.5 * Math.pow(2 * (1 - v), 1.12); d[o + c] = Lm + (v * 255 - Lm) * 1.07; }
  }
  // crisp: unsharp mask (box blur radius 2, 60%)
  const amt = opts.sharpen == null ? 0.45 : opts.sharpen;
  if (amt > 0) {
    const bl = new Float32Array(n * 3), tmp = new Float32Array(n * 3), R = 2, D = 2 * R + 1;
    for (let y = 0; y < H; y++) for (let c = 0; c < 3; c++) { let s = 0; for (let x = -R; x <= R; x++) s += d[(y * W + clamp(x, 0, W - 1)) * 4 + c]; for (let x = 0; x < W; x++) { tmp[(y * W + x) * 3 + c] = s / D; s += d[(y * W + clamp(x + R + 1, 0, W - 1)) * 4 + c] - d[(y * W + clamp(x - R, 0, W - 1)) * 4 + c]; } }
    for (let x = 0; x < W; x++) for (let c = 0; c < 3; c++) { let s = 0; for (let y = -R; y <= R; y++) s += tmp[(clamp(y, 0, H - 1) * W + x) * 3 + c]; for (let y = 0; y < H; y++) { bl[(y * W + x) * 3 + c] = s / D; s += tmp[(clamp(y + R + 1, 0, H - 1) * W + x) * 3 + c] - tmp[(clamp(y - R, 0, H - 1) * W + x) * 3 + c]; } }
    for (let i = 0; i < n; i++) for (let c = 0; c < 3; c++) { const o = i * 4 + c; d[o] = d[o] + amt * (d[o] - bl[i * 3 + c]); }
  }
  return d;
}
// the slab alone, edge to edge like a grader's scan (that's what AR and the display case expect); m: an optional white margin
export function onWhite(px, W, H, m = 0) {
  m = Math.round(m); const c = document.createElement("canvas"); c.width = W + 2 * m; c.height = H + 2 * m; const x = c.getContext("2d");
  x.fillStyle = "#fff"; x.fillRect(0, 0, c.width, c.height);
  const t = document.createElement("canvas"); t.width = W; t.height = H; t.getContext("2d").putImageData(new ImageData(px, W, H), 0, 0);
  x.drawImage(t, m, m); return c;
}
const SLAB_ASPECTS = [0.616, 0.625, 0.636, 0.643];   // PSA, CGC, BGS, SGC (width / height)
export function aspectOf(q) {
  const a = (dist(q[0], q[1]) + dist(q[3], q[2])) / (dist(q[0], q[3]) + dist(q[1], q[2]));
  let best = a; for (const s of SLAB_ASPECTS) if (Math.abs(s - a) < 0.02 && Math.abs(s - a) < Math.abs(best - a) + 1e-9) best = s;
  return clamp(best, 0.55, 0.72);
}
// frames: [{src, q}] with the most front-on first. Returns a canvas: the finished scan.
// The first frame's edges set the crop; every other frame is lined up to it by following points across the slab (so small errors
// in finding each frame's edges never double the picture), then the frames are blended without glare.
// every scan comes out this size, the card in the same place (from graders' slabs: sides 13% of the card's width, above the card 43% of
// its height for the label, below it 9%)
// 18 Dec 00:16 (owner: "the black is a bit too jarring, maybe grey"): the surround is a soft dark grey
const FILL = [64, 66, 70];
const SLAB = { side: 0.13, top: 0.43, bottom: 0.09 }, SCAN_W = 1000, SCAN_H = Math.round(1000 * (1 + SLAB.top + SLAB.bottom) / ((1 + 2 * SLAB.side) * 0.716));
const expandQ = (q, m) => { const Hn = homography([[0, 0], [1, 0], [1, 1], [0, 1]], q); return Hn ? [[-m, -m], [1 + m, -m], [1 + m, 1 + m], [-m, 1 + m]].map(([x, y]) => applyH(Hn, x, y)) : q; };
export function scanFromFrames(frames, outW = 1000, info) {
  if (!frames.length) return null;
  // 17 Dec 2026 20:55 (owner: "the back is tilted", "the back of my hand is still showing"): the looks are flattened with a margin
  // around the slab, then polishSlab squares it up on the card inside (a card is an exact rectangle), finds the slab's real edges
  // and darkens what shows through the clear plastic, like a grader's scan on black
  const M = 0.09, fr = frames.map((f) => ({ src: f.src, q: expandQ(f.q, M) }));
  const asp = aspectOf(frames[0].q), W = Math.round(outW * (1 + 2 * M)), H = Math.round((outW / asp) * (1 + 2 * M)), sw = 560, sh = Math.round(sw * H / W), k = W / sw;
  const H0 = quadH(fr[0].q, W, H); if (!H0) return null;
  const S = [k, 0, 0, 0, k, 0, 0, 0, 1], Si = [1 / k, 0, 0, 0, 1 / k, 0, 0, 0, 1];
  const refSmall = grayPx(warpH(fr[0].src, mulH(H0, S), sw, sh), sw, sh), list = [warpH(fr[0].src, H0, W, H)], used = [0];
  for (let i = 1; i < fr.length; i++) {
    const Hi = quadH(fr[i].q, W, H) || H0, cur = warpH(fr[i].src, mulH(Hi, S), sw, sh);
    const R = alignFlat(refSmall, grayPx(cur, sw, sh), sw, sh); if (!R) continue;   // couldn't line it up: leave it out rather than blur
    list.push(warpH(fr[i].src, mulH(Hi, mulH(S, mulH(R, Si))), W, H)); used.push(i);
  }
  if (info) { info.used = used; info.size = [W, H]; }
  const fused = onWhite(fuseFrames(list, W, H), W, H);
  let pol = polishSlab(fused, M, info);
  if (!pol) { const c = cropMargin(fused, M); pol = document.createElement("canvas"); pol.width = SCAN_W; pol.height = SCAN_H; pol.getContext("2d").drawImage(c, 0, 0, SCAN_W, SCAN_H); }   // same size either way
  // 18 Dec 00:16 (owner: "it doesn't fill up the whole space"): cut in to what was kept (the label and the card), so the slab fills
  // the picture, then bring it back to the standard size; the colour work and extra contrast go on the kept part only
  if (pol.keep) pol = fillOut(pol);
  const W2 = pol.width, H2 = pol.height, px = pol.getContext("2d").getImageData(0, 0, W2, H2).data, keep = pol.keep;
  const f = finishScan(px, W2, H2, { keep, punch: true });
  if (keep) for (let i = 0; i < W2 * H2; i++) if (!keep[i]) { f[i * 4] = FILL[0]; f[i * 4 + 1] = FILL[1]; f[i * 4 + 2] = FILL[2]; }
  return onWhite(f, W2, H2);
}
function fillOut(c) {
  const W = c.width, H = c.height, k = c.keep; let x0 = W, y0 = H, x1 = 0, y1 = 0;
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) if (k[y * W + x]) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
  if (x1 <= x0 || y1 <= y0) return c;
  const m = Math.round(W * 0.025); x0 = Math.max(0, x0 - m); y0 = Math.max(0, y0 - m); x1 = Math.min(W - 1, x1 + m); y1 = Math.min(H - 1, y1 + m);
  const bw = x1 - x0 + 1, bh = y1 - y0 + 1, sc = Math.min(W / bw, H / bh), dw = Math.round(bw * sc), dh = Math.round(bh * sc), dx = Math.round((W - dw) / 2), dy = Math.round((H - dh) / 2);
  const o = document.createElement("canvas"); o.width = W; o.height = H; const g = o.getContext("2d"); g.fillStyle = `rgb(${FILL})`; g.fillRect(0, 0, W, H);
  g.imageSmoothingQuality = "high"; g.drawImage(c, x0, y0, bw, bh, dx, dy, dw, dh);
  // the kept-pixels mask, moved the same way
  const nk = new Uint8Array(W * H); for (let y = 0; y < dh; y++) { const sy = Math.min(H - 1, y0 + Math.floor(y / sc)); for (let x = 0; x < dw; x++) { const sx = Math.min(W - 1, x0 + Math.floor(x / sc)); nk[(y + dy) * W + x + dx] = k[sy * W + sx]; } }
  o.keep = nk; return o;
}
function cropMargin(c, M) { const W = Math.round(c.width / (1 + 2 * M)), H = Math.round(c.height / (1 + 2 * M)), o = document.createElement("canvas"); o.width = W; o.height = H; o.getContext("2d").drawImage(c, -Math.round(c.width * M / (1 + 2 * M)), -Math.round(c.height * M / (1 + 2 * M))); return o; }

// Square the slab up on the card inside it (a card is an exact 63 x 88 mm rectangle, so if it isn't square the whole picture is tilted),
// then crop off the margin and darken what shows through the clear plastic. Returns a canvas, or null to keep the plain crop.
export function polishSlab(src, M, info) {
  const sw0 = src.width, sh0 = src.height;
  const cw0 = sw0 * 0.66, guide = { x: (sw0 - cw0) / 2, y: sh0 * 0.345, w: cw0, h: cw0 / 0.716 };
  const card = findQuad(src, guide, { aspect: 0.716, aspTol: 0.022, maxSide: 560, rectTol: 0.06, inner: true, colour: true });   // the card itself, not the slab or its well
  if (!card) { if (info) info.polish = "no card"; return null; }
  const cwd = (dist(card[0], card[1]) + dist(card[3], card[2])) / 2, chd = (dist(card[0], card[3]) + dist(card[1], card[2])) / 2;
  if (cwd < sw0 * 0.48 || cwd > sw0 * 0.8 || Math.abs(cwd / chd - 0.716) > 0.035) { if (info) info.polish = "card unsure"; return null; }
  // the card, made exactly rectangular where it is (same middle, same size): the small turn or tilt left over is taken out of everything
  const cx = card.reduce((t, p) => t + p[0], 0) / 4, cy = card.reduce((t, p) => t + p[1], 0) / 4, w2 = cwd / 2, h2 = cwd / 0.716 / 2;
  const rect = [[cx - w2, cy - h2], [cx + w2, cy - h2], [cx + w2, cy + h2], [cx - w2, cy + h2]];
  const Hc = homography(rect, card); if (!Hc) return null;
  const big = rect.some((r, i) => dist(r, card[i]) > sw0 * 0.1);   // a very big change means the card may be misread: don't straighten, only darken around it
  const fixed = big ? src.getContext("2d").getImageData(0, 0, sw0, sh0).data : warpH(src, Hc, sw0, sh0);
  const cardOut = big ? card : rect;
  // 17 Dec 21:28 (owner: "the front is smaller than the back? can both be always the same size"): the slab is cut out around the card
  // with the same proportions every time (the card sits in the same place on every grader's slab), so every scan, front and back,
  // comes out the same size with the card in the same place; and nothing but the card and the label is kept (no fingers, no table)
  const cq = cardOut, cxs = cq.map((p) => p[0]), cys = cq.map((p) => p[1]);
  const c0 = Math.min(...cxs), c1 = Math.max(...cxs), r0 = Math.min(...cys), r1 = Math.max(...cys), cw = c1 - c0, ch = r1 - r0;
  const X0 = c0 - SLAB.side * cw, Y0 = r0 - SLAB.top * ch, SW = cw * (1 + 2 * SLAB.side), SH = ch * (1 + SLAB.top + SLAB.bottom);
  const W = SCAN_W, H = SCAN_H, k = W / SW;
  const out = document.createElement("canvas"); out.width = W; out.height = H; const g = out.getContext("2d"); g.fillStyle = "#151515"; g.fillRect(0, 0, W, H);
  const tmp = document.createElement("canvas"); tmp.width = sw0; tmp.height = sh0; tmp.getContext("2d").putImageData(new ImageData(fixed, sw0, sh0), 0, 0);
  g.drawImage(tmp, X0, Y0, SW, SH, 0, 0, W, H);
  const d = g.getImageData(0, 0, W, H), p = d.data, q = cq.map(([x, y]) => [(x - X0) * k, (y - Y0) * (H / SH)]);
  const Hin = homography(q, [[0, 0], [1, 0], [1, 1], [0, 1]]), inCard = (x, y) => { const [u, v] = applyH(Hin, x, y); const e = 0.006; return u > -e && u < 1 + e && v > -e && v < 1 + e; };
  const kc0 = (c0 - X0) * k, kc1 = (c1 - X0) * k, kr0 = (r0 - Y0) * (H / SH), lab0 = kc0 - cw * k * 0.03, lab1 = kc1 + cw * k * 0.03, labTop = H * 0.015, pad = Math.round(W * 0.006);
  // the label itself: the bright rows of the band (its white card), plus a little above for the grader's name strip; the clear plastic
  // between the label and the card (where a hand shows through) goes dark too
  // 18 Dec 00:07 (owner: "the in between transparent part, can it also be black like the sides"): only the label holder itself is kept,
  // found by its own frame edges; the clear plastic around it and between it and the card goes the same flat dark as the sides
  const kr1 = (r1 - Y0) * (H / SH), lr = labelRect(p, W, H, kc0, kc1, kr0, kr1 - kr0);
  const lb = lr || labelBox(p, W, H, kr0, kc0, kc1), lTop = lr ? lr[1] : lb ? Math.max(labTop, lb[1] - H * 0.04) : labTop, lBot = lr ? lr[3] : lb ? Math.min(kr0 - pad, lb[3] + H * 0.006) : kr0 - pad;
  const keep = new Uint8Array(W * H).fill(1);
  const dark = (o) => { keep[o >> 2] = 0; p[o] = FILL[0]; p[o + 1] = FILL[1]; p[o + 2] = FILL[2]; };   // one flat colour, like a scanner lid (no shadows of hands or the table)
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    if (y < kr0 - pad) { if (x >= (lb ? (lr ? lb[0] : Math.max(lab0, lb[0])) : lab0) && x < (lb ? (lr ? lb[2] : Math.min(lab1, lb[2])) : lab1) && y >= lTop && y < lBot) continue; }   // the label, with the grader's name
    else if (inCard(x, y)) continue;   // the card
    dark((y * W + x) * 4);
  }
  g.putImageData(d, 0, 0);
  if (info) { info.polish = big ? "darkened only" : "ok"; info.card = card; }
  out.keep = keep;
  return out;
}
// the label holder: a rectangle above the card with strong edges all round (its frame against the clear plastic). Its top, bottom and
// sides are the strongest straight edges where a grader's label can be. Returns [x0, y0, x1, y1] or null.
export function labelRect(p, W, H, c0, c1, cardTop, ch) {
  const L = (x, y) => { const o = (y * W + x) * 4; return p[o] * 0.3 + p[o + 1] * 0.59 + p[o + 2] * 0.11; }, cw = c1 - c0;
  const row = (y) => { if (y < 2 || y >= H - 2) return 0; let e = 0, n = 0; for (let x = Math.round(c0 + cw * 0.06); x < c1 - cw * 0.06; x += 2) { e += Math.abs(L(x, y + 2) - L(x, y - 2)); n++; } return e / (n || 1); };
  const pk = (f, a, b) => { let bv = 0, bi = -1; for (let v = Math.round(Math.max(2, a)); v <= Math.min(b, 1e9); v++) { const e = f(v); if (e > bv) { bv = e; bi = v; } } return [bi, bv]; };
  const [yb, eb] = pk(row, cardTop - ch * 0.17, cardTop - ch * 0.015), [yt, et] = pk(row, cardTop - ch * 0.47, cardTop - ch * 0.27);
  if (yb < 0 || yt < 0 || eb < 12 || et < 12) return null;
  const col = (x) => { if (x < 2 || x >= W - 2) return 0; let e = 0, n = 0; for (let y = yt + 4; y < yb - 4; y += 2) { e += Math.abs(L(x + 2, y) - L(x - 2, y)); n++; } return e / (n || 1); };
  const [xl, el] = pk(col, c0 - cw * 0.08, c0 + cw * 0.05), [xr, er] = pk(col, c1 - cw * 0.05, c1 + cw * 0.08);
  if (xl < 0 || xr < 0 || el < 10 || er < 10) return null;
  const h = yb - yt; if (h < ch * 0.15 || h > ch * 0.45) return null;
  return [xl - 1, yt - 1, xr + 2, yb + 2];
}
// the label: the band above the card where the rows are mostly bright or busy (printing); returns [x0, y0, x1, y1] or null
function labelBox(p, W, H, cardTop, cx0, cx1) {
  const y1max = Math.round(cardTop - W * 0.02), rows = [];
  for (let y = Math.round(W * 0.03); y < y1max; y++) { let n = 0, c = 0; for (let x = Math.round(cx0); x < cx1; x += 2) { const o = (y * W + x) * 4, L = p[o] * 0.3 + p[o + 1] * 0.59 + p[o + 2] * 0.11, sat = Math.max(p[o], p[o + 1], p[o + 2]) - Math.min(p[o], p[o + 1], p[o + 2]); if (L > 140 && sat < 45) n++; c++; } rows.push([y, n / c]); }   // white label stock, not a pink finger
  let bs = -1, be = -1, s = -1; for (const [y, f] of rows) { if (f > 0.45) { if (s < 0) s = y; if (y - s > be - bs) { bs = s; be = y; } } else s = -1; }
  if (bs < 0 || be - bs < W * 0.08) return null;
  // trim plain rows off both ends (clear plastic with something light behind it): the label's rows carry printing, plain plastic doesn't
  const ink = (y) => { let e = 0, c = 0; for (let x = Math.round(cx0) + 2; x < cx1 - 2; x += 2) { const o = (y * W + x) * 4; e += Math.abs(p[o] - p[o - 8]) + Math.abs(p[o + 1] - p[o - 7]); c++; } return e / (c || 1); };
  const inks = []; for (let y = bs; y <= be; y++) inks.push(ink(y)); const med = [...inks].sort((a, b) => a - b)[inks.length >> 1];
  while (bs < be && ink(bs) < med * 0.25 && ink(bs + 1) < med * 0.25) bs++; while (be > bs && ink(be) < med * 0.25 && ink(be - 1) < med * 0.25) be--;
  let xa = cx0, xb = cx1;
  const colOk = (x) => { let n = 0, c = 0; for (let y = bs; y <= be; y += 2) { const o = (y * W + x) * 4; if (p[o] * 0.3 + p[o + 1] * 0.59 + p[o + 2] * 0.11 > 140) n++; c++; } return n / c > 0.35; };
  while (xa > W * 0.04 && colOk(Math.round(xa - 2))) xa -= 2; while (xb < W * 0.96 && colOk(Math.round(xb + 2))) xb += 2;
  const m = W * 0.012; return [xa - m, bs - m, xb + m, be + m];
}

// ---------- the camera screen ----------
const CSS = `
.ssc{position:fixed;inset:0;z-index:9999;color:#fff;font:600 15px Poppins,system-ui,sans-serif;background:radial-gradient(120% 90% at 50% 45%,#f2192b 0%,#e80012 45%,#a8000d 100%);overflow:hidden}
.ssc .cam{position:absolute;border-radius:50%;overflow:hidden;background:#3a0006;box-shadow:0 0 0 4px rgba(255,255,255,.95),0 18px 50px rgba(0,0,0,.35);transition:box-shadow .25s}
.ssc .cam.ok{box-shadow:0 0 0 4px #fff,0 0 0 10px rgba(255,255,255,.28),0 18px 50px rgba(0,0,0,.35)}
.ssc .cam video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.ssc .qv{position:absolute;left:0;top:0;pointer-events:none}.ssc .qv polygon{fill:rgba(61,220,132,.12);stroke:#3ddc84;stroke-width:3;stroke-linejoin:round}
.ssc .guide{position:absolute;border:3px dashed rgba(255,255,255,.9);border-radius:12px;pointer-events:none;transition:border-color .2s}
.ssc .cam.ok .guide{border:2px solid #fff}
.ssc svg.ring{position:absolute;left:0;top:0;pointer-events:none;overflow:visible}
.ssc svg.ring line{stroke:rgba(255,255,255,.28);stroke-width:4;stroke-linecap:round;transition:stroke .3s}
.ssc svg.ring line.on{stroke:#fff}
.ssc .top{position:absolute;left:0;right:0;top:0;z-index:6;padding:calc(14px + env(safe-area-inset-top)) 16px 0;display:flex;justify-content:space-between;align-items:center}
.ssc .top b{font-size:17px;font-weight:800;letter-spacing:.2px}.ssc button{font:700 14px Poppins,system-ui,sans-serif;border:0;border-radius:999px;padding:10px 18px;cursor:pointer}
.ssc .x{background:rgba(255,255,255,.2);color:#fff}
.ssc .lt{background:rgba(255,255,255,.2);color:#fff;padding:9px 13px;display:flex;align-items:center}.ssc .lt[hidden]{display:none}.ssc .lt[aria-pressed="true"]{background:#ffd54a;color:#111}
.ssc .say{position:absolute;left:0;right:0;z-index:2;text-align:center;padding:0 28px;font-size:22px;font-weight:800;line-height:1.25}
.ssc .say small{display:block;font-size:14px;font-weight:600;opacity:.9;margin-top:6px}
.ssc .steps{position:absolute;left:0;right:0;z-index:2;display:flex;justify-content:center;gap:8px}
.ssc .steps i{width:8px;height:8px;border-radius:50%;background:rgba(255,255,255,.35);transition:all .25s}.ssc .steps i.on{background:#fff;width:22px;border-radius:5px}
.ssc .arw{position:absolute;z-index:2;width:44px;height:44px;margin:-22px 0 0 -22px;display:none;align-items:center;justify-content:center;border-radius:50%;background:#fff;color:#e80012;font-size:26px;font-weight:900;box-shadow:0 6px 18px rgba(0,0,0,.25)}
.ssc .arw.show{display:flex;animation:sscNudge 1.1s ease-in-out infinite}
@keyframes sscNudge{0%,100%{transform:translate(0,0)}50%{transform:translate(var(--nx),var(--ny))}}
.ssc .tapgo{position:absolute;z-index:3;left:50%;transform:translateX(-50%);background:#fff;color:#e80012;font-size:15px;padding:13px 20px;box-shadow:0 8px 22px rgba(0,0,0,.25);white-space:nowrap}
.ssc .intro{position:absolute;inset:0;z-index:5;display:flex;flex-direction:column;justify-content:center;align-items:center;gap:18px;padding:24px;background:radial-gradient(120% 90% at 50% 45%,#f2192b 0%,#e80012 45%,#a8000d 100%)}
.ssc .intro h3{margin:0;font-size:24px;font-weight:800;text-align:center}
.ssc .intro ol{list-style:none;margin:0;padding:0;display:grid;gap:12px;max-width:330px;width:100%}
.ssc .intro li{display:flex;gap:12px;align-items:center;font-size:16px;font-weight:600;line-height:1.3;background:rgba(255,255,255,.12);border-radius:14px;padding:12px 14px}
.ssc .intro li b{flex:none;width:30px;height:30px;border-radius:50%;background:#fff;color:#e80012;display:flex;align-items:center;justify-content:center;font-weight:900}
.ssc .intro .go{background:#fff;color:#e80012;font-size:17px;padding:14px 46px;margin-top:6px}
.ssc .guide{border-width:3px !important}
.ssc .res{position:absolute;inset:0;z-index:8;background:#f6f5f2;color:#111;display:flex;flex-direction:column;align-items:center;padding:calc(16px + env(safe-area-inset-top)) 16px calc(16px + env(safe-area-inset-bottom));gap:12px}
.ssc .res h3{margin:0;font-size:19px;font-weight:800}.ssc .res p{margin:0;font-size:13px;color:#555;text-align:center;max-width:340px}
.ssc .res img{flex:1;min-height:0;max-width:100%;object-fit:contain;filter:drop-shadow(0 8px 22px rgba(0,0,0,.2))}
.ssc .busy.flip{font-size:24px;text-align:center}.ssc .busy.flip:before{content:"↻";border:0;width:auto;height:auto;font-size:52px;animation:sscSpin 1.6s ease-in-out infinite}
.ssc .res .pics{flex:1;min-height:0;display:flex;gap:14px;justify-content:center;align-items:stretch;width:100%;padding:6px 0}
.ssc .res figure{margin:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px;min-width:0;min-height:0;flex:1}
.ssc .res figure img{flex:0 1 auto;min-height:0;max-height:calc(100% - 26px);max-width:100%;object-fit:contain;filter:drop-shadow(0 8px 22px rgba(0,0,0,.2))}
.ssc .res figcaption{font-size:12px;font-weight:700;color:#666}
.ssc .res .row{display:flex;gap:8px;flex-wrap:wrap;justify-content:center;width:100%;max-width:420px}
.ssc .res .row button{flex:1 1 0;white-space:nowrap;padding:12px 10px;border-radius:14px}
.ssc .res .row .p{flex:1 1 100%;padding:15px;font-size:16px}
.ssc .res .p{background:#e80012;color:#fff}.ssc .res .g{background:#e6e5e1;color:#111}
.ssc .busy{position:absolute;inset:0;z-index:4;display:flex;flex-direction:column;gap:14px;align-items:center;justify-content:center;background:rgba(168,0,13,.85);font-size:18px;font-weight:800}
.ssc .busy:before{content:"";width:42px;height:42px;border-radius:50%;border:4px solid rgba(255,255,255,.3);border-top-color:#fff;animation:sscSpin .8s linear infinite}
@keyframes sscSpin{to{transform:rotate(360deg)}}
`;
// 17 Dec 2026 20:35 (owner, after a screen recording where he turned the slab right round and it kept losing it: "I want the best one,
// regardless of how I turn it, it records and builds up the slab"): no set order of tilts. After the first look it keeps recording
// while you move the slab any way you like, keeps the looks that show parts of the slab without glare, and the ring fills as more of
// the slab has been seen clean. Done when the whole slab has been seen without glare.
const STEPS = [
  { k: "c", say: "Show your slab in the box", sub: "Label at the top · hold it still" },
  { k: "m", say: "Now tilt it slowly, any way you like", sub: "Watch the ring fill up · keep it in the box" },
];
// opts: { side: "front" | "back", save(blob), onUse(blob) , allowBack }. Resolves with { front, back } blobs (either may be null) or null.
export function openSlabScanner(opts = {}) {
  return new Promise((resolve) => {
    if (!document.getElementById("sscCss")) { const s = document.createElement("style"); s.id = "sscCss"; s.textContent = CSS; document.head.appendChild(s); }
    const root = document.createElement("div"); root.className = "ssc"; root.setAttribute("role", "dialog"); root.setAttribute("aria-label", "Slab scanner");
    // 17 Dec 2026 18:45 (owner): "a red background, in the middle a circle" where the camera shows, and you point left, right, up and down
    root.innerHTML = `<div class="cam"><video playsinline muted autoplay></video><div class="guide"></div><svg class="qv"><polygon class="q"/></svg></div><svg class="ring"></svg>
      <div class="top"><b class="ttl">Scan the front</b><span style="display:flex;gap:8px"><button class="lt" type="button" hidden aria-label="Light" aria-pressed="false"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path fill="currentColor" d="M13 2L5 13h6l-1 9 8-11h-6z"/></svg></button><button class="x" type="button">Cancel</button></span></div><div class="say"></div><div class="steps"></div>
      <button class="tapgo" type="button" hidden>My slab fills the box · Start</button><div class="intro"><h3>Make a scan of your slab</h3><ol><li><b>1</b>Take it out of any case</li><li><b>2</b>Show it in the white box, label at the top</li><li><b>3</b>Tilt it slowly, any way you like, until the ring is full</li><li><b>4</b>Flip it over and do the back</li></ol><button class="go" type="button">Start</button></div><div class="arw" data-d="l">←</div><div class="arw" data-d="r">→</div><div class="arw" data-d="u">↑</div><div class="arw" data-d="d">↓</div>`;
    document.body.appendChild(root);
    const video = root.querySelector("video"), cam = root.querySelector(".cam"), guideEl = root.querySelector(".guide"), ring = root.querySelector("svg.ring"), say = root.querySelector(".say"), ttl = root.querySelector(".ttl"), dots = root.querySelector(".steps"), quadEl = root.querySelector(".qv polygon"), qv = root.querySelector(".qv"), tapBtn = root.querySelector(".tapgo"), intro = root.querySelector(".intro");
    const shade = { classList: { toggle: (k, on) => cam.classList.toggle(k, on) } };
    let stream = null, alive = true, side = opts.side || "front", got = {}, frames = [], step = 0, best = {}, stepT = 0, okRun = 0, timer = 0, startT = 0, raf = 0;
    const out = { front: null, back: null };
    const stop = () => { alive = false; cancelAnimationFrame(raf); clearTimeout(timer); if (stream) stream.getTracks().forEach((t) => t.stop()); stream = null; };
    const close = (v) => { stop(); root.remove(); resolve(v); };
    const xb = root.querySelector(".x"); xb.onclick = () => { if (side === "back" && out.front && !out.back && !root.querySelector(".res")) { stop(); showResult(); return; } close(out.front || out.back ? out : null); };
    function layout() {   // the camera circle, the slab-shaped guide inside it, and the ring of ticks around it (Face ID style)
      const W = root.clientWidth, H = root.clientHeight, D = Math.min(W * 0.84, H * 0.5), cx = W / 2, cy = H * 0.5 + 6, r = D / 2;
      Object.assign(cam.style, { left: cx - r + "px", top: cy - r + "px", width: D + "px", height: D + "px" });
      const fh = D * 0.84, fw = fh * 0.62; Object.assign(guideEl.style, { left: (D - fw) / 2 + "px", top: (D - fh) / 2 + "px", width: fw + "px", height: fh + "px" });
      qv.setAttribute("width", D); qv.setAttribute("height", D); qv.setAttribute("viewBox", `0 0 ${D} ${D}`);
      ring.setAttribute("width", W); ring.setAttribute("height", H); ring.setAttribute("viewBox", `0 0 ${W} ${H}`);
      let t = ""; const N = 72, r0 = r + 14, r1 = r + 28;
      for (let i = 0; i < N; i++) { const a = (i / N) * Math.PI * 2 - Math.PI / 2, deg = (i / N) * 360, k = deg >= 315 || deg < 45 ? "u" : deg < 135 ? "r" : deg < 225 ? "d" : "l";
        t += `<line data-k="${k}" x1="${cx + Math.cos(a) * r0}" y1="${cy + Math.sin(a) * r0}" x2="${cx + Math.cos(a) * r1}" y2="${cy + Math.sin(a) * r1}"/>`; }
      ring.innerHTML = t;
      say.style.top = Math.max(64, cy - r1 - 118) + "px"; dots.style.top = cy + r1 + 74 + "px"; root.querySelector(".tapgo").style.top = cy + r1 + 100 + "px";
      const R = r1 + 34, RX = Math.min(R, W / 2 - 30); for (const el of root.querySelectorAll(".arw")) { const d = el.dataset.d, x = d === "l" ? cx - RX : d === "r" ? cx + RX : cx, y = d === "u" ? cy - R : d === "d" ? cy + R : cy;
        el.style.left = x + "px"; el.style.top = y + "px"; el.style.setProperty("--nx", (d === "l" ? -8 : d === "r" ? 8 : 0) + "px"); el.style.setProperty("--ny", (d === "u" ? -8 : d === "d" ? 8 : 0) + "px"); }
      // the guide frame in screen px (for guideInVideo)
      return { fx: cx - r + (D - fw) / 2, fy: cy - r + (D - fh) / 2, fw, fh, W, H, cx, cy, D, camX: cx - r, camY: cy - r };
    }
    let L = layout(); window.addEventListener("resize", () => { if (alive) L = layout(); });
    function guideInVideo() {   // the guide in camera-picture pixels (the video fills the circle's square box, cropped)
      const vw = video.videoWidth, vh = video.videoHeight, sc = Math.max(L.D / vw, L.D / vh), ox = (L.D - vw * sc) / 2, oy = (L.D - vh * sc) / 2;
      return { x: (L.fx - L.camX - ox) / sc, y: (L.fy - L.camY - oy) / sc, w: L.fw / sc, h: L.fh / sc };
    }
    function paint() {
      const s = STEPS[step] || STEPS[STEPS.length - 1];
      const lines = ring.querySelectorAll("line"), n = Math.round(lines.length * (step === 0 ? 0 : coverage));
      lines.forEach((l, i) => l.classList.toggle("on", i < n));
      say.innerHTML = s.say + (s.sub ? `<small>${s.sub}</small>` : "");
      dots.innerHTML = step === 0 ? "" : `<b style="font-size:15px;font-weight:800">${Math.round(coverage * 100)}%</b>`;
      for (const el of root.querySelectorAll(".arw")) el.classList.remove("show");
    }
    function paintRing() { const lines = ring.querySelectorAll("line"), w = seenWay ? (seenWay.l + seenWay.r + seenWay.u + seenWay.d) / 4 : 0, prog = Math.min(coverage, 0.5 + 0.5 * w), n = Math.round(lines.length * prog); lines.forEach((l, i) => l.classList.toggle("on", i < n)); dots.innerHTML = `<b style="font-size:15px;font-weight:800">${Math.round(prog * 100)}%</b>`; }
    const grab = () => { const c = document.createElement("canvas"); c.width = video.videoWidth; c.height = video.videoHeight; c.getContext("2d").drawImage(video, 0, 0); return c; };
    function sharpOf(c, q) {   // how crisp the label area is
      const G = grayOf(c, 500), k = G.k, x0 = Math.max(1, Math.round(Math.min(q[0][0], q[3][0]) / k)), x1 = Math.min(G.w - 2, Math.round(Math.max(q[1][0], q[2][0]) / k)), y0 = Math.max(1, Math.round(q[0][1] / k)), y1 = Math.min(G.h - 2, Math.round((q[0][1] + (q[3][1] - q[0][1]) * 0.25) / k));
      let s = 0, n = 0; for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) { const i = y * G.w + x; s += Math.abs(4 * G.g[i] - G.g[i - 1] - G.g[i + 1] - G.g[i - G.w] - G.g[i + G.w]); n++; }
      return n ? s / n : 0;
    }
    const TH = { lr: 0.03, ud: 0.04 }, segOf = (ax, sign) => (ax === "lr" ? (sign < 0 ? "l" : "r") : sign < 0 ? "u" : "d");
    let firstSign = {}, seen = 0, sawFlip = false, flipGap = 0, diffRun = 0;
    // 17 Dec 2026 19:53 (owner's first real try, a slab in a purple case held in the hand, came out as a ghosted mess: "if you don't get the
    // info you want, don't let it go to the next"): no timers and no guessing. A step only moves on when the slab's edges are found and
    // held steady over several looks (the green outline on screen shows what it sees), the label is sharp, and the angle is reached.
    let lastQ = null, steady = 0, lastC = null;
    tapBtn.onclick = () => {   // "it's lined up": the white box is the slab's edges for the first look
      const c = lastC; if (!c || !STEPS[step] || STEPS[step].k !== "c") return; const g = guideInVideo(), q = [[g.x, g.y], [g.x + g.w, g.y], [g.x + g.w, g.y + g.h], [g.x, g.y + g.h]];
      if (side === "back" && frontSig && sameSide(frontSig, sigOf(c, q), c, q)) { hint("Flip it over to the back", "We still see the front"); return; }
      if (!startTrack(c, q)) { hint("Hold it closer and steady", "We need a clear look at the slab"); return; }
      tapBtn.hidden = true; lockOn({ src: c, q, sh: sharpOf(c, q) });
    };
    const moved = (a, b) => { if (!a || !b) return 1; const h = dist(a[0], a[3]); return Math.max(...a.map((p, i) => dist(p, b[i]))) / h; };
    function outline(q) {   // the slab's edges as the scanner sees them, drawn on the camera circle
      if (!q) { quadEl.setAttribute("points", ""); return; }
      const vw = video.videoWidth, vh = video.videoHeight, sc = Math.max(L.D / vw, L.D / vh), ox = (L.D - vw * sc) / 2, oy = (L.D - vh * sc) / 2;
      quadEl.setAttribute("points", q.map(([x, y]) => (x * sc + ox).toFixed(1) + "," + (y * sc + oy).toFixed(1)).join(" "));
    }
    function hint(t, sub) { say.innerHTML = t + (sub ? `<small>${sub}</small>` : ""); hinted = true; }
    let hinted = false;
    // Once the slab is found flat and lined up with the frame, it is FOLLOWED (points on the slab tracked from look to look, the
    // perspective fitted to them) instead of searched for again, so a busy background, a hand or a case edge can't be mistaken for it
    let trk = null;
    function startTrack(c, q) {
      const G = grayOf(c, 480), k = G.k, qs = q.map(([x, y]) => [x / k, y / k]), xs = qs.map((p) => p[0]), ys = qs.map((p) => p[1]);
      const Hin = homography([[0, 0], [1, 0], [1, 1], [0, 1]], qs), Hi = homography(qs, [[0, 0], [1, 0], [1, 1], [0, 1]]), inside = (x, y) => { if (!Hi) return false; const [u, v] = applyH(Hi, x, y); return u > 0.05 && u < 0.95 && v > 0.04 && v < 0.96; };
      const pts = kCorners(G.g, G.w, G.h, { x0: Math.min(...xs), y0: Math.min(...ys), x1: Math.max(...xs), y1: Math.max(...ys) }, 220, inside);
      if (pts.length < 30 || !Hin) { trk = null; return false; }
      trk = { P: pts, Q: pts.map((p) => p.slice()), pyr: kPyr(G.g, G.w, G.h, 4), k, w: G.w, h: G.h, qs }; return true;
    }
    function follow(c) {
      if (!trk) return null;
      const G = grayOf(c, 480); if (G.w !== trk.w) return null;
      const pyr = kPyr(G.g, G.w, G.h, 4), flat = []; for (const p of trk.Q) flat.push(p[0], p[1]);
      const fw = kLk(trk.pyr, pyr, flat, 6, 12), P = [], Q = [];
      for (let i = 0; i < trk.Q.length; i++) { const x = fw[2 * i], y = fw[2 * i + 1]; if (isFinite(x) && isFinite(y)) { P.push(trk.P[i]); Q.push([x, y]); } }
      const r = P.length >= 20 ? ransacH(P, Q, 2) : null;
      if (!r || r.inliers < Math.max(18, P.length * 0.4)) { trk.lost = (trk.lost || 0) + 1; return null; }
      trk.lost = 0; trk.pyr = pyr;
      // keep only the points that agree, and top up with fresh ones on the slab as points drop out (glare, edges of the picture)
      const keepP = [], keepQ = []; for (let i = 0; i < P.length; i++) { const [u, v] = applyH(r.H, P[i][0], P[i][1]); if (Math.hypot(u - Q[i][0], v - Q[i][1]) < 2) { keepP.push(P[i]); keepQ.push(Q[i]); } }
      const cur = trk.qs.map(([x, y]) => applyH(r.H, x, y));
      if (keepP.length < 140) {
        const Hinv = homography(cur, trk.qs), Hu = homography(cur, [[0, 0], [1, 0], [1, 1], [0, 1]]), xs = cur.map((p) => p[0]), ys = cur.map((p) => p[1]);
        if (Hinv && Hu) { const fresh = kCorners(G.g, G.w, G.h, { x0: Math.min(...xs), y0: Math.min(...ys), x1: Math.max(...xs), y1: Math.max(...ys) }, 200, (x, y) => { const [u, v] = applyH(Hu, x, y); return u > 0.05 && u < 0.95 && v > 0.04 && v < 0.96; });
          for (const f of fresh) { if (keepQ.some((q) => Math.abs(q[0] - f[0]) + Math.abs(q[1] - f[1]) < 4)) continue; keepQ.push(f); keepP.push(applyH(Hinv, f[0], f[1])); if (keepP.length >= 220) break; } }
      }
      trk.P = keepP; trk.Q = keepQ;
      return cur.map(([u, v]) => [u * trk.k, v * trk.k]);
    }
    const nearGuide = (q, g, lim = 0.24) => { const gc = [[g.x, g.y], [g.x + g.w, g.y], [g.x + g.w, g.y + g.h], [g.x, g.y + g.h]]; return Math.max(...q.map((p, i) => dist(p, gc[i]))) / g.h < lim; };
    // ---- building up the slab: a grid over the slab; a cell counts once it has been seen without glare ----
    const GW = 12, GH = 19; let chk = 0, coverage = 0, cellMin = null, pool = [], refSh = 0, lastGain = 0, tooFar = 0, seenWay = { l: 0, r: 0, u: 0, d: 0 };
    function cellsOf(G, q) {   // mean brightness and blown-out share per grid cell, from the small grey picture
      const k = G.k, qs = q.map(([x, y]) => [x / k, y / k]), Hm = homography([[0, 0], [GW * 4, 0], [GW * 4, GH * 4], [0, GH * 4]], qs); if (!Hm) return null;
      const m = new Float32Array(GW * GH), sat = new Float32Array(GW * GH);
      for (let cy = 0; cy < GH * 4; cy++) for (let cx = 0; cx < GW * 4; cx++) {
        const [u, v] = applyH(Hm, cx + 0.5, cy + 0.5), x0 = u | 0, y0 = v | 0; if (x0 < 0 || y0 < 0 || x0 >= G.w || y0 >= G.h) return null;
        const g = G.g[y0 * G.w + x0], j = ((cy / 4) | 0) * GW + ((cx / 4) | 0); m[j] += g / 16; if (g > 243) sat[j] += 1 / 16;
      }
      return { m, sat };
    }
    function consider(c, q, G, sh, t) {   // keep this look if it shows parts of the slab clean that no kept look shows yet
      const cl = cellsOf(G, q); if (!cl) return;
      if (!cellMin) cellMin = cl.m.slice(); else for (let j = 0; j < cl.m.length; j++) cellMin[j] = Math.min(cellMin[j], cl.m[j]);
      const clean = new Uint8Array(GW * GH); for (let j = 0; j < clean.length; j++) clean[j] = cl.m[j] <= cellMin[j] + 14 ? 1 : 0;   // glare only ever makes a spot brighter
      for (const f of pool) for (let j = 0; j < clean.length; j++) f.clean[j] = f.clean[j] && f.m[j] <= cellMin[j] + 14 ? 1 : 0;   // a darker look elsewhere shows an older "clean" was glare
      const cov = new Uint8Array(GW * GH); for (const f of pool) for (let j = 0; j < cov.length; j++) cov[j] |= f.clean[j];
      let gain = 0; for (let j = 0; j < cov.length; j++) if (clean[j] && !cov[j]) gain++;
      if (gain >= 2 || pool.length === 0) {
        pool.push({ src: c, q, sh, clean, m: cl.m, t });
        if (pool.length > 8) {   // keep the 8 looks that between them show the most of the slab clean (the first look always stays)
          let worst = -1, wv = 1e9; for (let i = 1; i < pool.length; i++) { let own = 0; for (let j = 0; j < cov.length; j++) if (pool[i].clean[j] && !pool.some((f, k) => k !== i && f.clean[j])) own++; if (own < wv) { wv = own; worst = i; } }
          pool.splice(worst, 1);
        }
        lastGain = performance.now();
      }
      const all = new Uint8Array(GW * GH); for (const f of pool) for (let j = 0; j < all.length; j++) all[j] |= f.clean[j];
      let n = 0; for (let j = 0; j < all.length; j++) n += all[j]; coverage = n / all.length; paintRing();
      return all;
    }
    function where(all) {   // which part of the slab still has glare on it
      let top = 0, mid = 0, bot = 0, lft = 0, rgt = 0;
      for (let y = 0; y < GH; y++) for (let x = 0; x < GW; x++) if (!all[y * GW + x]) { if (y < GH * 0.3) top++; else if (y < GH * 0.65) mid++; else bot++; if (x < GW / 2) lft++; else rgt++; }
      const part = top >= mid && top >= bot ? "the label" : mid >= bot ? "the middle" : "the bottom", sideW = lft > rgt * 1.5 ? " left" : rgt > lft * 1.5 ? " right" : "";
      return "Glare still on " + part + (sideW ? " (" + sideW.trim() + " side)" : "");
    }
    function tick() {
      if (!alive || step >= STEPS.length) return;
      if (video.readyState < 2 || !video.videoWidth) { timer = setTimeout(tick, 120); return; }
      const now = performance.now(), c = grab(), gv = guideInVideo(), s = STEPS[step];
      autoLight(c);
      if (s.k === "c") {
        // 17 Dec 23:39 (owner: "still frustrating to use"): the first look goes by the CARD only (a wrong outline from the slab's faint
        // plastic edge read as 'tilted' and never let go), and a slab a bit off the box is fine
        let q = findSlabByCard(c, gv); if (q && !nearGuide(q, gv, 0.35)) q = null; lastC = c;
        steady = q && moved(q, lastQ) < 0.035 ? steady + 1 : 0; lastQ = q; outline(q); shade.classList.toggle("ok", !!q && steady >= 1);
        if (!q) { if (now - seen > 2500) hint("Fill the white box with your slab", "Out of any case · move closer or further until it fits"); tapBtn.hidden = now - startT < 2500; timer = setTimeout(tick, 110); return; }
        seen = now; if (hinted) { hinted = false; paint(); }
        const t = tiltOf(q), sh = sharpOf(c, q);
        if (side === "back" && frontSig && sameSide(frontSig, sigOf(c, q), c, q)) { okRun = 0; hint("Flip it over to the back", "We still see the front"); timer = setTimeout(tick, 110); return; }
        const flat = Math.abs(t.lr) < 0.07 && Math.abs(t.ud) < 0.08;
        if (flat && sh > 4 && steady >= 1) okRun++; else okRun = 0;
        if (flat && steady >= 1 && (!best.c || sh > best.c.sh)) best.c = { src: c, q, sh };
        if (!flat && steady >= 3) hint("Hold it flat to the camera", "Face it straight on");
        if (okRun >= 2 && best.c && startTrack(best.c.src, best.c.q)) { tapBtn.hidden = true; lockOn(best.c); }
        timer = setTimeout(tick, 110); return;
      }
      // building up: follow the slab, and if it's lost (turned too fast or too far) find it again; never start over
      let q = follow(c);
      if (!q) {
        let r = findSlabByCard(c, gv) || findQuad(c, gv);
        if (r && side === "back" && frontSig && sameSide(frontSig, sigOf(c, r), c, r)) r = null;
        if (r && !sameSlab(c, r)) r = null;   // only take it back if it really lines up with the first look (not a hand or case edge)
        if (r && startTrack(c, r)) q = r;
      }
      if (q && refFlat && ++chk % 6 === 0) { const g = flatGray(c, q); if (!g || (cardNcc(refFlat, g) < 0.2 && cardMatch(refFlat, g) < 0.3)) { q = null; trk = null; } }   // every few looks: is it still this side of the slab?
      outline(q); shade.classList.toggle("ok", !!q);
      if (!q) {
        if (now - seen > 1200) hint("Bring it back into the box", "Then keep tilting slowly");
        if (now - seen > 4000 && pool.length <= 2) { step = 0; trk = null; refFlat = null; best = {}; okRun = 0; pool = []; coverage = 0; paint(); }   // lost it right after the first look: take the first look again
        timer = setTimeout(tick, 90); return; }
      seen = now;
      const t = tiltOf(q), G = grayOf(c, 480), sh = sharpOf(c, q);
      if (Math.abs(t.lr) > 0.22 || Math.abs(t.ud) > 0.28) { tooFar++; if (tooFar > 3) hint("Not so far", "Just a little tilt is enough"); timer = setTimeout(tick, 90); return; }
      tooFar = 0;
      if (sh < refSh * 0.55) { timer = setTimeout(tick, 90); return; }   // blurry from moving: skip this look
      const all = consider(c, q, G, sh, t);
      if (hinted && now - lastGain < 400) { hinted = false; paint(); }
      // the slab must also have been seen turned each way (left, right, up, down), so the glare has really been moved off every part
      if (t.lr < -0.02) seenWay.l = 1; if (t.lr > 0.02) seenWay.r = 1; if (t.ud < -0.025) seenWay.u = 1; if (t.ud > 0.025) seenWay.d = 1;
      const ways = seenWay.l + seenWay.r + seenWay.u + seenWay.d;
      if (coverage >= 0.96 && pool.length >= 3 && ways >= 4) { next(); return; }
      if (coverage >= 0.96 && ways < 4 && now - lastGain > 1500) hint(!seenWay.l || !seenWay.r ? "Now tilt it a little to the side" : "Now tip it a little up or down", "Both ways, slowly");
      if (all && now - lastGain > 2500 && now - startT > 4000) hint(where(all), "Tilt it slowly so the light moves off it");
      timer = setTimeout(tick, 90);
    }
    let refFlat = null; const RW = 200, RH = Math.round(200 / 0.625);
    const flatGray = (src, q) => { const px = warpQuad(src, q, RW, RH); return px ? grayPx(px, RW, RH) : null; };
    function sameSlab(c, q) { if (!refFlat) return true; const g = flatGray(c, q); return !!(g && alignFlat(refFlat, g, RW, RH)); }
    function lockOn(first) {   // the first look: the reference every other look is lined up to
      refFlat = flatGray(first.src, first.q); frames = []; pool = []; cellMin = null; coverage = 0; refSh = first.sh; lastGain = performance.now(); seenWay = { l: 0, r: 0, u: 0, d: 0 };
      const G = grayOf(first.src, 480); consider(first.src, first.q, G, first.sh, tiltOf(first.q));
      got.c = true; step = 1; stepT = performance.now(); paint(); if (navigator.vibrate) try { navigator.vibrate(15); } catch (e) {}
    }
    function next() {
      step = STEPS.length; tapBtn.hidden = true; frames = pool.map((f) => ({ src: f.src, q: f.q, sh: f.sh }));
      finish();
    }
    // 17 Dec 2026 19:02 (owner: "can front and back be done together at one go?"): after the front, it says "flip it over" and goes
    // straight on to the back with the camera still running; it waits until it really sees a different side before taking the back
    let frontSig = null;
    function sigOf(src, q) { const px = warpQuad(src, q, 24, 38); if (!px) return null; const g = new Float32Array(24 * 38); let m = 0; for (let i = 0; i < g.length; i++) { g[i] = px[i * 4] * 0.3 + px[i * 4 + 1] * 0.59 + px[i * 4 + 2] * 0.11; m += g[i] / g.length; } let v = 0; for (let i = 0; i < g.length; i++) { g[i] -= m; v += g[i] * g[i]; } v = Math.sqrt(v) || 1; for (let i = 0; i < g.length; i++) g[i] /= v; return g; }
    // is this still the front? the card window (the middle of the slab, not the slab's frame or label layout, which match on both
    // sides) is compared with the front's: front and back of a card look nothing alike
    let frontFlat = null;
    function cardNcc(A, B) { let ma = 0, mb = 0, n = 0; for (let y = Math.round(RH * 0.32); y < RH * 0.9; y += 2) for (let x = Math.round(RW * 0.15); x < RW * 0.85; x += 2) { ma += A[y * RW + x]; mb += B[y * RW + x]; n++; }
      ma /= n; mb /= n; let sab = 0, saa = 0, sbb = 0; for (let y = Math.round(RH * 0.32); y < RH * 0.9; y += 2) for (let x = Math.round(RW * 0.15); x < RW * 0.85; x += 2) { const a = A[y * RW + x] - ma, b = B[y * RW + x] - mb; sab += a * b; saa += a * a; sbb += b * b; }
      return sab / Math.sqrt(saa * sbb || 1); }
    function cardMatch(A, B) {   // points on the card in A followed into B: most of them agree only if it's the same picture
      const pts = kCorners(A, RW, RH, { x0: RW * 0.15, y0: RH * 0.33, x1: RW * 0.85, y1: RH * 0.9 }, 120); if (pts.length < 20) return 0;
      const PA = kPyr(A, RW, RH, 3), PB = kPyr(B, RW, RH, 3), flat = []; for (const [x, y] of pts) flat.push(x, y);
      const fw = kLk(PA, PB, flat, 5, 10); let ok = 0;
      for (let i = 0; i < pts.length; i++) if (isFinite(fw[2 * i]) && Math.hypot(fw[2 * i] - pts[i][0], fw[2 * i + 1] - pts[i][1]) < 6) ok++;
      return ok / pts.length;
    }
    const sameSide = (a, b, c, q) => { if (!frontFlat || !c || !q) return false; const g = flatGray(c, q); return !!g && (cardNcc(frontFlat, g) > 0.6 || cardMatch(frontFlat, g) > 0.45); };
    async function finish() {
      clearTimeout(timer); const b = document.createElement("div"); b.className = "busy"; b.textContent = side === "back" ? "Making your scans…" : "Making your scan…"; root.appendChild(b);
      await new Promise((r) => setTimeout(r, 30));
      let cv = null; const info = {}; try { cv = scanFromFrames(frames.filter(Boolean), 1100, info); } catch (e) { cv = null; }
      b.remove();
      // every angle must line up with the first look, or the scan would be ghosted: start that side again instead of showing a bad scan
      if (!cv || !info.used || info.used.length < Math.min(3, frames.length)) {   // the looks didn't line up: keep the ones that did and carry on building
        const keep = new Set(info.used || [0]); pool = pool.filter((f, i) => keep.has(i)); lastGain = performance.now();
        step = 1; alive = true; hint("A few more looks", "Keep tilting slowly"); timer = setTimeout(tick, 90); return; }
      const blob = await new Promise((r) => cv.toBlob(r, "image/jpeg", 0.93)); out[side] = blob;
      if (side === "front" && opts.allowBack && !out.back) { frontSig = sigOf(frames[0].src, frames[0].q); frontFlat = refFlat; flip(); return; }
      showResult();
    }
    async function flip() {   // "Now flip it over": one tap when the back is facing the camera (no guessing whether it has been turned)
      side = "back"; const f = document.createElement("div"); f.className = "busy flip";
      f.innerHTML = "Front done ✓<small style='font-size:15px;font-weight:600;opacity:.9;margin-top:4px'>Turn the slab over, then tap</small><button type='button' class='go' style='margin-top:18px;background:#fff;color:#e80012;font-size:17px;padding:14px 30px'>The back is showing · Scan it</button>";
      root.appendChild(f); if (navigator.vibrate) try { navigator.vibrate([20, 60, 20]); } catch (e) {}
      await new Promise((r) => (f.querySelector(".go").onclick = r)); f.remove(); restart(true); sawFlip = true;
    }
    function showResult() {
      const sides = ["front", "back"].filter((k) => out[k]), urls = {}; sides.forEach((k) => (urls[k] = URL.createObjectURL(out[k])));
      const r = document.createElement("div"); r.className = "res";
      const two = sides.length > 1;
      r.innerHTML = `<h3>Your ${two ? "scans" : sides[0] + " scan"}</h3><p>Flattened square and the glare taken out, with the slab's own colours. Ready for AR, and you can save ${two ? "them" : "it"} to use anywhere.</p>
        <div class="pics">${sides.map((k) => `<figure><img alt="Your slab's ${k}" src="${urls[k]}"><figcaption>${k === "front" ? "Front" : "Back"}</figcaption></figure>`).join("")}</div>
        <div class="row"><button class="g" type="button" data-a="again">Redo</button>${sides.map((k) => `<button class="g" type="button" data-a="save" data-s="${k}">Save ${two ? k : "to Photos"}</button>`).join("")}${!two && opts.allowBack && !out.back ? `<button class="g" type="button" data-a="back">Scan the back</button>` : ""}<button class="p" type="button" data-a="use">${opts.useLabel || "Done"}</button></div>`;
      root.appendChild(r); stop();
      r.onclick = async (e) => {
        const a = e.target.dataset && e.target.dataset.a; if (!a) return;
        if (a === "save") { const k = e.target.dataset.s, blob = out[k]; if (opts.save) opts.save(blob, k); else { const l = document.createElement("a"); l.href = urls[k]; l.download = "slab-" + k + "-scan.jpg"; document.body.appendChild(l); l.click(); l.remove(); } return; }
        if (a === "again") { out.front = out.back = null; frontSig = null; frontFlat = null; side = "front"; r.remove(); restart(); return; }
        if (a === "back") { r.remove(); side = "back"; restart(); return; }
        if (a === "use") close(out);
      };
    }
    async function restart(keepCam) {
      refFlat = null; sawFlip = false; flipGap = 0; diffRun = 0; alive = true; frames = []; got = {}; best = {}; firstSign = {}; step = 0; okRun = 0; lastQ = null; steady = 0; hinted = false; trk = null; pool = []; cellMin = null; coverage = 0; ttl.textContent = side === "back" ? "Scan the back" : "Scan the front"; xb.textContent = side === "back" && out.front ? "Skip the back" : "Cancel";
      paint(); if (!(keepCam && stream)) await startCam(); stepT = startT = seen = performance.now(); tick();
    }
    // 18 Dec 00:09 (owner: "how about using flash"): the phone's light gives a sharper, less grainy scan in a dim room; its bright
    // reflection is just more glare, which tilting slides off the slab like any other. On by itself when the picture is dark; the
    // lightning button switches it on or off (then it stays as you set it).
    const ltBtn = root.querySelector(".lt"); let lightOn = false, lightUser = false;
    const camTrack = () => { const t = stream && stream.getVideoTracks()[0]; try { return t && t.getCapabilities && t.getCapabilities().torch ? t : null; } catch (e) { return null; } };
    async function setLight(on) { const t = camTrack(); if (!t) return false; try { await t.applyConstraints({ advanced: [{ torch: !!on }] }); } catch (e) { return false; } lightOn = !!on; ltBtn.setAttribute("aria-pressed", String(lightOn)); return true; }
    ltBtn.onclick = () => { lightUser = true; setLight(!lightOn); };
    let darkLooks = 0;
    function autoLight(c) { if (lightUser || lightOn || !camTrack()) return; const G = grayOf(c, 120); let m = 0; for (let i = 0; i < G.g.length; i++) m += G.g[i]; m /= G.g.length; darkLooks = m < 75 ? darkLooks + 1 : 0; if (darkLooks >= 4) setLight(true); }
    async function startCam() {
      try {
        stream = await navigator.mediaDevices.getUserMedia({ audio: false, video: { facingMode: { ideal: "environment" }, width: { ideal: 1920 }, height: { ideal: 1080 } } });
        video.srcObject = stream; await video.play().catch(() => {});
        setTimeout(() => { ltBtn.hidden = !camTrack(); if (lightOn) setLight(true); }, 600);
      } catch (e) { say.innerHTML = "The camera isn't available<small>Allow camera access for Code Vault and try again</small>"; }
    }
    if (opts.__noCamera) { root.__test = { finish: () => finish(), frames, showResult, setFrames: (f) => { frames = f; } }; resolve.__root = root; opts.__noCamera(root); return; }
    paint(); intro.querySelector(".go").onclick = () => { intro.remove(); restart(); };
  });
}
