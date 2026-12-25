// THE ERA SWEEP (owner, 16 Dec 2026 12:13: "Just finish it": the DP, HGSS, BW, XY, SM eras, test prints, trophy cards and rare promos).
// Reads Alt's SOLD LISTINGS for one query (e.g. "2008 pokemon"), HIGHEST PRICE FIRST, page by page, until sales drop under $50
// (or to the last page for the "any price" groups). Each page holds its 50 sales in memory (same reader as alt_sold.js).
// Then groups the sales by card, leaves out cards we already have (THE MACHINE's matcher, the Sold Reader's card list),
// and exports the new cards with their sales. Alt keeps only the last 90 days of sold listings, so that is what is read.
// Load on https://alt.xyz/browse?query=<q>&soldListings=true&sortBy=highest_price_first after alt_machine.js and alt_sold.js:
//   await cvSold.load(REF); cvSw.run(50, 2008)  ->  cvSw.status()  ->  cvSw.build(); await cvSw.exp(16)  (text: "BEGIN<gzip+base64>END")
(() => {
  const S = window.cvSw = window.cvSw || { data: {}, pages: 0, log: [] };
  const sl = (ms) => new Promise((r) => setTimeout(r, ms));
  S.docs = () => { const root = document.getElementById("root"), rk = root && Object.keys(root).find((k) => k.startsWith("__reactContainer")); let st = rk && root[rk]; st = st && st.stateNode && st.stateNode.current || st;
    const seen = new WeakSet(); let best = null;
    const scan = (o, d) => { if (best || !o || typeof o !== "object" || d > 6 || seen.has(o)) return; seen.add(o);
      if (Array.isArray(o)) { if (o.length && o[0] && o[0].document && o[0].document.soldDate) { best = o.map((h) => h.document); return; } for (const x of o.slice(0, 60)) scan(x, d + 1); return; }
      for (const k of Object.keys(o)) { if (k === "_owner" || k === "return" || k === "child" || k === "sibling" || k === "stateNode" || k.startsWith("__react")) continue; try { scan(o[k], d + 1); } catch (e) {} } };
    const stack = [st]; while (stack.length && !best) { const f = stack.pop(); if (!f) continue; scan(f.memoizedProps, 0); let s = f.memoizedState, i = 0; while (s && i < 30) { scan(s.memoizedState, 0); s = s.next; i++; } if (f.child) stack.push(f.child); if (f.sibling) stack.push(f.sibling); }
    return best || []; };
  S.g = (d) => { const co = d.gradingCompany; if (!/^(PSA|BGS|CGC|SGC)$/.test(co)) return null; const g = String(d.grade);
    if (/^BL$/i.test(g)) return "BGS Black Label 10"; if (/pristine/i.test(g) || /pristine/i.test(d.gradeKey || "")) return "CGC Pristine 10";
    const x = parseFloat(g); if (isNaN(x)) return null; return x === 0 ? co + " Authentic" : co + " " + x; };
  const H = (h) => /fanatics|pwcc/i.test(h) ? "PWCC/Fanatics Collect" : /^ebay/i.test(h) ? "eBay" : /goldin/i.test(h) ? "Goldin" : /heritage/i.test(h) ? "Heritage" : /cardhobby/i.test(h) ? "CardHobby" : /^alt/i.test(h) ? "Alt" : (h || "Alt");
  const T = { AUCTION: "auction", BEST_OFFER: "best offer", BUY_NOW: "buy now", FIXED_PRICE: "fixed price" };
  S.add = (d) => { const g = S.g(d); if (d.category && d.category !== "POKEMON_CARDS") return; if (/yu.?gi.?oh|one piece|magic the gathering|dragon ball|digimon/i.test(d.name || "")) return; if (!g || !d.assetId || !(+d.price > 0) || d.skippedReason || !d.soldDate) return;
    const a = S.data[d.assetId] = S.data[d.assetId] || { n: d.name, no: d.cardNumber, b: d.brand, y: d.year, sj: d.subject || "", v: d.variety || "", s: {} };
    if (a.sj === undefined) { a.sj = d.subject || ""; a.v = d.variety || ""; }
    a.s[d.id] = [d.soldDate, g, Math.round(+d.price), H(d.auctionHouse), T[d.auctionType] || "auction"]; };
  // min: stop once a whole page is under this price (0 = read to the last page). yr: keep only that year (Alt's year field). keep: optional filter on the sale
  S.run = (min, yr, keep, maxPages = 600) => { if (S.running) return "busy"; S.running = true; S.note = "";
    (async () => { let last = "", p = 0, rest = 0;
      while (p < maxPages) { let L = [], t0 = Date.now();
        while (Date.now() - t0 < 30000) { L = S.docs(); if (L.length && L[0].id !== last) break; await sl(400); }
        if (!L.length || L[0].id === last) { rest++; if (rest > 4) { S.note = "STOPPED: no new page"; break; } await sl(20000 * rest);
          if (rest >= 3) { const nx = document.querySelector('button[aria-label="Go to next page"]'); if (nx) nx.click(); } continue; } // wait for a slow page instead of clicking past it (clicking at once skipped pages)
        rest = 0; last = L[0].id; L.forEach((d) => { if ((!yr || String(d.year) === String(yr)) && (!keep || keep(d))) S.add(d); }); p++; S.pages++;
        S.lastPrice = +L[L.length - 1].price; if (min && S.lastPrice < min) { S.note = "DONE below " + min; break; }
        const nx = document.querySelector('button[aria-label="Go to next page"]'); if (!nx || nx.disabled) { S.note = "DONE last page"; break; }
        await sl(S.gap || 1500); nx.click(); }
      S.running = false; S.log.push([location.search, p, S.note]); })();
    return "started"; };
  S.status = () => [S.running ? "RUN" : "IDLE", S.pages, S.lastPrice, Object.keys(S.data).length, S.note].join(" | ");
  // a card we already have? (Alt asset id seen before, or same number + THE MACHINE's matcher + NOT words + year)
  S.matchOne = (a) => { const C = window.cvSold, M = window.cvMachine._match; if (a.aid && C.asset[a.aid]) return [C.asset[a.aid]];
    const key = String(a.no || "").toLowerCase().replace(/^0+/, ""), cands = C.byNum[key] || [], up = String(a.n).toUpperCase(), yr = String(a.y || "");
    return cands.filter((cid) => { try { return M(a.n, cid, C.names[cid]) && !C.not[cid].some((w) => up.includes(w)) && (!C.year[cid] || !yr || C.year[cid] === yr); } catch (e) { return false; } }); };
  const slug = (s) => String(s || "").normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().replace(/['’]/g, "").replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
  const DROP = new Set(["pokemon", "japanese", "english", "1st", "edition", "unlimited", "holo", "tcg", "and", "the", "dp", "pt", "dp1", "dp2", "dp3", "dp4", "dp5", "pt1", "pt2", "pt3", "pt4", "sm", "xy", "bw", "hgss", "reverse", "foil"]);
  // new card id: Pokemon/subject words, japanese, set words, promo, 1st-edition, extras, holo or reverse-holo, number (digits only for 078DPP-style numbers)
  S.idOf = (a) => { const nm = " " + slug(a.n).replace(/-/g, " ") + " ", jp = / japanese /.test(nm), first = / 1st edition /.test(nm), rev = / reverse /.test(nm), holo = / holo /.test(nm), promo = / promos? /.test(nm);
    let set = slug(a.b).split("-").filter((w) => w && !DROP.has(w) && !/^(diamond|pearl|sun|moon|black|white|heartgold|soulsilver|x|y|promos?)$/.test(w));
    const subj = slug(a.sj).split("-").filter(Boolean); set = set.filter((w) => !subj.includes(w)); if (!subj.length) return null;
    const ex = []; for (const [re, w] of [[/ cosmos /, "cosmos"], [/ cracked ice /, "cracked-ice"], [/ staff /, "staff"], [/ prerelease /, "prerelease"], [/ error /, "error"]]) if (re.test(nm)) ex.push(w);
    let no = String(a.no || "").toLowerCase().replace(/[^a-z0-9]/g, ""); const m = no.match(/^0*(\d+)[a-z]+$/); no = m ? m[1] : no.replace(/^0+(?=\d)/, "");
    const parts = [...subj, ...(jp ? ["japanese"] : []), ...set, ...(promo && !set.includes("promo") ? ["promo"] : []), ...(first ? ["1st-edition"] : []), ...ex, ...(rev ? ["reverse-holo"] : holo ? ["holo"] : []), ...(no && no !== "nno" && no !== "nonum" ? [no] : [])];
    return { id: parts.join("-").replace(/-+/g, "-"), jp, first, rev, holo, promo, set: set.join(" "), subj: subj.join(" "), no }; };
  // group by card. minN sales of $minUsd+, and the 10-grade median (or best sale) at $minUsd+; English non-holos left out. any=true keeps every card.
  S.build = (minN = 2, minUsd = 50, any = false, filt = null) => { const G = {}; let bad = 0, nh = 0; S.badl = []; const M = window.cvMachine._match;
    for (const [aid, a] of Object.entries(S.data)) { if (filt && !filt(a)) continue; a.aid = aid; if (S.matchOne(a).length) continue; const r = S.idOf(a); if (!r) { bad++; continue; }
      let ok = false; try { ok = M(a.n, r.id, a.n); } catch (e) {} if (!ok) { bad++; S.badl.push(a.n + " -> " + r.id); continue; }
      const g = G[r.id] = G[r.id] || { id: r.id, r, b: a.b, assets: [], names: {}, s: {}, y: a.y }; g.assets.push(aid); g.names[a.n] = (g.names[a.n] || 0) + Object.keys(a.s).length; Object.assign(g.s, a.s); }
    const out = []; for (const g of Object.values(G)) { const ss = Object.values(g.s), big = ss.filter((x) => x[2] >= minUsd);
      const p10 = ss.filter((x) => /^(PSA 10|BGS 10|CGC 10|CGC Pristine 10|BGS Black Label 10)$/.test(x[1])).map((x) => x[2]).sort((a, b) => a - b);
      const med = p10.length ? p10[p10.length >> 1] : Math.max(...ss.map((x) => x[2]));
      if (!any && (big.length < minN || med < minUsd)) continue;
      if (!any && !g.r.jp && !g.r.holo && !g.r.rev) { const nm = Object.keys(g.names).join(" ").toLowerCase();
        if (!/full art|secret|gold|rainbow|\bex\b|\bgx\b|\bv\b|vmax|vstar|lv x|prime|legend|break|shiny|cosmos|cracked|promo|radiant|crystal|star|prism|gallery|trophy|staff|prerelease|test|championship|alt art|illustration|hyper|tag team|\/|&/.test(nm)) { nh++; continue; } }
      g.med = med; out.push(g); }
    const ids = new Set(out.map((g) => g.id));   // an asset named without "Holo" goes with the holo card of the same name
    for (const g of out) if (!/-holo(-|$)/.test(g.id) && !g.r.jp) { const h = g.id.replace(/(-\w+)$/, "-holo$1"); if (h !== g.id && ids.has(h)) { const t = out.find((x) => x.id === h); Object.assign(t.s, g.s); Object.assign(t.names, g.names); t.assets.push(...g.assets); g.dead = 1; } }
    S.built = out.filter((g) => !g.dead); return [S.built.length, bad, nh]; };
  const HC = { "eBay": "E", "PWCC/Fanatics Collect": "P", "Goldin": "G", "Heritage": "H", "CardHobby": "C", "Alt": "A" }, TC = { "auction": "a", "best offer": "b", "buy now": "n", "fixed price": "f" };
  S.exp = async (per = 16) => { const A = S.built.map((g) => { const nm = Object.entries(g.names).sort((a, b) => (/^\d{4} Pokemon /.test(b[0]) - /^\d{4} Pokemon /.test(a[0])) || b[1] - a[1])[0][0];
      const cnt = {}; const ss = Object.values(g.s).sort((x, y) => x[0] < y[0] ? 1 : -1).filter((x) => (cnt[x[1]] = (cnt[x[1]] || 0) + 1) <= per)
        .map((x) => [x[0].slice(2).replace(/-/g, ""), x[1].replace("PSA ", "P").replace("CGC ", "C").replace("BGS ", "B").replace("SGC ", "S"), x[2], HC[x[3]] || x[3], TC[x[4]] || x[4]].join(",")).join(";");
      return [g.id, nm, +g.r.jp, +g.r.first, +g.r.rev, +g.r.holo, ss, g.r.set, g.r.subj, g.y, g.assets.join(",")]; });
    const gz = await new Response(new Blob([JSON.stringify(A)]).stream().pipeThrough(new CompressionStream("gzip"))).arrayBuffer();
    let b = ""; const u = new Uint8Array(gz); for (let i = 0; i < u.length; i += 0x8000) b += String.fromCharCode.apply(null, u.subarray(i, i + 0x8000));
    return "BEGIN" + btoa(b) + "END" + "#".repeat(Math.max(0, 300000 - b.length * 4 / 3)); };   // padded so the tool saves it to a file
})();
