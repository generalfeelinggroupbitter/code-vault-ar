// ONE-READ reader for an Alt card's sales-history page (https://alt.xyz/itm/<id>/external). Owner OK 8 Dec 2026 13:12.
// Paste the whole file into javascript_tool (the card's /external page, ~5 s after it opens). It returns:
//   title  - the page title: CHECK it is exactly your card (set, number, No Rarity / 1st Edition / Shadowless, holo or reverse, language)
//   rows   - SHORTHAND "PSA 9=YYMMDD:priceHt,...;PSA 10=...;POP=PSA 9:n,..." (each grade once); the 100 newest sales per grading company (owner, 8 Dec 18:28)
//            (Alt marks Relisted / Listing Price and Pending rows in its own data; those are left out here)
//   busy   - grades whose 16 newest rows are ALL inside 12 months: open that grade's chip, VIEW ALL, SHOW MORE until a row is older
//            than 12 months (only while its company is under 100 sales), then run this file again (it keeps what it already read) and those grades fill in.
(() => {
  const out = window.__cvSales || (window.__cvSales = new Map()), seen = new WeakSet();
  const scan = (o, d) => { if (!o || typeof o !== "object" || d > 6 || seen.has(o)) return; seen.add(o);
    if (o.__typename === "MarketTransaction" && o.id) { out.set(o.id, o); return; }
    if (o.__typename === "CardPop") { (window.__cvPop = window.__cvPop || new Map()).set(o.gradingCompany + "|" + o.gradeNumber, o.count); return; }
    if (Array.isArray(o)) { for (const x of o.slice(0, 800)) scan(x, d + 1); return; }
    for (const k of Object.keys(o)) { if (k === "_owner" || k === "return" || k === "child" || k === "sibling" || k === "stateNode" || k.startsWith("__react")) continue; try { scan(o[k], d + 1); } catch (e) {} } };
  const root = document.getElementById("root"), rk = root && Object.keys(root).find((k) => k.startsWith("__reactContainer"));
  let st = rk && root[rk]; st = st && st.stateNode && st.stateNode.current || st;
  const stack = [st]; while (stack.length) { const f = stack.pop(); if (!f) continue; scan(f.memoizedProps, 0); let s = f.memoizedState, i = 0; while (s && i < 30) { scan(s.memoizedState, 0); s = s.next; i++; } if (f.child) stack.push(f.child); if (f.sibling) stack.push(f.sibling); }
  const cut = new Date(Date.now() - 365 * 864e5).toISOString().slice(0, 10);
  // Alt writes CGC Pristine 10 and BGS Black Label 10 as grade "10.5" (checked 8 Dec 2026 on the No Rarity Charizard: CGC 10.5 pop 1 = our CGC Pristine 10)
  const top = (co) => co === "CGC" ? "CGC Pristine 10" : co === "BGS" ? "BGS Black Label 10" : co + " 10.5";
  const name = (co, n) => isNaN(n) ? co : n === 10.5 ? top(co) : n === 0 ? co + " Authentic" : co + " " + n;
  const g = (t) => { const a = t.attributes || {}; return name(a.gradingCompany || "Raw", parseFloat(a.gradeNumber)); };
  const H = { "eBay": "E", "Goldin Auctions": "G", "Heritage Auctions": "H", "Alt": "A", "CardHobby": "C" };
  const T = { AUCTION: "a", BEST_OFFER: "b", BUY_NOW: "n", FIXED_PRICE: "f" };
  const all = [...out.values()], by = {};
  all.forEach((t) => (by[g(t)] = by[g(t)] || []).push(t));
  // CAP (owner, 8 Dec 2026 18:28): the 100 newest sales PER GRADING COMPANY (PSA, BGS, CGC), across all its grades
  const co = (k) => k.split(" ")[0], inWin = {}; all.forEach((t) => { const k = g(t); if (t.date >= cut && !/^Raw/.test(k)) inWin[co(k)] = (inWin[co(k)] || 0) + 1; });
  const busy = Object.entries(by).filter(([k, v]) => v.length >= 16 && (inWin[co(k)] || 0) < 100 && v.map((t) => t.date).sort()[0] >= cut && !/^Raw/.test(k)).map(([k]) => k);   // only open more rows while that company is still under 100
  const per = {};
  const rows = all.filter((t) => t.date >= cut && !t.consolidatedSkippedReason && !t.subjectToChange && !/^Raw/.test(g(t)) && +t.price > 0)
    .sort((a, b) => (a.date < b.date ? 1 : a.date > b.date ? -1 : 0))
    .filter((t) => (per[co(g(t))] = (per[co(g(t))] || 0) + 1) <= 100)
    .sort((a, b) => (g(a) < g(b) ? -1 : g(a) > g(b) ? 1 : a.date < b.date ? 1 : -1))
    .map((t) => [g(t), t.date.slice(2).replace(/-/g, "") + ":" + Math.round(+t.price) + (H[t.auctionHouse] || (/PWCC|Fanatics/i.test(t.auctionHouse) ? "P" : "A")) + (T[t.auctionType] || "a")]);
  // SHORTHAND (owner OK, 8 Dec 2026 18:26): each grade written once, then its sales: "PSA 9=261126:1200Ea,261015:900Eb;PSA 10=..."; pop as "POP=PSA 9:123,PSA 10:45"
  const grp = {}; rows.forEach(([k, v]) => (grp[k] = grp[k] || []).push(v));
  // population (owner, 8 Dec 2026 14:12): Alt's pop report is on the same page; it rides along in "rows" as POP entries, so the save step stores it too
  const pop = [...(window.__cvPop || new Map())].filter(([k, n]) => n > 0).map(([k, n]) => { const [co, gn] = k.split("|"); return name(co, parseFloat(gn)) + ":" + n; });
  const packed = Object.entries(grp).map(([k, v]) => k + "=" + v.join(",")).concat(pop.length ? ["POP=" + pop.join(",")] : []).join(";");
  return { title: document.title.replace(/ \| Alt$/, ""), sales_read: all.length, in_12_months: rows.length, pop_grades: pop.length, busy, rows: packed };
})();
