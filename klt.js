// Planar tracker for a slab in the camera: corner points followed frame to frame with pyramidal
// Lucas-Kanade optical flow (forward-backward checked), and the slab's motion (move, turn, size)
// fitted to them with RANSAC. Works on greyscale frames (Float32Array, values 0..255).

export function gray(rgba, w, h, out) {
  const g = out && out.length === w * h ? out : new Float32Array(w * h);
  for (let i = 0, j = 0; i < g.length; i++, j += 4) g[i] = 0.299 * rgba[j] + 0.587 * rgba[j + 1] + 0.114 * rgba[j + 2];
  return g;
}

function down(src, w, h) {   // half size, 2x2 average with a light blur
  const w2 = w >> 1, h2 = h >> 1, d = new Float32Array(w2 * h2);
  for (let y = 0; y < h2; y++) for (let x = 0; x < w2; x++) {
    const i = (y * 2) * w + x * 2;
    d[y * w2 + x] = (src[i] + src[i + 1] + src[i + w] + src[i + w + 1]) * 0.25;
  }
  return { d, w: w2, h: h2 };
}
function blur(src, w, h) {   // 3x3 binomial
  const t = new Float32Array(w * h), o = new Float32Array(w * h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, l = x > 0 ? src[i - 1] : src[i], r = x < w - 1 ? src[i + 1] : src[i];
    t[i] = (l + 2 * src[i] + r) * 0.25;
  }
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, u = y > 0 ? t[i - w] : t[i], d = y < h - 1 ? t[i + w] : t[i];
    o[i] = (u + 2 * t[i] + d) * 0.25;
  }
  return o;
}
export function pyramid(g, w, h, levels = 4) {
  const P = [{ d: blur(g, w, h), w, h }];
  for (let l = 1; l < levels; l++) { const p = P[l - 1]; if (p.w < 48 || p.h < 36) break; P.push(down(p.d, p.w, p.h)); }
  return P;
}

function samp(d, w, h, x, y) {   // bilinear, clamped
  if (x < 0) x = 0; else if (x > w - 1.001) x = w - 1.001;
  if (y < 0) y = 0; else if (y > h - 1.001) y = h - 1.001;
  const x0 = x | 0, y0 = y | 0, fx = x - x0, fy = y - y0, i = y0 * w + x0;
  return (d[i] * (1 - fx) + d[i + 1] * fx) * (1 - fy) + (d[i + w] * (1 - fx) + d[i + w + 1] * fx) * fy;
}

// Track points from pyramid A to pyramid B. pts: [x0,y0,x1,y1,...] in level-0 pixels. Returns new positions (NaN = lost).
export function lk(A, B, pts, R = 4, iters = 10) {
  const n = pts.length / 2, out = new Float32Array(pts.length), L = A.length, win = (2 * R + 1) * (2 * R + 1);
  const Ix = new Float32Array(win), Iy = new Float32Array(win), I0 = new Float32Array(win);
  for (let k = 0; k < n; k++) {
    let gx = 0, gy = 0, ok = true;   // flow guess, carried down the pyramid
    for (let l = L - 1; l >= 0; l--) {
      const a = A[l], b = B[l], s = 1 / (1 << l), px = pts[2 * k] * s, py = pts[2 * k + 1] * s;
      if (px < R + 1 || py < R + 1 || px > a.w - R - 2 || py > a.h - R - 2) { if (l === 0) ok = false; gx *= 2; gy *= 2; continue; }
      let sxx = 0, sxy = 0, syy = 0, q = 0;
      for (let dy = -R; dy <= R; dy++) for (let dx = -R; dx <= R; dx++, q++) {
        const x = px + dx, y = py + dy;
        I0[q] = samp(a.d, a.w, a.h, x, y);
        Ix[q] = (samp(a.d, a.w, a.h, x + 1, y) - samp(a.d, a.w, a.h, x - 1, y)) * 0.5;
        Iy[q] = (samp(a.d, a.w, a.h, x, y + 1) - samp(a.d, a.w, a.h, x, y - 1)) * 0.5;
        sxx += Ix[q] * Ix[q]; sxy += Ix[q] * Iy[q]; syy += Iy[q] * Iy[q];
      }
      const det = sxx * syy - sxy * sxy;
      const minEig = (sxx + syy - Math.sqrt((sxx - syy) * (sxx - syy) + 4 * sxy * sxy)) / (2 * win);
      if (det < 1e-6 || minEig < 0.6) { ok = false; break; }
      let vx = 0, vy = 0;
      for (let it = 0; it < iters; it++) {
        let bx = 0, by = 0; q = 0;
        const cx = px + gx + vx, cy = py + gy + vy;
        if (cx < 1 || cy < 1 || cx > b.w - 2 || cy > b.h - 2) { ok = false; break; }
        for (let dy = -R; dy <= R; dy++) for (let dx = -R; dx <= R; dx++, q++) {
          const e = I0[q] - samp(b.d, b.w, b.h, cx + dx, cy + dy); bx += e * Ix[q]; by += e * Iy[q];
        }
        const ux = (syy * bx - sxy * by) / det, uy = (sxx * by - sxy * bx) / det;
        vx += ux; vy += uy; if (ux * ux + uy * uy < 0.0009) break;
      }
      if (!ok) break;
      if (l > 0) { gx = (gx + vx) * 2; gy = (gy + vy) * 2; } else { gx += vx; gy += vy; }
    }
    out[2 * k] = ok ? pts[2 * k] + gx : NaN; out[2 * k + 1] = ok ? pts[2 * k + 1] + gy : NaN;
  }
  return out;
}

// Good corners (Shi-Tomasi) inside a polygon-ish box: {x0,y0,x1,y1} plus an optional inside(x,y) test
export function corners(g, w, h, box, max = 100, inside) {
  const x0 = Math.max(3, box.x0 | 0), y0 = Math.max(3, box.y0 | 0), x1 = Math.min(w - 4, box.x1 | 0), y1 = Math.min(h - 4, box.y1 | 0);
  if (x1 - x0 < 8 || y1 - y0 < 8) return [];
  const cw = x1 - x0, ch = y1 - y0, E = new Float32Array(cw * ch); let top = 0;
  for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) {
    let a = 0, b = 0, c = 0;
    for (let dy = -2; dy <= 2; dy++) for (let dx = -2; dx <= 2; dx++) {
      const i = (y + dy) * w + x + dx, gx = (g[i + 1] - g[i - 1]) * 0.5, gy = (g[i + w] - g[i - w]) * 0.5;
      a += gx * gx; b += gx * gy; c += gy * gy;
    }
    const e = (a + c - Math.sqrt((a - c) * (a - c) + 4 * b * b)) * 0.5; E[(y - y0) * cw + x - x0] = e; if (e > top) top = e;
  }
  const cell = Math.max(6, Math.round(Math.sqrt((cw * ch) / (max * 1.6)))), cand = [];
  for (let cy = 0; cy < ch; cy += cell) for (let cx = 0; cx < cw; cx += cell) {
    let be = 0, bx = -1, by = -1;
    for (let y = cy; y < Math.min(ch, cy + cell); y++) for (let x = cx; x < Math.min(cw, cx + cell); x++) { const e = E[y * cw + x]; if (e > be) { be = e; bx = x; by = y; } }
    if (bx >= 0 && be > top * 0.02 && be > 40 && (!inside || inside(bx + x0, by + y0))) cand.push([be, bx + x0, by + y0]);
  }
  cand.sort((p, q) => q[0] - p[0]);
  return cand.slice(0, max).map((c) => [c[1], c[2]]);
}

// similarity transform [a, b, tx, ty]: x' = a x - b y + tx, y' = b x + a y + ty
export function simFit(P, Q, idx) {   // least squares over the given point indices
  let mx = 0, my = 0, nx = 0, ny = 0; const n = idx.length;
  for (const i of idx) { mx += P[i][0]; my += P[i][1]; nx += Q[i][0]; ny += Q[i][1]; }
  mx /= n; my /= n; nx /= n; ny /= n;
  let sa = 0, sb = 0, ss = 0;
  for (const i of idx) { const px = P[i][0] - mx, py = P[i][1] - my, qx = Q[i][0] - nx, qy = Q[i][1] - ny; sa += px * qx + py * qy; sb += px * qy - py * qx; ss += px * px + py * py; }
  if (ss < 1e-9) return null;
  const a = sa / ss, b = sb / ss; return [a, b, nx - a * mx + b * my, ny - b * mx - a * my];
}
export const simApply = (T, x, y) => [T[0] * x - T[1] * y + T[2], T[1] * x + T[0] * y + T[3]];

export function ransacSim(P, Q, thr = 2.5, iters = 80) {
  const n = P.length; if (n < 3) return null;
  let best = null, bestIn = [];
  for (let it = 0; it < iters; it++) {
    const i = (Math.random() * n) | 0, j = (Math.random() * n) | 0; if (i === j) continue;
    const T = simFit(P, Q, [i, j]); if (!T) continue;
    const s = Math.hypot(T[0], T[1]); if (s < 0.5 || s > 2) continue;
    const inl = []; for (let k = 0; k < n; k++) { const [x, y] = simApply(T, P[k][0], P[k][1]); if (Math.hypot(x - Q[k][0], y - Q[k][1]) < thr) inl.push(k); }
    if (inl.length > bestIn.length) { bestIn = inl; best = T; if (inl.length > n * 0.9) break; }
  }
  if (!best || bestIn.length < 3) return null;
  const T = simFit(P, Q, bestIn) || best;
  const inl = []; for (let k = 0; k < n; k++) { const [x, y] = simApply(T, P[k][0], P[k][1]); if (Math.hypot(x - Q[k][0], y - Q[k][1]) < thr) inl.push(k); }
  return { T, inl };
}

// The tracker. Coordinates are in the working image (e.g. 360 px wide).
function norm(g) {   // even out brightness and contrast, so a change of light or exposure doesn't break the flow
  let m = 0, v = 0; const n = g.length; for (let i = 0; i < n; i += 4) m += g[i]; m /= Math.ceil(n / 4);
  for (let i = 0; i < n; i += 4) { const d = g[i] - m; v += d * d; } const k = 50 / (Math.sqrt(v / Math.ceil(n / 4)) + 1e-3), o = new Float32Array(n);
  for (let i = 0; i < n; i++) o[i] = (g[i] - m) * k + 128; return o;
}
export class SlabTracker {
  constructor() { this.prev = null; this.pts = []; this.ref = []; this.T = null; this.box = null; }
  start(g, w, h, box) {   // box: {cx, cy, w, h, ang} where the slab is now
    g = norm(g);
    this.box = { ...box, ang: box.ang || 0 }; this.T = [1, 0, 0, 0]; this.prev = pyramid(g, w, h); this.w = w; this.h = h;
    this.ref = []; this.pts = []; this.lost = 0; this.inner = 0.36; this.add(g, 110); this.inner = 0.44; this.n0 = this.pts.length; return this.pts.length >= 8;
  }
  quad() {   // the slab's corners now
    const b = this.box, c = Math.cos(b.ang), s = Math.sin(b.ang);
    return [[-0.5, -0.5], [0.5, -0.5], [0.5, 0.5], [-0.5, 0.5]].map(([u, v]) => simApply(this.T, b.cx + (u * b.w) * c - (v * b.h) * s, b.cy + (u * b.w) * s + (v * b.h) * c));
  }
  add(g, want) {   // new corners inside the slab (inner 88%), stored in reference coordinates
    const b = this.box, c = Math.cos(b.ang), s = Math.sin(b.ang), q = this.quad(), xs = q.map((p) => p[0]), ys = q.map((p) => p[1]);
    const inv = this.inv(), inside = (x, y) => { const [rx, ry] = simApply(inv, x, y), dx = rx - b.cx, dy = ry - b.cy, u = dx * c + dy * s, v = -dx * s + dy * c; return Math.abs(u) < b.w * this.inner && Math.abs(v) < b.h * this.inner; };
    const have = this.pts.map(([x, y]) => [x, y]);
    const fresh = corners(g, this.w, this.h, { x0: Math.min(...xs), y0: Math.min(...ys), x1: Math.max(...xs), y1: Math.max(...ys) }, want, inside)
      .filter(([x, y]) => have.every(([hx, hy]) => Math.abs(hx - x) + Math.abs(hy - y) > 5)).slice(0, Math.max(0, want - have.length));
    for (const [x, y] of fresh) { this.pts.push([x, y]); this.ref.push(simApply(inv, x, y)); }
  }
  inv() { const [a, b, tx, ty] = this.T, d = a * a + b * b, ia = a / d, ib = -b / d; return [ia, ib, -(ia * tx - ib * ty), -(ib * tx + ia * ty)]; }
  update(g) {   // returns true while the slab is followed
    g = norm(g);
    const cur = pyramid(g, this.w, this.h), flat = new Float32Array(this.pts.length * 2);
    this.pts.forEach(([x, y], i) => { flat[2 * i] = x; flat[2 * i + 1] = y; });
    const fw = lk(this.prev, cur, flat), bw = lk(cur, this.prev, fw);
    const P = [], Q = [];
    for (let i = 0; i < this.pts.length; i++) {
      const x = fw[2 * i], y = fw[2 * i + 1];
      if (Number.isNaN(x) || Number.isNaN(bw[2 * i]) || Math.hypot(bw[2 * i] - flat[2 * i], bw[2 * i + 1] - flat[2 * i + 1]) > 1) continue;   // forward-backward check
      P.push(this.ref[i]); Q.push([x, y]);
    }
    this.prev = cur;
    const fit = Q.length >= 6 ? ransacSim(P, Q, 2.5) : null;
    // too few of the slab's points agree any more (it left, or only background is left): lost
    if (!fit || fit.inl.length < Math.max(6, Q.length * 0.45, this.n0 * 0.1)) {
      this.pts = Q; this.ref = P; if (++this.lost > 4) return false; return true;   // a few bad frames are tolerated
    }
    this.lost = 0; this.T = fit.T;
    { const st = this.state(); if (st.cx < -st.w * 0.25 || st.cx > this.w + st.w * 0.25 || st.cy < -st.h * 0.25 || st.cy > this.h + st.h * 0.25) return false; }   // mostly out of the picture
    this.pts = fit.inl.map((k) => Q[k]); this.ref = fit.inl.map((k) => P[k]);
    if (this.pts.length < 60) this.add(g, 110);   // top up as points fall away
    return true;
  }
  state() {   // centre, size and turn of the slab now
    const b = this.box, [cx, cy] = simApply(this.T, b.cx, b.cy), s = Math.hypot(this.T[0], this.T[1]);
    return { cx, cy, w: b.w * s, h: b.h * s, ang: b.ang + Math.atan2(this.T[1], this.T[0]), n: this.pts.length };
  }
}
