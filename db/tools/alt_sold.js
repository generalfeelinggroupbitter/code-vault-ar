// THE SOLD READER (owner, 16 Dec 2026 03:45: "the fastest most accurate model" for new auction results).
// Reads Alt's SOLD LISTINGS page (newest first) page by page, and keeps only the sales of cards in our database.
// Each Alt page already holds its 50 sales in memory (name, number, grade, price, sold date, auction house, Alt asset id),
// so nothing is scrolled, opened or searched one card at a time: about 50 sales every few seconds.
// Load on https://alt.xyz/browse?query=pokemon&soldListings=true&sortBy=newest_first (page 1), after THE MACHINE (for its name matcher):
//   (0,eval)(await (await fetch("https://raw.githubusercontent.com/generalfeelinggroupbitter/code-vault-ar/main/db/tools/alt_machine.js",{cache:"no-store"})).text())
//   (0,eval)(await (await fetch("https://raw.githubusercontent.com/generalfeelinggroupbitter/code-vault-ar/main/db/tools/alt_sold.js",{cache:"no-store"})).text())
//   await cvSold.load()                   -> number of cards it knows
//   cvSold.run("2026-12-09")              -> reads back to that sold date (older pages are not read), in the background
//   cvSold.status()                       -> one short line
//   await cvSold.take(800)                -> packed text (gzip + base64) of the next 800 matched sales; save with db/tools/apply_sold.py
// Matching: a sale is tested only against our cards with the same card number, with THE MACHINE's matcher (number, every word of the
// card id, 1st Edition / Shadowless / Japanese flags). A sale that fits two cards is NOT saved (listed in cvSold.amb instead).
// Once an Alt asset id has matched a card, later sales of that asset are matched by the id (db/sold-assets.json keeps them).
(() => {
  const RAW = "https://raw.githubusercontent.com/generalfeelinggroupbitter/code-vault-ar/main/";
  let wk = null, wid = 0; const wcb = new Map();   // timers in a Worker are not slowed when the tab is hidden (see alt_machine.js)
  try { wk = new Worker(URL.createObjectURL(new Blob(["onmessage=e=>setTimeout(()=>postMessage(e.data[0]),e.data[1])"], { type: "text/javascript" })));
        wk.onmessage = (e) => { const f = wcb.get(e.data); wcb.delete(e.data); if (f) f(); }; } catch (e) { wk = null; }
  const sleep = (ms) => new Promise((r) => { if (!wk) return setTimeout(r, ms); const i = ++wid; wcb.set(i, r); wk.postMessage([i, ms]); });
  const S = window.cvSold = window.cvSold || {};
  S.found = S.found || []; S.amb = S.amb || []; S.seen = S.seen || new Set(); S.asset = S.asset || {}; S.newAssets = S.newAssets || {};
  S.pages = S.pages || 0; S.rows = S.rows || 0; S.skipped = S.skipped || 0; S.gap = S.gap || 2500;
  S.load = async (ref = "main") => { const j = await (await fetch(RAW.replace("/main/", "/" + ref + "/") + "db/sold-index.json", { cache: "no-store" })).json();   // ref: a commit, so a just-pushed list is used at once
    if (!j.cards.length || j.cards[0].length < 5) throw new Error("old card list (no years): load again with the newest commit");
    S.ref = ref; S.idx = {}; j.cards.forEach((c, i) => (S.idx[c[0]] = i));
    S.byNum = {}; S.names = {}; S.year = {}; S.not = {}; for (const [id, n, k, y, no] of j.cards) { (S.byNum[k] = S.byNum[k] || []).push(id); S.names[id] = n; S.year[id] = y || ""; S.not[id] = no || []; }
    Object.assign(S.asset, j.assets || {}); return j.cards.length; };
  // the 50 sales of the page on screen, from the page's own memory
  const docs = () => { const root = document.getElementById("root"), rk = root && Object.keys(root).find((k) => k.startsWith("__reactContainer")); let st = rk && root[rk]; st = st && st.stateNode && st.stateNode.current || st;
    const seen = new WeakSet(); let best = null;
    const scan = (o, d) => { if (best || !o || typeof o !== "object" || d > 6 || seen.has(o)) return; seen.add(o);
      if (Array.isArray(o)) { if (o.length && o[0] && o[0].document && o[0].document.soldDate) { best = o.map((h) => h.document); return; } for (const x of o.slice(0, 60)) scan(x, d + 1); return; }
      for (const k of Object.keys(o)) { if (k === "_owner" || k === "return" || k === "child" || k === "sibling" || k === "stateNode" || k.startsWith("__react")) continue; try { scan(o[k], d + 1); } catch (e) {} } };
    const stack = [st]; while (stack.length && !best) { const f = stack.pop(); if (!f) continue; scan(f.memoizedProps, 0); let s = f.memoizedState, i = 0; while (s && i < 30) { scan(s.memoizedState, 0); s = s.next; i++; } if (f.child) stack.push(f.child); if (f.sibling) stack.push(f.sibling); }
    return best || []; };
  const top = (co) => co === "CGC" ? "CGC Pristine 10" : co === "BGS" ? "BGS Black Label 10" : co + " 10.5";
  const gname = (co, n) => n === 10.5 ? top(co) : n === 0 ? co + " Authentic" : co + " " + n;
  const house = (h) => /fanatics|pwcc/i.test(h) ? "PWCC/Fanatics Collect" : /^ebay/i.test(h) ? "eBay" : /goldin/i.test(h) ? "Goldin" : /heritage/i.test(h) ? "Heritage" : /cardhobby/i.test(h) ? "CardHobby" : /^alt/i.test(h) ? "Alt" : (h || "Alt");
  const TYPE = { AUCTION: "auction", BEST_OFFER: "best offer", BUY_NOW: "buy now", FIXED_PRICE: "fixed price" };
  const M = () => window.cvMachine && window.cvMachine._match;
  // 16 Dec 04:25: our year and Alt's year differ for some real matches (Skyridge 2002/2003, Japanese Gym 1998/2000). Then the sale is kept
  // only if EVERY word of our card id is in its name (numbers without leading zeros): Skyridge Starmie H28 passes, a Base Set 2 Charizard
  // (no "set", no "unlimited") does not pass for our Base Set Unlimited Charizard.
  const z = (w) => /^[a-z]*\d+[a-z]*$/.test(w) ? w.replace(/^([a-z]*)0+(?=\d)/, "$1") : w;
  const full = (name, cid) => { const W = " " + String(name).toLowerCase().replace(/[^a-z0-9]+/g, " ").split(" ").map(z).join(" ") + " ";
    return cid.split("-").filter((w) => w.length > 1).every((w) => W.includes(" " + z(w) + " ")); };
  const one = (d) => {
    if (!d || !d.id || S.seen.has(d.id)) return; S.seen.add(d.id); S.rows++;
    const co = d.gradingCompany, n = parseFloat(d.grade), usd = Math.round(+d.price);
    if (!co || isNaN(n) || !(usd > 0) || d.skippedReason || !d.soldDate) { S.skipped++; return; }
    let id = d.assetId && S.asset[d.assetId];
    if (!id) { const key = String(d.cardNumber || "").toLowerCase().replace(/^0+/, ""), cands = S.byNum[key] || [];
      const up = String(d.name || "").toUpperCase(), yr = (String(d.name || "").match(/^(19|20)\d\d/) || [""])[0];
      // 16 Dec 04:00: two safety checks so a sale of a DIFFERENT printing is never saved on our card (Base Set 2, Celebrations, Evolutions
      // reprints carry the same number and Pokemon): the year must be the card's year, and none of the card's NOT words may be in the name
      const hit = cands.filter((cid) => M()(d.name, cid, S.names[cid]) && !S.not[cid].some((w) => up.includes(w)) && (!yr || !S.year[cid] || yr === S.year[cid] || full(d.name, cid) || (S.yearOff = (S.yearOff || 0) + 1, S.yearLog = (S.yearLog || []).concat(S.yearLog && S.yearLog.length >= 60 ? [] : [d.name + " =/= " + cid]), false)));
      if (hit.length > 1) {   // two of our cards fit: the one whose id words are MOST present in the sale name wins (Base Set 2 over Base Set,
        // 1st Edition over unlimited, Celebrations over the original); a true tie is not saved
        const W = " " + String(d.name).toLowerCase().replace(/[^a-z0-9]+/g, " ") + " ";
        const sc = hit.map((cid) => cid.split("-").filter((w) => w.length > 1 && W.includes(" " + w + " ")).length), mx = Math.max(...sc);
        const top = hit.filter((_, i) => sc[i] === mx);
        if (top.length > 1) { if (S.amb.length < 300) S.amb.push(d.name + " => " + hit.join(" / ")); return; }
        hit.splice(0, hit.length, top[0]); S.picked = (S.picked || 0) + 1; }
      if (!hit.length) return; id = hit[0]; if (d.assetId) { S.asset[d.assetId] = id; S.newAssets[d.assetId] = id; } }
    S.found.push([id, d.soldDate, gname(co, n), usd, house(d.auctionHouse), TYPE[d.auctionType] || "auction", d.id, String(d.name).slice(0, 90)]); };
  S.status = () => (S.running ? "RUNNING" : "STOPPED") + " | page " + S.page + " | pages read " + S.pages + " | sales read " + S.rows + " | ours " + S.found.length +
    " (waiting to be taken) | two-card sales skipped " + S.amb.length + " | year mismatches refused " + (S.yearOff || 0) + " | oldest date " + (S.oldest || "-") + (S.note ? " | " + S.note : "");
  S.stop = () => { S.gen = (S.gen || 0) + 1; S.running = false; return S.status(); };
  S.run = (until) => { if (S.running) return S.status(); if (!S.byNum) return "run await cvSold.load() first"; if (!M()) return "load alt_machine.js first (its matcher is used)";
    S.running = true; S.note = ""; const gen = S.gen = (S.gen || 0) + 1;
    (async () => { let lastFirst = "", rest = 0;
      while (S.gen === gen) {
        let list = [], t0 = Date.now();
        while (Date.now() - t0 < 30000) { list = docs(); if (list.length && list[0].id !== lastFirst) break; await sleep(400); }
        if (!list.length || list[0].id === lastFirst) {   // Alt did not give the next page: rest, then click again
          rest++; S.note = "Alt is slow, resting " + rest + " min"; if (rest > 10) { S.note = "STOPPED: Alt gave no new page for 10 tries"; break; }
          await sleep(60000 * rest); const nx = document.querySelector('button[aria-label="Go to next page"]'); if (nx) nx.click(); continue; }
        rest = 0; S.note = ""; lastFirst = list[0].id; S.page = +(new URLSearchParams(location.search).get("page") || 1);
        list.forEach(one); S.pages++; S.oldest = list[list.length - 1].soldDate;
        if (until && S.oldest < until) { S.note = "DONE: reached " + until; break; }
        const nx = document.querySelector('button[aria-label="Go to next page"]');
        if (!nx || nx.disabled) { S.note = "DONE: last page"; break; }
        await sleep(S.gap); nx.click(); }
      if (S.gen === gen) S.running = false; })();
    return S.status(); };
  S.retake = () => { S.found.unshift(...(S.last || [])); S.last = []; return S.status(); };
  // 16 Dec 04:40: compact text, about 8 characters a sale: card = its line in the card list of commit S.ref, short codes for house and type
  const HC = { "eBay": "E", "PWCC/Fanatics Collect": "P", "Goldin": "G", "Heritage": "H", "CardHobby": "C", "Alt": "A" }, TC = { "auction": "a", "best offer": "b", "buy now": "n", "fixed price": "f" };
  S.take = async (n = 3000) => { const part = S.found.splice(0, n); S.last = part;
    const json = JSON.stringify({ r: S.ref, s: part.map((f) => [S.idx[f[0]], f[1].slice(2).replace(/-/g, ""), f[2], f[3], HC[f[4]] || f[4], TC[f[5]] || f[5]].join("|")).join("\n") });
    const gz = await new Response(new Blob([json]).stream().pipeThrough(new CompressionStream("gzip"))).arrayBuffer();
    let b = ""; const u = new Uint8Array(gz); for (let i = 0; i < u.length; i += 0x8000) b += String.fromCharCode.apply(null, u.subarray(i, i + 0x8000));
    return { sales: part.length, left: S.found.length, text: btoa(b) }; };
})();
