/* The one market rule, shared by every page (display case, AR pointers, vault, Code Base).
   Owner's rule, 8 Dec 2026 (replaces the 6-month rule of 4 and 7 Dec): the Pokémon market moves fast, so "recent" means the LAST MONTH.
   1. Sales in this exact grade in the last month: the last 5 of them, the newest counting most.
   2. Only one sale in the last month: that sale stands on its own.
   2b. Matching grades (owner, 8 Dec 2026): a PSA 9, a BGS 9.5 and a CGC 10 sell for about the same. When this grade has no sale in the last month
       but one of the others did, price it from that sale with the database's ratio (a BGS 9.5 or CGC 10 sells for about 1.3x a PSA 9 modern, 1.6-1.7x vintage).
   3. No sale in the last month: estimate from the neighbouring grade(s) of the same grader that sold in the last month, with the grade step tables
      (vintage / vintage grail / modern; a 10 from a 9 by the PSA 10 pop tier). Both neighbours sold: priced between them.
   4. Nobody nearby sold in the last month: take THE LATEST SALE among this grade and the grades either side. If it is this grade's own,
      that is the price; if it is a neighbour's, step it with the multiplier (owner, 8 Dec 2026 17:23). No "middle", no anchor.
   Sold prices only. Also draws the Sales tab (pop report + recent transactions) and the vendor price box. */
(function () {
  const DAY = 864e5, SIX = 31 * DAY;   // "recent" = the last month (owner, 8 Dec 2026); the name stays for the callers
  const num = (g) => { const m = String(g || "").match(/(\d+(?:\.\d+)?)\s*$/); return m ? parseFloat(m[1]) : NaN; };
  const time = (v) => new Date(String(v).length === 7 ? v + "-15" : v).getTime();
  const special = (g) => /pristine|black/i.test(String(g || ""));
  const money = (n) => { n = Math.round(n); return n >= 1e6 ? "$" + (n / 1e6).toFixed(n >= 1e7 ? 1 : 2).replace(/\.?0+$/, "") + "M" : n >= 1e4 ? "$" + (n / 1e3).toFixed(1).replace(/\.0$/, "") + "K" : "$" + n.toLocaleString("en-US"); };
  const nice = (x) => { const t = new Date(String(x).length === 7 ? x + "-15" : x); return isNaN(t) ? String(x || "") : t.toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" }); };
  const avg = (a) => a.reduce((s, x) => s + x.usd, 0) / a.length;

  /* Grade steps (owner, 7 Dec 2026; re-measured on 2,976 cards' last-12-month sales and updated 8 Dec 2026), medians from the database: price of each grade as a share of the grade above it. */
  const STEP_V = { 8: .52, 7: .64, 6: .71, 5: .82, 4: .78, 3: .95, 2: .98, 1: 1 };           // vintage (2007 and earlier)
  const STEP_G = { 8: .46, 7: .65, 6: .72, 5: .81, 4: .83, 3: .82, 2: .88, 1: 1 };           // vintage grails (PSA 9 at $5,000 or more)
  const STEP_M = { 8: .43, 7: .75, 6: .71, 5: .64, 4: .85, 3: .85, 2: .9, 1: .95 };             // modern (2008 on; 4 and below: too few sales, provisional)
  const tenOver9 = (pop, modern) => modern ? 4.4 : pop == null ? 7.8 : pop < 10 ? 7 : pop < 20 ? 10.4 : pop < 50 ? 12.3 : pop < 100 ? 8.2 : pop < 250 ? 5.6 : 5.1;
  function steps(d, ng, v, my, popList) {
    const ym = String(d.name || d.year || "").match(/(?:^|\D)((?:19|20)\d\d)/), y = ym ? +ym[1] : 0, modern = y >= 2008;
    const G = String(d.grader || "").trim(), pe = (popList || []).find((r) => String(r[0]).trim().toLowerCase() === (G + " 10").toLowerCase()), pop = pe && +pe[1] >= 0 ? +pe[1] : null;
    const R = (T, g) => g === 9 ? 1 / tenOver9(pop, modern) : T[g];   // R(g): price(g) / price(g+1)
    const chain = (T, a, b) => { let f = 1; for (let g = a; g < b; g++) f *= R(T, g); return f; };   // price(a) / price(b), a < b
    const T0 = modern ? STEP_M : STEP_V, p9 = ng === 10 ? v * R(T0, 9) : ng === 9 ? v : v / chain(T0, ng, 9), grail = !modern && p9 >= 5000, T = modern ? STEP_M : grail ? STEP_G : STEP_V;
    const f = my < ng ? chain(T, my, ng) : 1 / chain(T, ng, my);
    return isFinite(f) && f > 0 ? { v: v * f, f, grail, modern, lvl: Math.abs(my - ng) === 1 && my !== 10 && ng !== 10 ? "Moderate" : "Low",
      why: (my === 10 || ng === 10 ? (pop != null ? " and the " + (G + " 10") + " population of " + pop : " (no population on file)") : "") } : null;
  }

  /* Hand-set prices for one-off cards (owner, 7 Dec 2026). */
  const HAND_SET = [{ re: /(?=.*venusaur)(?=.*(disco|8-bit))(?=.*test print)|1833556/i, grade: "TAG 4", usd: 5000, note: "Set by the owner (9 Dec 2026): what he paid, $5,000 in a private sale about three months ago (listed as CGC 4). TAG calls the Disco holo pattern \"8-bit\". A CGC 7.5 sold for $3,650 on eBay, 22 Nov 2026." }, { re: /(?=.*disco)(?=.*charizard)(?=.*test print)|6089193004/i, grade: "CGC AU", usd: 23100, note: "Set by the owner: the CGC Pristine 10 sold for $300,000 (Oct 2026) and only 13 copies are graded by CGC in total, so about 1/13 of it: roughly $23,100. An estimate, not a sale. The two older CGC AU sales ($11,250 and $18,500, Mar and Apr 2026) are over 6 months old." }];
  function of(d, upTo) {   // upTo (YYYY-MM-DD): the market as it stood on that day
    if (!d) return null;
    const G = String(d.grader || "").trim(), me = (G + " " + (d.grade || "")).trim().toLowerCase(), my = num(d.grade), ref = upTo ? time(upTo) + DAY : Date.now();
    const ok = (d.sales || []).filter((x) => x && x.usd > 0 && !x.x && !String(x.g).includes("·") && (!upTo || String(x.d) <= upTo)).sort((a, b) => time(b.d) - time(a.d));
    const isMine = (x) => { const g = String(x.g).trim(); return g.toLowerCase() === me || (!isNaN(my) && !!G && g.toUpperCase().startsWith(G.toUpperCase()) && num(g) === my && special(g) === special(me)); };
    const recent = (x) => ref - time(x.d) <= SIX;
    const mine = ok.filter(isMine), gl = (n) => (G + " " + n).trim();
    const pack = (kind, v, used, extra) => ({ kind, v, n: used.length, sales: used, lo: used.length ? Math.min(...used.map((x) => x.usd)) : v, hi: used.length ? Math.max(...used.map((x) => x.usd)) : v, newest: used[0] ? used[0].d : "", ...extra });
    // 1. this grade, last 6 months, last 5
    const six = mine.filter(recent).slice(0, 5);
    if (six.length) {
      const wt = (x) => 5 - six.indexOf(x);   // newest counts most: 5, 4, 3, 2, 1 (owner, 8 Dec 2026)
      let v = six.reduce((t, x) => t + x.usd * wt(x), 0) / six.reduce((t, x) => t + wt(x), 0), blend = "";
      return pack("last5", v, six, { text: money(v), label: (d.verified ? "✓ " : "") + "Market · last " + six.length, cap: "Market",
        sub: (six.length > 1 ? money(Math.min(...six.map((x) => x.usd))) + " – " + money(Math.max(...six.map((x) => x.usd))) + " · " : "") + "newest " + nice(six[0].d),
        meta: six.length > 1 ? "last " + six.length + " sales · newest weigh most · last month" : "from the only sale in the last month",
        basis: "Weighted average of the last " + (six.length === 1 ? "sale" : six.length + " sales") + " in " + (G + " " + (d.grade || "")).trim() + " from the last month (the newest counts most): " + six.map((x) => money(x.usd) + " (" + nice(x.d) + ")").join(", ") + "." + blend }); }
    // hand-set price (owner, 7 Dec 2026): only when this grade has no sale in the last month. A real recent sale always wins.
    const hay = ["name", "sub", "label", "cert", "certNo", "title", "set"].map((k) => JSON.stringify(d[k] || "")).join(" "), hs = HAND_SET.find((h) => h.re.test(hay) && h.grade.toLowerCase() === me);
    if (hs) return pack("set", hs.usd, [], { text: "~" + money(hs.usd), label: "Estimate · set price", cap: "Estimate", sub: "set from the card's rarity", meta: "no sale in the last month · set from rarity", basis: hs.note });
    // this grade's older sales (last 5 within 12 months of its newest)
    const old = mine.length ? mine.filter((x) => time(mine[0].d) - time(x.d) <= 365 * DAY).slice(0, 5) : [];
    // 2b. matching grades (owner, 8 Dec 2026): PSA 9 = BGS 9.5 = CGC 10, roughly. Ratios to a PSA 9 measured on the database (8 Dec 2026).
    const ymm = String(d.name || d.year || "").match(/(?:^|\D)((?:19|20)\d\d)/), modernCard = ymm ? +ymm[1] >= 2008 : false;
    const EQ = { "psa 9": 1, "bgs 9.5": modernCard ? 1.31 : 1.66, "cgc 10": modernCard ? 1.33 : 1.57 };
    if (EQ[me] != null) {
      const twin = Object.keys(EQ).filter((k) => k !== me).map((k) => ({ k, s: ok.filter(recent).filter((x) => String(x.g).trim().toLowerCase() === k).slice(0, 5) })).filter((t) => t.s.length).sort((a, b) => time(b.s[0].d) - time(a.s[0].d))[0];
      if (twin) { const tw = twin.s.reduce((t, x, i) => t + x.usd * (5 - i), 0) / twin.s.reduce((t, x, i) => t + (5 - i), 0), v = tw / EQ[twin.k] * EQ[me], nm = twin.k.toUpperCase().replace("BGS", "BGS").replace("CGC", "CGC");
        return pack("nearby", v, [], { br: { kind: "twin", v, lvl: "Moderate" }, text: "~" + money(v), label: "Estimate · from " + nm, cap: "Estimate", sub: "from " + nm + " · matching grade", meta: "no sale in the last month · from " + nm,
          basis: "No " + (G + " " + (d.grade || "")).trim() + " sale in the last month. A PSA 9, a BGS 9.5 and a CGC 10 sell for about the same, so it is priced from the " + nm + " sales in the last month (" + twin.s.map((x) => money(x.usd) + " " + nice(x.d)).join(", ") + ")" + (EQ[me] === EQ[twin.k] ? "." : ", using the database's ratio for " + (modernCard ? "modern" : "vintage") + " cards (BGS 9.5 and CGC 10 run about " + EQ["cgc 10"].toFixed(2) + "-" + EQ["bgs 9.5"].toFixed(2) + " times a PSA 9).") + " An estimate, not a sale." }); }
    }
    // 3. the neighbouring grades of the same grader that sold in the last month
    if (!isNaN(my) && G && !special(d.grade)) {
      // owner, 8 Dec 2026 17:20: a grade with no sale in the last month NEVER uses its own older sale. Take the neighbouring grade's
      // price (the last month's sales if it has any, otherwise just its latest sale) and step it with the multiplier. No "middle", no anchor.
      const by = {}; ok.filter((x) => ref - time(x.d) <= 365 * DAY).forEach((x) => { const g = String(x.g); if (!g.toUpperCase().startsWith(G.toUpperCase()) || special(g)) return; const n = num(g); if (isNaN(n) || n === my) return; (by[n] = by[n] || []).push(x); });
      const side = (n) => { const r = by[n].filter(recent).slice(0, 5), u = r.length ? r : [by[n][0]], v = r.length ? u.reduce((t, x, i) => t + x.usd * (5 - i), 0) / u.reduce((t, x, i) => t + (5 - i), 0) : u[0].usd;
        return { g: n, v, d: u[0].d, n: u.length, sales: u, adj: null, stale: !r.length }; };
      const adjNote = (x) => x && x.stale ? " (" + gl(x.g) + " has no sale in the last month, so its latest sale, " + money(x.v) + " on " + nice(x.d) + ", is used)" : "";
      const ns = Object.keys(by).map(Number), loN = ns.filter((n) => n < my).sort((a, b) => b - a)[0], hiN = ns.filter((n) => n > my).sort((a, b) => a - b)[0];
      const lo = loN != null ? side(loN) : null, hi = hiN != null ? side(hiN) : null;
      const adj = (x) => !!x && Math.abs(x.g - my) <= 1, adjOne = adj(lo) && adj(hi) ? null : adj(lo) ? lo : adj(hi) ? hi : null;
      const fresh = (x) => !!x && !x.stale;
      if (!fresh(lo) && !fresh(hi) && (lo || hi || old.length)) {   // step 4 (owner, 8 Dec 2026 17:23): nobody nearby sold in the last month: take THE LATEST SALE of this grade or the grades either side, and step it with the multiplier
        const nb = [lo, hi].filter(Boolean).sort((a, b) => time(b.d) - time(a.d) || Math.abs(a.g - my) - Math.abs(b.g - my))[0];
        if (old.length && (!nb || time(old[0].d) >= time(nb.d))) { const v = old[0].usd;
          return pack("older", v, [old[0]], { text: "~" + money(v), label: "Estimate · latest sale", cap: "Estimate", sub: "last sold " + nice(old[0].d), meta: "no sale in the last month · last sold " + nice(old[0].d),
            basis: "No sale in the last month in " + gl(my) + " or the grades either side. The latest sale among them is this grade's own: " + money(v) + " on " + nice(old[0].d) + ". An estimate, not a sale." }); }
        if (nb && Number.isInteger(my) && my >= 1 && my <= 10) { const st = steps(d, nb.g, nb.v, my, d.pop);
          if (st) return pack("nearby", st.v, [], { br: { lo, hi, kind: "steps", v: st.v, lvl: "Low" }, text: "~" + money(st.v), label: "Estimate · from " + gl(nb.g), cap: "Estimate", sub: gl(nb.g) + " × " + st.f.toFixed(2), meta: "no sale in the last month · from " + gl(nb.g),
            basis: "No sale in the last month in " + gl(my) + " or the grades either side. The latest sale among them is " + gl(nb.g) + ": " + money(nb.v) + " on " + nice(nb.d) + ". Using the database's " + (st.grail ? "grail" : st.modern ? "modern" : "vintage") + " grade steps" + st.why + ", " + gl(my) + " is " + st.f.toFixed(2) + " times that. An estimate, not a sale." }); }
      }
      if (lo && hi && hi.v > lo.v && fresh(lo) === fresh(hi)) { const f = (my - lo.g) / (hi.g - lo.g), v = Math.exp(Math.log(lo.v) + (Math.log(hi.v) - Math.log(lo.v)) * f);
        return pack("nearby", v, [], { br: { lo, hi, kind: "between", v }, text: "~" + money(v), label: "Estimate · nearby grades", cap: "Estimate", sub: "between " + gl(lo.g) + " and " + gl(hi.g), meta: "between " + gl(lo.g) + " and " + gl(hi.g) + " · last month",
          basis: "No " + gl(my) + " sale in the last month, so it is priced between " + gl(lo.g) + " (" + money(lo.v) + ") and " + gl(hi.g) + " (" + money(hi.v) + ")." + adjNote(lo) + adjNote(hi) + (old.length ? " " + gl(my) + " last sold for " + money(old[0].usd) + " on " + nice(old[0].d) + "." : "") + " An estimate, not a sale." }); }
      if ((lo || hi) && Number.isInteger(my) && my >= 1 && my <= 10) {   // step 3: a neighbour sold in the last month: step it through the grade step tables
        const s = fresh(lo) && fresh(hi) ? (my - lo.g <= hi.g - my ? lo : hi) : fresh(lo) ? lo : fresh(hi) ? hi : null, st = s && steps(d, s.g, s.v, my, d.pop);
        if (st) return pack("nearby", st.v, [], { br: { lo, hi, kind: "steps", v: st.v, lvl: st.lvl }, text: "~" + money(st.v), label: "Estimate · from " + gl(s.g), cap: "Estimate", sub: gl(s.g) + " × " + st.f.toFixed(2) + (st.grail ? " (grail)" : st.modern ? " (modern)" : ""), meta: "from " + gl(s.g) + " · " + (st.grail ? "grail" : st.modern ? "modern" : "vintage") + " steps",
          basis: "No " + gl(my) + " sale in the last month, so it comes from the neighbouring grade " + gl(s.g) + " (" + (s.stale ? "its latest sale, " + money(s.v) + " on " + nice(s.d) : money(s.v) + " over the last month") + ")." + " Using the database's " + (st.grail ? "grail" : st.modern ? "modern" : "vintage") + " grade steps" + st.why + ", it is estimated at " + st.f.toFixed(2) + " times the " + gl(s.g) + " price. An estimate, not a sale." }); }
    }
    // 3. only older sales in this grade
    if (old.length) { const v = avg(old);
      return pack("older", v, old, { text: "~" + money(v), label: "Estimate · older sales", cap: "Estimate", sub: "last sold " + nice(old[0].d), meta: "no sale in the last month · last sold " + nice(old[0].d),
        basis: "No sale in this grade in the last month. Based on its last " + (old.length === 1 ? "sale" : old.length + " sales") + " (newest " + nice(old[0].d) + "). An estimate, not a sale." }); }
    return null;
  }


  /* How sure the market price is, and the range it could sit in: High / Moderate / Low with a bar. */
  function confidence(m) {
    if (!m || !(m.v > 0)) return null;
    let lvl, lo, hi, why;
    if (m.kind === "last5") {
      const n = m.n || 1; lvl = n >= 4 ? "High" : n >= 2 ? "Moderate" : "Low";
      lo = n > 1 ? m.lo : m.v * 0.85; hi = n > 1 ? m.hi : m.v * 1.15;
      why = n === 1 ? "Only one sale in the last month" : n + " sales in the last month";
    } else if (m.kind === "nearby") {
      const b = m.br || {}; lvl = b.kind === "between" ? "Moderate" : (b.kind === "anchored" || b.kind === "steps" || b.kind === "stacked" || b.kind === "twin") ? b.lvl : "Low";
      if (b.kind === "between" && b.lo && b.hi) { lo = Math.min(b.lo.v, b.hi.v); hi = Math.max(b.lo.v, b.hi.v); } else if (b.kind === "multiple") { lo = m.v * 0.7; hi = m.v * 1.3; } else if (b.kind === "anchored") { lo = m.v * 0.7; hi = m.v * 1.4; } else if (b.kind === "twin") { lo = m.v * 0.75; hi = m.v * 1.3; } else if (b.kind === "steps") { lo = m.v * 0.65; hi = m.v * 1.35; } else if (b.kind === "stacked") { lo = m.v * 0.6; hi = m.v * 1.6; } else { lo = m.v * 0.75; hi = m.v * 1.25; }
      why = b.kind === "twin" ? "Estimated from a matching grade (PSA 9 / BGS 9.5 / CGC 10)" : b.kind === "between" ? "Estimated from the grades either side" : b.kind === "stacked" ? "From its old sale and the grade next to it" : b.kind === "steps" ? "Estimated from the grade next to it, using grade steps" : b.kind === "anchored" ? "From its last sale, moved by the grade next to it" : b.kind === "multiple" ? "Estimated from the grade below" : "Estimated from one nearby grade";
    } else if (m.kind === "set") { lvl = "Low"; lo = m.v * 0.5; hi = m.v * 1.5; why = "Set from the card's rarity (13 graded by CGC)"; }
    else { lvl = "Low"; lo = m.v * 0.75; hi = m.v * 1.25; why = "No sale in the last month"; }
    lo = Math.min(lo, m.v); hi = Math.max(hi, m.v);
    return { level: lvl, lo, hi, v: m.v, why };
  }
  function confBar(m) {
    const c = confidence(m); if (!c) return null;
    const col = c.level === "High" ? "#1a9b4b" : c.level === "Moderate" ? "#111111" : "#d12a22";   // owner, 7 Dec 2026: High green, Moderate black, Low red
    const w = el("div", "mkconf"); w.style.cssText = "margin:10px 0 4px;padding:12px 14px;border-radius:16px;background:var(--bg,#f4f4f4);font-family:Poppins,sans-serif";
    const top = el("div"); top.style.cssText = "display:flex;justify-content:space-between;align-items:center;gap:8px";
    const a = el("b", "", "Price confidence"); a.style.cssText = "font-size:13px;font-weight:700";
    const b = el("span", "", "● " + c.level); b.style.cssText = "font-size:13px;font-weight:700;color:" + col;
    top.append(a, b);
    // the bar is a gauge (owner, 7 Dec 2026): High fills most of it in green, Moderate about half in black, Low a little in red
    const fill = c.level === "High" ? 85 : c.level === "Moderate" ? 55 : 25;
    const track = el("div", "mkconf-track"); track.style.cssText = "position:relative;height:8px;border-radius:4px;background:#e2e2e2;margin:14px 0 8px;overflow:hidden";
    const seg = el("div", "mkconf-fill"); seg.style.cssText = "position:absolute;left:0;top:0;height:8px;border-radius:4px;background:" + col + ";width:" + fill + "%";
    track.append(seg);
    const lab = el("div"); lab.style.cssText = "display:flex;justify-content:space-between;font-size:12px;font-weight:600;color:#666";
    lab.append(el("span", "", "Low " + money(c.lo)), el("span", "", "High " + money(c.hi)));
    const why = el("div", "", c.why); why.style.cssText = "font-size:12px;color:#777;margin-top:6px";
    w.append(top, track, lab, why); return w;
  }

  // ---------- vendor price: 70 to 95 percent of the market, to show a client ----------
  const VKEY = "cv.vendor", PCTS = [70, 75, 80, 85, 90, 95];
  const vendor = () => { try { const v = JSON.parse(localStorage.getItem(VKEY) || "{}"); return { on: !!v.on, pct: PCTS.includes(v.pct) ? v.pct : 80 }; } catch (e) { return { on: false, pct: 80 }; } };
  const setVendor = (v) => { try { localStorage.setItem(VKEY, JSON.stringify(v)); } catch (e) {} };

  const el = (t, cls, txt) => { const e = document.createElement(t); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; };
  function css() {
    if (document.getElementById("cvMarketCss")) return; const s = el("style"); s.id = "cvMarketCss";
    s.textContent = `
.mkpb{margin:4px 0 12px;padding:11px 12px 12px;border-radius:14px;background:rgba(255,255,255,.07)}
.mkpb .mkpbh{display:flex;align-items:baseline;justify-content:space-between;gap:8px;font:800 10px Poppins,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:#9a9da3}
.mkpb .mkpbh b{font:800 15px Poppins,sans-serif;letter-spacing:0;text-transform:none;color:#fff}
.mkpb .mkpbt{display:flex;gap:6px;margin:9px 0 10px;flex-wrap:wrap}
.mkpb .mkpbt button{all:unset;cursor:pointer;padding:5px 11px;border-radius:99px;font:700 11.5px Poppins,sans-serif;color:#d6d8dc;background:rgba(255,255,255,.08)}
.mkpb .mkpbt button[aria-pressed=true]{background:#fff;color:#111}
.mkpb .mkpbt button[data-empty]{opacity:.45}
.mkpb .mkpbbar{display:flex;height:14px;border-radius:99px;overflow:hidden;background:rgba(255,255,255,.08)}
.mkpb .mkpbbar i{display:block;height:100%;min-width:3px}
.mkpb .mkpbbar i.me{outline:2px solid #fff;outline-offset:-2px}
.mkpb .mkpbl{display:flex;flex-wrap:wrap;gap:4px 12px;margin-top:9px;font:600 11.5px Poppins,sans-serif;color:#d6d8dc}
.mkpb .mkpbl span{display:inline-flex;align-items:center;gap:5px;white-space:nowrap}
.mkpb .mkpbl span.me{color:#fff;font-weight:800}
.mkpb .mkpbl i{width:9px;height:9px;border-radius:3px;display:inline-block}
.mkpb{padding-bottom:14px}
.mkpb .mkpbn{margin-top:8px;line-height:1.45;font:500 11px Poppins,sans-serif;color:#9a9da3}

.mkvend{margin:2px 0 12px;padding:10px 12px;border-radius:14px;background:rgba(255,255,255,.07)}
.mkvend .mkrow{display:flex;align-items:center;justify-content:space-between;gap:10px;font:700 12.5px Poppins,sans-serif;color:#fff}
.mkvend .mkrow small{display:block;font:500 10.5px Poppins,sans-serif;color:#9a9da3;margin-top:1px}
.mksw{all:unset;cursor:pointer;flex:none;width:42px;height:24px;border-radius:99px;background:rgba(255,255,255,.2);position:relative;transition:background .15s}
.mksw::after{content:"";position:absolute;top:3px;left:3px;width:18px;height:18px;border-radius:50%;background:#fff;transition:transform .15s}
.mksw[aria-checked="true"]{background:#e80012}.mksw[aria-checked="true"]::after{transform:translateX(18px)}
.mkpcts{display:flex;gap:5px;margin-top:10px}
.mkpcts button{all:unset;cursor:pointer;flex:1;text-align:center;padding:7px 0;border-radius:9px;background:rgba(255,255,255,.09);font:700 11.5px Poppins,sans-serif;color:#c9cbd0}
.mkpcts button[aria-pressed="true"]{background:#fff;color:#111}
.mkoffer{display:flex;align-items:baseline;justify-content:space-between;margin-top:10px;font:500 11px Poppins,sans-serif;color:#9a9da3}
.mkoffer b{font:800 22px Poppins,sans-serif;color:#fff}
.mkpoph{display:flex;align-items:center;gap:8px;margin:2px 0 8px}
.mkpoph span{font:700 10px Poppins,sans-serif;letter-spacing:.08em;color:#9a9da3;text-transform:uppercase;margin-right:auto}
.mkpoph button{all:unset;cursor:pointer;padding:5px 11px;border-radius:8px;background:rgba(255,255,255,.09);font:700 11px Poppins,sans-serif;color:#c9cbd0}
.mkpoph button[aria-pressed="true"]{background:#e80012;color:#fff}
.mkpop{display:flex;gap:6px;overflow-x:auto;padding-bottom:4px;margin-bottom:12px;scrollbar-width:none;-webkit-overflow-scrolling:touch}
.mkpop::-webkit-scrollbar{display:none}
.mkpop button{all:unset;cursor:pointer;flex:none;min-width:54px;box-sizing:border-box;padding:8px 10px;border-radius:11px;background:rgba(255,255,255,.07);text-align:center;border-bottom:2px solid transparent}
.mkpop button i{display:block;font:600 10px Poppins,sans-serif;font-style:normal;color:#9a9da3}
.mkpop button b{display:block;font:700 15px Poppins,sans-serif;color:#fff;margin-top:1px}
.mkpop button.mine i{color:#ff8a93}
.mkpop button[aria-pressed="true"]{background:rgba(232,0,18,.16);border-bottom-color:#e80012}
.mkpop button[aria-pressed="true"] b{color:#ff6b76}
.mktxh{font:700 13px Poppins,sans-serif;color:#fff;margin:4px 0 6px}
.mktx{display:flex;align-items:center;gap:11px;padding:10px 0;border-top:1px solid rgba(255,255,255,.09);text-decoration:none;color:inherit}
.mktx .mkv{flex:none;width:58px;font:800 11px Poppins,sans-serif;color:#fff;text-align:center;padding:6px 0;border-radius:8px;background:rgba(255,255,255,.09);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.mktx .mkm{flex:1;min-width:0}
.mktx .mkm b{display:block;font:700 13px Poppins,sans-serif;color:#ff6b76}
.mktx .mkm small{display:block;font:500 11px Poppins,sans-serif;color:#9a9da3;margin-top:1px}
.mktx .mkp{text-align:right;flex:none}
.mktx .mkp b{display:block;font:800 14px Poppins,sans-serif;color:#fff}
.mktx .mkp small{display:block;font:500 10.5px Poppins,sans-serif;color:#9a9da3;margin-top:1px}
.mktx.used .mkp b::after{content:" ●";color:#e80012;font-size:8px;vertical-align:middle}
.mknone{font:500 12px Poppins,sans-serif;color:#9a9da3;padding:12px 0}
.mkmore{all:unset;cursor:pointer;display:block;width:100%;text-align:center;padding:10px 0;font:700 12px Poppins,sans-serif;color:#c9cbd0;border-top:1px solid rgba(255,255,255,.09)}`;
    document.head.append(s);
  }

  /* The vendor box in the Market tab. redraw() is called after a change so the page can refresh its header. */
  function vendorBox(box, m, redraw) {
    css(); const v = vendor(), w = el("div", "mkvend"), row = el("div", "mkrow"), lab = el("div"), sw = el("button", "mksw");
    lab.append(document.createTextNode("Vendor price")); lab.append(el("small", "", "Show a client 70–95% of the market"));
    sw.type = "button"; sw.setAttribute("role", "switch"); sw.setAttribute("aria-checked", String(v.on)); sw.setAttribute("aria-label", "Vendor price");
    sw.addEventListener("click", (e) => { e.stopPropagation(); setVendor({ ...v, on: !v.on }); redraw(); });
    row.append(lab, sw); w.append(row);
    if (v.on) {
      const ps = el("div", "mkpcts");
      PCTS.forEach((p) => { const b = el("button", "", p + "%"); b.type = "button"; b.setAttribute("aria-pressed", String(p === v.pct)); b.addEventListener("click", (e) => { e.stopPropagation(); setVendor({ on: true, pct: p }); redraw(); }); ps.append(b); });
      w.append(ps);
      if (m && m.v) { const o = el("div", "mkoffer"); o.append(el("span", "", v.pct + "% of " + m.text.replace(/^~/, "")), el("b", "", money(m.v * v.pct / 100))); w.append(o); }
      else w.append(el("div", "mknone", "No market price yet for this grade"));
    }
    box.append(w); return w;
  }
  /* What the header should show: the vendor's price when the vendor switch is on, else null. */
  function vendorHead(m) { const v = vendor(); return v.on && m && m.v ? { big: money(m.v * v.pct / 100), cap: "Vendor price · " + v.pct + "%", meta: v.pct + "% of market " + m.text.replace(/^~/, "") } : null; }

  /* The Sales tab: a pop report you can tap by grade, then the recent transactions for that grade. */
  const pick = {};   // per card: which grader and grade the Sales tab is showing
  function salesView(box, d, key) {
    css(); box.textContent = "";
    const G0 = String(d.grader || "").toUpperCase(), myN = num(d.grade), me = (d.grader + " " + d.grade).trim().toLowerCase();
    const sales = (d.sales || []).filter((x) => x && x.usd > 0 && x.x !== "outlier" && !String(x.g).includes("·")).sort((a, b) => time(b.d) - time(a.d));
    const graderOf = (g) => /^raw/i.test(g) ? "RAW" : (String(g).match(/^[A-Za-z]+/) || [""])[0].toUpperCase();
    const tail = (g) => { const s = String(g).replace(/^[A-Za-z]+\s*/, ""); const n = num(s); return special(s) ? (/black/i.test(s) ? "BL " : "P ") + (isNaN(n) ? "" : n) : !isNaN(n) ? String(n) : s.replace(/AUTHENTIC/i, "AU") || "—"; };
    const pops = {}; (d.pop || []).forEach(([g, n]) => { const k = graderOf(g); (pops[k] = pops[k] || []).push([g, n]); });
    const cnt = {}; sales.forEach((x) => { const k = graderOf(x.g); (cnt[k] = cnt[k] || {})[String(x.g).toLowerCase()] = 1; });
    const graders = [...new Set([G0, ...["PSA", "BGS", "CGC", "TAG", "SGC", "ACE", "RAW"].filter((g) => pops[g] || cnt[g]), ...Object.keys(pops), ...Object.keys(cnt)])].filter(Boolean);
    const st = pick[key] = pick[key] || { grader: G0 || graders[0], grade: me ? me : "all" };
    if (!graders.includes(st.grader)) st.grader = graders[0];
    const draw = () => salesView(box, d, key);
    // pop report
    const hasPop = (d.pop || []).length > 0, h = el("div", "mkpoph"); h.append(el("span", "", hasPop ? "Pop report" : "Grades sold"));
    graders.forEach((g) => { const b = el("button", "", g); b.type = "button"; b.setAttribute("aria-pressed", String(g === st.grader)); b.addEventListener("click", (e) => { e.stopPropagation(); st.grader = g; st.grade = "all"; draw(); }); h.append(b); });
    box.append(h);
    const inG = sales.filter((x) => graderOf(x.g) === st.grader), strip = el("div", "mkpop");
    const cell = (lab, val, id, mine) => { const b = el("button", mine ? "mine" : ""); b.type = "button"; b.dataset.g = id; b.setAttribute("aria-pressed", String(st.grade === id)); b.append(el("i", "", lab), el("b", "", val)); b.addEventListener("click", (e) => { e.stopPropagation(); st.grade = id; draw(); }); strip.append(b); return b; };
    const plist = (pops[st.grader] || []).slice().sort((a, b) => (num(b[0]) || 0) - (num(a[0]) || 0));
    if (plist.length) {
      cell("All", plist.reduce((s, [, n]) => s + (n || 0), 0).toLocaleString("en-US"), "all");
      plist.forEach(([g, n]) => cell(tail(g), Number(n || 0).toLocaleString("en-US"), String(g).toLowerCase(), String(g).toLowerCase() === me));
    } else {   // no population on file for this grader: show how many sales each grade has instead
      const by = {}; inG.forEach((x) => { const k = String(x.g).toLowerCase(); (by[k] = by[k] || { g: x.g, n: 0 }).n++; });
      if (me && graderOf(me) === st.grader && !by[me]) by[me] = { g: me, n: 0 };   // always show the grade being looked at, even with 0 sales
      cell("All", inG.length + " sold", "all");
      Object.values(by).sort((a, b) => (num(b.g) || 0) - (num(a.g) || 0)).forEach((r) => cell(tail(r.g), r.n + " sold", String(r.g).toLowerCase(), String(r.g).toLowerCase() === me));
    }
    box.append(strip);
    const sel = strip.querySelector('[aria-pressed="true"]'); if (sel) try { if (sel.offsetLeft + sel.offsetWidth > strip.clientWidth) strip.scrollLeft = sel.offsetLeft - 64; } catch (e) {}   // bring the chosen grade into view
    // recent transactions
    const m = of(d), used = m && m.kind === "last5" ? m.sales : [];
    const list = st.grade === "all" ? inG : inG.filter((x) => String(x.g).toLowerCase() === st.grade || (num(x.g) === num(st.grade) && special(x.g) === special(st.grade) && !isNaN(num(st.grade))));
    box.append(el("div", "mktxh", "Recent transactions"));
    if (!list.length) { box.append(el("div", "mknone", st.grade === "all" ? "No " + st.grader + " sales on file yet" : "No sale on file in this grade yet. Tap All to see the other grades, or the Market tab for the estimate.")); return; }
    const long = (t) => { t = String(t); const mo = /^\d{4}-\d{2}$/.test(t), x = new Date((mo ? t + "-01" : t) + "T00:00:00"); return isNaN(x) ? t : x.toLocaleDateString("en-US", mo ? { month: "long", year: "numeric" } : { month: "long", day: "numeric", year: "numeric" }); };
    const kind = (v) => { const p = (String(v || "").match(/\(([^)]*)\)/) || ["", ""])[1].toLowerCase(); return /best offer/.test(p) ? "Best offer" : /auction/.test(p) ? "Auction" : /buy now|fixed/.test(p) ? "Buy now" : /your purchase/.test(p) ? "Your purchase" : "Sold"; };
    const site = (v) => String(v || "").replace(/^Alt-reported\s*/i, "").replace(/\s*\(.*\)/, "").replace(/^PWCC\//, "").replace(/ sold data| Collect| via Alt| \/ Alt/g, "").trim() || "Sale";
    let shown = 0; const more = () => {
      list.slice(shown, shown + 12).forEach((q) => { const r = el(q.url ? "a" : "div", "mktx" + (used.includes(q) ? " used" : "")); if (q.url) { r.href = q.url; r.target = "_blank"; r.rel = "noopener"; }
        const mid = el("div", "mkm"), pr = el("div", "mkp"); mid.append(el("b", "", kind(q.v)), el("small", "", long(q.d))); pr.append(el("b", "", "$" + Math.round(q.usd).toLocaleString("en-US")), el("small", "", String(q.g)));
        r.append(el("span", "mkv", site(q.v)), mid, pr); box.insertBefore(r, btn.parentNode ? btn : null); });
      shown += 12; if (shown >= list.length) btn.remove(); };
    const btn = el("button", "mkmore", "Show more"); btn.type = "button"; btn.addEventListener("click", (e) => { e.stopPropagation(); more(); });
    if (list.length > 12) box.append(btn); more();
    if (used.length && (st.grade === me || st.grade === "all")) box.append(el("div", "mknone", "● counted in the market price"));
  }


  /* Population bar (Market tab): graded population of this card, toggled Total / PSA / CGC / TAG / BGS (owner, 4 Dec 2026). */
  const popPick = {};
  function popBar(box, d, key) {
    css();
    const GR = ["PSA", "CGC", "TAG", "BGS"], COL = { PSA: "#ff4d5a", CGC: "#2bb3a3", TAG: "#8b6cff", BGS: "#e8b23a" };
    const gOf = (g) => (String(g).match(/^[A-Za-z]+/) || [""])[0].toUpperCase();
    const gN = (g) => { const m = String(g).match(/(\d+(?:\.\d+)?)/); return m ? parseFloat(m[1]) : -1; };
    const rank = (g) => gN(g) + (special(g) ? (/black/i.test(g) ? 0.3 : 0.2) : 0);
    const short = (g) => { const t = String(g).replace(/^[A-Za-z]+\s*/, ""); return /black/i.test(t) ? "BL 10" : /pristine/i.test(t) ? "Pristine 10" : t || "—"; };
    const by = {}; (d.pop || []).forEach(([g, n]) => { const k = gOf(g); if (!GR.includes(k) || !(n > 0)) return; (by[k] = by[k] || []).push([g, +n]); });
    const tot = (k) => (by[k] || []).reduce((a, [, n]) => a + n, 0), all = GR.reduce((a, k) => a + tot(k), 0);
    const me = (String(d.grader || "") + " " + String(d.grade || "")).trim().toLowerCase(), myG = String(d.grader || "").toUpperCase();
    const st = popPick[key] = popPick[key] || { v: "TOTAL" };
    const w = el("div", "mkpb");
    const render = () => { w.textContent = ""; const h = el("div", "mkpbh"), draw = render;
    const cur = st.v === "TOTAL" ? all : tot(st.v);
    h.append(el("span", "", st.v === "TOTAL" ? "Graded population" : st.v + " population"), el("b", "", cur ? cur.toLocaleString("en-US") : "—")); w.append(h);
    const tg = el("div", "mkpbt");
    ["TOTAL", ...GR].forEach((k) => { const b = el("button", "", k === "TOTAL" ? "Total" : k); b.type = "button"; b.setAttribute("aria-pressed", String(st.v === k)); if (k !== "TOTAL" && !tot(k)) b.dataset.empty = "1";
      b.addEventListener("click", (e) => { e.stopPropagation(); st.v = k; draw(); }); tg.append(b); });
    w.append(tg);
    const bar = el("div", "mkpbbar"), leg = el("div", "mkpbl"), seg = (n, col, lab, mine) => { const i = el("i", mine ? "me" : ""); i.style.width = (n / cur * 100) + "%"; i.style.background = col; i.title = lab + ": " + n.toLocaleString("en-US"); bar.append(i);
      const sp = el("span", mine ? "me" : ""), dot = el("i"); dot.style.background = col; sp.append(dot, document.createTextNode(lab + ": " + n.toLocaleString("en-US") + (n === 1 ? " card" : " cards") + (cur ? " (" + Math.round(n / cur * 100) + "%)" : ""))); leg.append(sp); };
    if (!cur) {
      w.append(bar, el("div", "mkpbn", st.v === "TOTAL" ? "No population on file for this card yet. The Miners are adding it." : "No " + st.v + " population on file for this card yet."));
    } else if (st.v === "TOTAL") {
      GR.forEach((k) => { if (tot(k)) seg(tot(k), COL[k], k, k === myG); }); w.append(bar, leg);
    } else {
      const list = by[st.v].slice().sort((a, b) => rank(b[0]) - rank(a[0])), base = COL[st.v];
      list.forEach(([g, n], i) => seg(n, "color-mix(in srgb, " + base + " " + Math.max(25, 100 - i * 22) + "%, #222)", st.v + " " + short(g), String(g).toLowerCase() === me));
      w.append(bar, leg);
      const mine = list.find(([g]) => String(g).toLowerCase() === me);
      if (mine) { const higher = list.filter(([g]) => rank(g) > rank(mine[0])).reduce((a, [, n]) => a + n, 0); const tcur = list.reduce((a, [, n]) => a + n, 0); w.append(el("div", "mkpbn", "Your slab is a " + mine[0] + ". " + mine[1].toLocaleString("en-US") + (mine[1] === 1 ? " card has" : " cards have") + " this grade, and " + higher.toLocaleString("en-US") + (higher === 1 ? " card is" : " cards are") + " graded higher (" + Math.round(higher / Math.max(1, tcur) * 100) + "% of " + st.v + " cards beat yours)."));}
    }
    if (d.popAsOf) w.append(el("div", "mkpbn", "Population as of " + d.popAsOf));
    };
    render();
    box.append(w); return w;
  }

  // 11 Dec 13:54 (owner): an "i" by the price opens the market rule, written for users
  const RULE = [
    ["Sold prices only", "We only use what slabs actually sold for: auctions, buy-it-now and accepted offers."],
    ["The last month matters most", "The Pokémon market moves fast, so the price comes from the last 5 sales of this exact grade in the last month, with the newest counting most."],
    ["Just one recent sale", "If only one sold this month, that sale is the price."],
    ["Matching grades", "A PSA 9, a BGS 9.5 and a CGC 10 sell for about the same, so a recent sale of one helps price the others."],
    ["Nothing recent nearby", "We use the latest sale of this grade or the grade beside it. These show as an Estimate, not Market."],
    ["Where sales come from", "eBay, Fanatics, Goldin, Heritage and more, collected over the last 12 months."],
    ["Not financial advice", "Prices are estimates from past sales, for information only. They aren't financial advice or an offer to buy or sell, and a slab can sell for more or less. Always do your own research."],
  ];
  function ruleSheet() {
    document.getElementById("cvRule")?.remove();
    const w = document.createElement("div"); w.id = "cvRule"; w.setAttribute("role", "dialog"); w.setAttribute("aria-label", "How we price a slab");
    w.style.cssText = "position:fixed;inset:0;z-index:9998;background:rgba(0,0,0,.45);display:flex;align-items:flex-end";
    const b = document.createElement("div"); b.style.cssText = "width:100%;max-height:82vh;overflow:auto;background:#fff;color:#111;border-radius:22px 22px 0 0;padding:20px 20px calc(18px + env(safe-area-inset-bottom));box-sizing:border-box;font:500 14px/1.5 Poppins,sans-serif";
    b.innerHTML = '<h3 style="margin:0 0 4px;font:800 19px Poppins,sans-serif">How we price a slab</h3><p style="margin:0 0 12px;color:#6d7178">Same card, same grade, real sales.</p>' +
      RULE.map(([h, t], i) => '<div style="display:flex;gap:10px;padding:9px 0;border-top:1px solid #f0f0f2"><b style="flex:none;width:22px;height:22px;border-radius:50%;background:#e80012;color:#fff;font:700 12px/22px Poppins,sans-serif;text-align:center">' + (i + 1) + '</b><div><b style="font-weight:700">' + h + "</b><br>" + t + "</div></div>").join("") +
      '<button type="button" style="width:100%;margin-top:12px;border:0;border-radius:99px;padding:13px;background:#111;color:#fff;font:800 15px Poppins,sans-serif">Got it</button>';
    w.append(b); w.addEventListener("click", (e) => { if (e.target === w || e.target.tagName === "BUTTON") w.remove(); }); document.body.append(w);
  }
  function ruleBtn() { const i = document.createElement("button"); i.type = "button"; i.className = "cvrulei"; i.textContent = "i"; i.setAttribute("aria-label", "How we price a slab");
    i.style.cssText = "margin-left:6px;width:18px;height:18px;border-radius:50%;border:1.5px solid currentColor;background:none;color:inherit;font:700 11px/15px Georgia,serif;padding:0;vertical-align:middle;opacity:.75;cursor:pointer";
    i.addEventListener("click", (e) => { e.stopPropagation(); ruleSheet(); }); return i; }
  // owner, 11 Dec 2026 15:01: say plainly, wherever a price shows, that it's information only and not financial advice
  function nfaLine() { const n = document.createElement("div"); n.className = "cvnfa"; n.textContent = "From past sales, for information only · not financial advice";
    n.style.cssText = "font:500 10.5px/1.3 Poppins,sans-serif;opacity:.6;margin-top:4px;letter-spacing:0;text-transform:none"; return n; }
  window.CVMarket = { of, ruleSheet, ruleBtn, nfaLine, confidence, confBar, money, vendor, setVendor, vendorBox, vendorHead, salesView, popBar, SIX_MONTHS_DAYS: 31, RECENT_DAYS: 31 };
})();
