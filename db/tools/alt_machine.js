// THE MACHINE (owner, 8 Dec 2026 19:50): reads many cards from Alt on its own, inside ONE Alt tab, without the Miner copying every sale.
// Load it on any alt.xyz page:
//   (0,eval)(await (await fetch("https://raw.githubusercontent.com/generalfeelinggroupbitter/code-vault-ar/main/db/tools/alt_machine.js",{cache:"no-store"})).text())
// Start:   cvMachine.start([{id:"machamp-base-set-1st-edition-holo-8", q:"1999 pokemon base set machamp 1st edition holo 8", url:""}, ...])
// Watch:   cvMachine.status()      -> short line: done / failed / now working on
// Collect: await cvMachine.take(n) -> one packed text for the next n finished cards (gzip + base64), already removed from the machine
// For each card it searches Alt (unless the card's Alt url is given), picks the result whose name matches the card exactly
// (number, Pokemon, 1st Edition / Shadowless / Unlimited, No Rarity, Japanese, holo), opens that card's /external page in a hidden
// frame, and reads the 16 newest sales PER GRADE, any date (owner 16 Dec 13:14: "Last 16 sales"; was: last 12 months) and the PSA / BGS / CGC population. Read only, polite pace.
(() => {
  // 8 Dec 22:52: Chrome slows timers in a hidden tab to once a minute after ~5 minutes ("intensive throttling"),
  // which made shifts take ~2 min a card while short tests took 30 s. Timers inside a Web Worker are not throttled that way.
  let wk = null, wid = 0; const wcb = new Map();
  try { wk = new Worker(URL.createObjectURL(new Blob(["onmessage=e=>setTimeout(()=>postMessage(e.data[0]),e.data[1])"], { type: "text/javascript" })));
        wk.onmessage = (e) => { const f = wcb.get(e.data); wcb.delete(e.data); if (f) f(); }; } catch (e) { wk = null; }
  const sleep = (ms) => new Promise((r) => { if (!wk) return setTimeout(r, ms); const i = ++wid; wcb.set(i, r); wk.postMessage([i, ms]); });
  const M = window.cvMachine = window.cvMachine || {};
  M.done = M.done || []; M.fail = M.fail || []; M.queue = M.queue || []; M.now = M.now || "";
  const fiberRoot = (doc) => { const root = doc.getElementById("root"), rk = root && Object.keys(root).find((k) => k.startsWith("__reactContainer")); let st = rk && root[rk]; return st && st.stateNode && st.stateNode.current || st; };
  const walk = (doc, visit) => { const seen = new WeakSet();
    const scan = (o, d) => { if (!o || typeof o !== "object" || d > 6 || seen.has(o)) return; seen.add(o); if (visit(o)) return;
      if (Array.isArray(o)) { for (const x of o.slice(0, 800)) scan(x, d + 1); return; }
      for (const k of Object.keys(o)) { if (k === "_owner" || k === "return" || k === "child" || k === "sibling" || k === "stateNode" || k.startsWith("__react")) continue; try { scan(o[k], d + 1); } catch (e) {} } };
    const stack = [fiberRoot(doc)]; while (stack.length) { const f = stack.pop(); if (!f) continue; scan(f.memoizedProps, 0); let s = f.memoizedState, i = 0; while (s && i < 30) { scan(s.memoizedState, 0); s = s.next; i++; } if (f.child) stack.push(f.child); if (f.sibling) stack.push(f.sibling); } };
  // 9 Dec 01:15: matching rebuilt so every set can be read (e-series H numbers, Gold Star, promos, SAR, Lv.X, Japanese sets...).
  // A result matches when it has the card's number, its edition/variant flags, and EVERY meaningful word of the card id (Pokemon name and set words).
  const OPT = new Set(["holo", "reverse", "unlimited", "1st", "edition", "japanese", "the", "of", "s", "d", "f", "m", "series", "rare", "illustration", "sar", "ar", "ur", "sr", "chr", "rr", "art", "alt", "special", "secret", "hyper", "ultra", "full", "jp", "sp", "back", "no", "rarity", "shadowless", "glossy", "center", "wizards", "and", "from", "on", "symbol", "test", "print", "version", "foil", "nonholo", "non", "card", "cosmos", "swirl", "regular", "diamond", "pearl", "ssr"]);   // 11 Dec: Alt never writes "SSR" (Shiny Star V Charizard V #307)
  // 9 Dec 11:00 (owner): THE TRANSLATION LIST. Where Alt names a set differently from us, the set's words are swapped for what Alt calls it.
  // Checked in the browser against Alt's own search results for the 139 biggest sets still to read.
  const SETMAP = [
    [/japanese-neo-genesis/, ["neo", "genesis"], /\b(neo 1|neo genesis|to a new world)\b/],
    [/japanese-neo-discovery/, ["neo", "discovery"], /\b(neo 2|neo discovery|crossing the ruins)\b/],
    [/japanese-neo-revelation/, ["neo", "revelation"], /\b(neo 3|neo revelation|awakening legends)\b/],
    [/japanese-neo-destiny/, ["neo", "destiny"], /\b(neo 4|neo destiny|darkne?s+,? and to light)\b/],
    [/carddass/, ["vending"], null],                       // Alt: "Bandai Carddass Japanese Green Prism ..." (sometimes no "Vending")
    [/shiny-vault/, ["shiny", "vault"], /#sv\d/],          // Alt: "Hidden Fates Alolan Ninetales Gx #SV53"
    [/bonds-end-of-time/, ["end"], /bonds to the end of time/],
    [/gold-ur/, ["gold"], null],                            // Alt: "Star Birth Japanese Arceus Vstar #125" (the Gold UR, no "gold")
    // 11 Dec 18:20 (owner: "clean up the names that failed" in the name test)
    [/ho-oh/, ["ho", "oh"], /\bho ?oh\b/],                 // Alt: "Hooh Legend #111"
    [/top-half|bottom-half/, ["top", "bottom", "half"], null], // Alt leaves the half off; the number tells them apart (111 top, 112 bottom)
    [/ivy-pikachu/, ["ivy"], null],                          // Alt: "Corocoro Comics Promo Japanese Glossy Pikachu #25" (Ivy Pikachu)
    // 12 Dec 01:10 (owner: "stop the miners and correct all the names"): from the 325-card fail list
    [/firered-leafgreen/, ["firered", "leafgreen"], /\bfire ?red (and |& )?leaf ?green\b/],   // Alt: "Ex Fire Red and Leaf Green", "Firered & Leafgreen"
    [/double-rare|gold-hyper-rare/, ["double", "gold"], null],  // Alt: "Obsidian Flames Charizard Ex #125" / "Hyper Rare Charizard Ex #228"
    [/japanese-dp-/, ["dp"], null],                          // Alt: "Shining Darkness Japanese 1st Edition Holo Charizard #006"
    [/^crystal-.*-(skyridge|aquapolis)-/, ["crystal"], null], // Alt: "Skyridge Holo Crobat #147" (the Crystal card; the number tells it apart)
    [/^ditto-[a-z]+-ex-delta-species/, [], null],            // handled in want(): Alt often leaves the second Pokemon off ("Reverse Holo Ditto #36")
    [/^dark-.*-japanese-rocket-/, ["dark"], null],           // Alt: "Team Rocket Japanese Raticate #20" (Dark Raticate)
    [/leaders-stadium/, ["leaders", "stadium"], /\b(gym|leaders stadium)\b/],   // Alt: "1998 Pokemon Gym Japanese Holo Erika's Clefable #036"
    [/topsun-green-back/, ["topsun", "green", "back"], /\b(topsun green|green backs?)\b/],   // Alt: "Original Series Japanese (Green Back) 2nd Print"
    [/terastal-festival/, ["festival"], /\bterastal fest/], // Alt: "Terastal Fest Ex Japanese"
    [/^steves-/, ["steves"], /\bstevens?\b/],              // Alt: "Steven's Beldum"
    [/japanese-base-expansion-pack/, ["base", "expansion", "pack"], /\b(expedition|base expansion pack)\b/],   // Alt: "Expedition Japanese 1st Edition"
    [/eevee-heroes/, ["eevee", "promo"], /\bheroes\b/],
    [/^steves-.*sv-black-star-promo/, ["sv"], null],          // Alt: "2025 Pokemon Black Star Promos Steven Rival Battle Deck Steven's Beldum #207"             // Alt: "Japanese Heroes Eeveelution Set Espeon Vmax"
    [/^giveaway-/, ["giveaway"], null],                      // Alt: "Legend Promo Pokemon Center Shopping Pikachu #079"
    [/hgss-campaign/, ["hgss", "campaign"], /\bheartgold and soulsilver\b/],   // Alt: "Legend Promos Heartgold and Soulsilver ... #008LP"
    [/texture-error/, ["error"], /\btexture\b/],           // Alt: "Ultra Rare Incorrect Texture N's Zoroark Ex #131"
    [/cracked-ice/, ["cracked", "ice"], null],
    [/tohoku-poke-center-grand-opening/, ["poke", "grand", "opening"], /\btohoku\b/],   // Alt: "Black and White Promo Tohoku Pokemon Center Pikachu #120"
    [/yokohama-reopening/, ["reopening"], /\byokohama\b/],   // Alt: "Pokemon Center Yokohama Yokohama's Pikachu #283SM"
    // 31 Dec 23:40 (owner: "the miners are now dead"): Alt names the English Scarlet & Violet 151 cards "2023 Pokemon Mew Clefairy #..." or "Scarlet and Violet Mew 151 ...".
    [/scarlet-violet-151|-mew-151-/, ["scarlet", "violet"], /\b(mew|151)\b/],
    [/mask-of-change/, ["mask", "change"], /\b(transformation mask|mask of change)\b/],   // Alt: "Transformation Mask Japanese Art Rare Holo Tatsugiri"               // Alt: "Ex Hidden Legends Holo Regirock Ex #98"
  ];
  const JP_ONLY = /\b(topsun|top sun|carddass|vending|quick starters?|coro ?coro|neo [1-4]|awakening legends|crossing the ruins|to a new world|darkness and to light|legend promos?)\b/;   // Alt leaves "Japanese" off these
  const want = (id, nm = "") => { const t = id.toLowerCase().split("-"); const nums = t.filter((x) => /^h?\d+$/.test(x)); const num = nums.length ? nums[nums.length - 1].replace(/^(h?)0*(\d)/, "$1$2") : undefined;
    let words = t.filter((x) => !/^h?\d+$/.test(x) && !OPT.has(x) && x.length > 1); const sets = [];
    for (const [re, drop, alt] of SETMAP) if (re.test(id)) { words = words.filter((w) => !drop.includes(w)); if (alt) sets.push(alt); }
    const vend = /vending-series-\d+$/.test(id);   // 12 Dec: "vending-series-3" is the series, not the card number
    const dit = id.match(/^ditto-([a-z]+)-ex-delta-species/); if (dit) words = words.filter((w) => w !== dit[1]);
    const ser = id.match(/pop-series-(\d+)/); if (ser) sets.push(new RegExp("\\bseries " + ser[1] + "\\b"));   // POP Series 7 is not Series 8
    return { num: vend ? undefined : num, words, sets, poke: t[0], first: /1st-edition/.test(id), shadowless: /shadowless/.test(id), unlimited: /unlimited/.test(id), norarity: /no-rarity/.test(id), japanese: /japanese|corocoro|-jp$|-jp-|tohoku|yokohama|promo-center|poke-center/.test(id) || /japanese/i.test(nm), holo: /holo/.test(id), reverse: /reverse/.test(id) }; };
  const ALIAS = { base: /\b(base|game|basic|expansion pack)\b/, set: /\b(set|game|basic|expansion pack)\b/, rocket: /\brocket/, team: /\b(team|rocket)/, sm: /\b(sm|sun)\b/, sv: /\b(sv|scarlet)\b/, swsh: /\b(swsh|sword)\b/, xy: /\bxy\b/, dp: /\b(dp|diamond)\b/, bw: /\b(bw|black)\b/, lv: /\blv|\blevel\b/, x: /\bx\b|\blvx\b/, vending: /\b(vending|quick starters?)\b/, pop: /\b(pop|organized play)\b/, corocoro: /coro ?coro/, topsun: /top ?sun/ };
  // 19 Dec 2026 (owner: "fix the fail cards"): the manager checked these by hand: Alt files the SAME card under its own wording
  // (e.g. "Black White Rare" for BWR, "Mew 151" for Scarlet & Violet 151). db/alt-names.json gives that exact Alt name; only a result
  // with exactly that name is accepted, so no other card can be saved in its place.
  const normA = (x) => (x || "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replace(/[^a-z0-9#]+/g, " ").trim();
  const sameAlt = (nm, c) => !!(c && c.alt && normA(nm) === normA(c.alt));
  const matches = (name, card, wn) => { const n = " " + name.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().replace(/['\u2019]/g, "").replace(/1st ed\.?(ition)?/g, "1st edition").replace(/holographic/g, "holo").replace(/([a-z])japanese\b/g, "$1 japanese").replace(/[^a-z0-9#]+/g, " ") + " ";
    if (wn.num && /#/.test(n) && !/#nonum\b/.test(n)) {   // 15:55: Alt writes "#NoNum" for cards it has no number for
 const m = wn.num.match(/^(h?)(\d+)$/); if (!new RegExp("#" + (/promo/.test(card.id) ? "[a-z]*" : "") + m[1] + "0*" + m[2] + "[a-z]*\\b").test(n)) return false; }
    for (const w of wn.words) { const re = ALIAS[w] || new RegExp("\\b" + w + "s?\\b"); if (!re.test(n)) return false; }
    for (const re of wn.sets || []) if (!re.test(n)) return false;
    if (wn.first !== /1st edition/.test(n) && !/vs-series/.test(card.id)) return false;   // 12 Dec: Japanese VS was only ever 1st Edition
    if (wn.shadowless !== /shadowless/.test(n)) return false;
    if (wn.japanese !== /japanese/.test(n) && !(wn.japanese && JP_ONLY.test(n))) return false;
    if (wn.norarity !== /no rarity/.test(n)) return false;
    if (wn.reverse !== /reverse/.test(n)) return false;
    if (wn.holo && !wn.reverse && !wn.japanese && !/holo/.test(n) && !/\b(sar|ar|ex|gx|v|vmax|vstar|gold star|lv x|shining|secret|full art|illustration|promo|promos|legend|theme deck)\b/.test(n)) return false;
    const id = card.id.toLowerCase();
    for (const w of ["italian", "german", "french", "spanish", "portuguese", "korean", "chinese", "dutch", "polish", "grey stamp", "gray stamp", "thin stamp", "error", "no symbol", "staff", "prerelease", "w stamp", "promo", "base set 2", "legendary collection", "poke ball", "master ball", "pokeball", "masterball", "1st edition r", "holo r "])
      if (n.includes(" " + w + " ") && !id.includes(w.replace(/ /g, "-")) && !(w === "promo" && /southern-islands|corocoro|vending|topsun|-sp-|get-challenge|center/.test(id))) return false;
    if (/ r #/.test(n) && !/-r-/.test(id) && !/vs-series/.test(id)) return false;
    if (/base-set-2/.test(id) && !/base set 2|base 2/.test(n)) return false;
    return true; };
  // 9 Dec 13:10 (owner: "a final fix"): the reading frame can break (the 12:49 shift waited 15+ min while Alt answered this same
  // machine in 30 s from another tab). So every wait starts with a BRAND-NEW frame, and the status shows what the frame really shows.
  let frame = null;
  const newFrame = () => { const old = document.getElementById("cvMachineFrame"); if (old) old.remove();
    frame = document.createElement("iframe"); frame.id = "cvMachineFrame"; frame.style.cssText = "position:fixed;left:0;top:0;width:1280px;height:900px;opacity:0.01;pointer-events:none;z-index:-1;"; document.body.append(frame); };
  newFrame();
  const sees = () => { try { const d = frame.contentDocument; return (d.location.pathname + " | " + (d.body ? d.body.innerText.replace(/\s+/g, " ").slice(0, 80) : "")); } catch (e) { return "frame unreadable: " + String(e).slice(0, 40); } };
  // 9 Dec 12:10 (owner: "fix everything"): a steady pace. Alt rests after bursts of searches, so searches are kept at least 20 s apart
  // (sales pages, which don't search, aren't slowed). Steady beats bursts: fewer rests, more cards an hour.
  M.gap = M.gap || 20000; let lastSearch = 0;
  const nudge = () => { try { const w = frame.contentWindow, d = frame.contentDocument; w.dispatchEvent(new w.Event("resize")); w.scrollBy(0, 1); w.scrollBy(0, -1);
      d.querySelectorAll("main, main *").forEach((e) => { if (e.scrollHeight > e.clientHeight + 300) { e.scrollTop += 1; e.scrollTop -= 1; e.dispatchEvent(new w.Event("scroll")); } }); } catch (e) {} };
  const load = async (url, test, max = 20000) => { if (/\/browse\?/.test(url)) { const w = lastSearch + M.gap - Date.now(); if (w > 0) await sleep(w); lastSearch = Date.now(); } let fresh = false; frame.onload = () => { fresh = true; }; frame.src = url; const t0 = Date.now(); await sleep(600);   // 9 Dec 00:58: wait for the NEW page's load event instead of a fixed 2.5 s
    // 20 Dec 03:40 (owner: "where you search there isn't an issue"): the real cause of "Alt showed: nothing". In a browser nobody is looking at,
    // Alt shows the result COUNT ("30 items") but never draws the result list until something happens on the page; tested by hand: the list
    // stayed empty for 7 s, and one resize + scroll nudge drew it within 3 s. So every half second the Miner nudges the page while it waits.
    while (Date.now() - t0 < max) { try { if (fresh && test(frame.contentDocument)) return true; } catch (e) {} if (fresh) nudge(); await sleep(500); } return false; };
  // Alt's SOLD listings search (soldListings=true): each result links to /itm/<id>/sold, the card's sales-history page (owner's test, 8 Dec 20:05)
  // 9 Dec 07:45: read each result from its LINK, not its picture. In a tab nobody is looking at, Alt never draws the pictures,
  // so night shifts saw "nothing" for cards that are on Alt (Raikou Neo Revelation and more).
  const hitsOf = (doc) => { const hits = new Map(); for (const img of doc.querySelectorAll("a[href*='/itm/'][href$='/sold']")) { const href = img.getAttribute("href");
      const fk = Object.keys(img).find((k) => k.startsWith("__reactFiber")); let f = fk && img[fk], nm = "";
      // 31 Dec 2026: Alt changed its search results (~29 Dec). The hit's "name" is now the SELLER'S listing title (e.g. "1999 POKEMON GAME
      // 1ST EDITION-SHADOWLESS #8 MACHAMP-HOLO PSA 7"), so no card matched and every shift failed. Alt's own card name is now built from
      // the result's attributes: yearBrand + variety + subjectCardNumber ("1999 Pokemon Base Set" "Shadowless 1st Edition Holo" "Machamp #8").
      for (let i = 0; f && i < 25 && !nm; i++, f = f.return) { const a = (f.memoizedProps || {}).attributes; if (a && typeof a === "object" && typeof a.yearBrand === "string" && typeof a.subjectCardNumber === "string" && /#/.test(a.subjectCardNumber)) nm = [a.yearBrand, a.variety, a.subjectCardNumber].filter(Boolean).join(" ").replace(/\s+/g, " ").trim(); }
      f = fk && img[fk];
      for (let i = 0; f && i < 25 && !nm; i++, f = f.return) { const p = f.memoizedProps || {}; for (const v of Object.values(p)) { if (v && typeof v === "object" && typeof v.name === "string" && (/#/.test(v.name) || /^(19|20)\d\d /.test(v.name))) { nm = v.name; break; } } }
      if (!hits.has(href) || (!hits.get(href)[1] && nm)) hits.set(href, ["https://alt.xyz" + href, nm || ""]); } return [...hits.values()]; };
  const read = (doc) => { const out = new Map(), pop = new Map();
    walk(doc, (o) => { if (o.__typename === "MarketTransaction" && o.id) { out.set(o.id, o); return true; } if (o.__typename === "CardPop") { pop.set(o.gradingCompany + "|" + o.gradeNumber, o.count); return true; } return false; });
    const cut = new Date(Date.now() - 365 * 864e5).toISOString().slice(0, 10);
    const top = (co) => co === "CGC" ? "CGC Pristine 10" : co === "BGS" ? "BGS Black Label 10" : co + " 10.5";
    const name = (co, n) => isNaN(n) ? co : n === 10.5 ? top(co) : n === 0 ? co + " Authentic" : co + " " + n;
    const g = (t) => { const a = t.attributes || {}; return name(a.gradingCompany || "Raw", parseFloat(a.gradeNumber)); };
    const H = { "eBay": "E", "Goldin Auctions": "G", "Heritage Auctions": "H", "Alt": "A", "CardHobby": "C" }, T = { AUCTION: "a", BEST_OFFER: "b", BUY_NOW: "n", FIXED_PRICE: "f" };
    const per = {}, grp = {};
    [...out.values()].filter((t) => !t.consolidatedSkippedReason && !t.subjectToChange && !/^Raw/.test(g(t)) && +t.price > 0)
      .sort((a, b) => (a.date < b.date ? 1 : a.date > b.date ? -1 : 0)).filter((t) => (per[g(t)] = (per[g(t)] || 0) + 1) <= 16)
      .forEach((t) => (grp[g(t)] = grp[g(t)] || []).push(t.date.slice(2).replace(/-/g, "") + ":" + Math.round(+t.price) + (H[t.auctionHouse] || (/PWCC|Fanatics/i.test(t.auctionHouse) ? "P" : "A")) + (T[t.auctionType] || "a")));
    const pp = [...pop].filter(([k, n]) => n > 0).map(([k, n]) => { const [co, gn] = k.split("|"); return name(co, parseFloat(gn)) + ":" + n; });
    return { title: doc.title.replace(/ \| Alt$/, ""), sales: out.size, rows: Object.entries(grp).map(([k, v]) => k + "=" + v.join(",")).concat(pp.length ? ["POP=" + pp.join(",")] : []).join(";") }; };
  M._match = (name, id, n) => matches(name, { id }, want(id, n || ""));   // for testing
  M.status = () => (M.waitUntil > Date.now() ? "WAITING FOR ALT (" + Math.ceil((M.waitUntil - Date.now()) / 60000) + " min, normal: Alt is resting; do NOT restart; frame showed: " + (M.saw || "?") + ") | " : "") + (M.running ? "RUNNING" : "STOPPED") + " | done " + M.done.length + " | failed " + M.fail.length + " | left " + M.queue.length + (M.now ? " | now " + M.now : "") + (M.fail.length ? " | last fail: " + M.fail[M.fail.length - 1].id + " (" + M.fail[M.fail.length - 1].why + ")" : "");
  M.stop = () => { M.queue = []; return M.status(); };
  M.retake = () => { M.done.unshift(...(M.last || [])); M.last = []; return M.status(); };   // 9 Dec: a batch that didn't save can be taken again
  M.take = async (n = 10) => { const part = M.done.splice(0, n), json = JSON.stringify(part); M.last = part;
    const gz = await new Response(new Blob([json]).stream().pipeThrough(new CompressionStream("gzip"))).arrayBuffer();
    let b = ""; const u = new Uint8Array(gz); for (let i = 0; i < u.length; i += 0x8000) b += String.fromCharCode.apply(null, u.subarray(i, i + 0x8000));
    return { cards: part.length, text: btoa(b) }; };
  M.start = (cards) => { M.queue.push(...cards); if (M.running) return M.status(); M.running = true; const gen = M.gen = (M.gen || 0) + 1;   // 12:20: only ONE reading loop ever runs (a second loop would double the searches)
    (async () => { while (M.queue.length && M.gen === gen) { const c = M.queue.shift(), wn = want(c.id, c.n || ""); M.now = c.id;
        try {   // 8 Dec 20:35: try up to 3 matching sold listings (and a second search wording) and keep the fullest read; a thin read is never saved
          const sales = (r) => (r.rows.match(/\d{6}:/g) || []).length;
          const readUrl = async (url) => { const ok = await load(url, (d) => { let n = 0; walk(d, (o) => (o.__typename === "MarketTransaction" ? (n++, true) : false)); return n > 0; });
            let last = -1, same = 0; for (let k = 0; k < 20 && same < 3; k++) { await sleep(1500); let n = 0; walk(frame.contentDocument, (o) => (o.__typename === "MarketTransaction" || o.__typename === "CardPop" ? (n++, true) : false)); same = n === last ? same + 1 : 0; last = n; }
            return ok ? read(frame.contentDocument) : null; };
          let cands = [], seen = [];   // 9 Dec 01:05: on a no-match, log the names Alt showed, so the matching can be fixed
          let url = "", qs = [];   // 13:58: declared here so the junk-results retry can reach it (it threw "url is not defined")
          // 14:40 (found by the manager, owner's 14:08 shift): Alt returns NOTHING for some long official names (e.g. "1999 Pokemon Japanese
          // Neo Genesis Heracross 214 Holo") while "heracross 214 japanese" finds it at once. An empty result is a bad wording, not Alt
          // resting: go straight to the next wording, and try a SHORT one (the card's own words + number) second.
          const short = [...wn.words, wn.num || "", wn.japanese ? "japanese" : ""].join(" ").replace(/\s+/g, " ").trim();
          // 16:05 (owner: "fix the terms the Miners search with"): Alt files sets under its own names, so the FIRST search is just the
          // Pokemon's name + number (+ "japanese"), e.g. "arcanine 17 japanese": the 17-card check found every card this way. The matcher
          // still checks the set, edition and holo on the result, so the short search can't save a wrong card.
          const pokeOf = (nm) => { const [pre, post = ""] = nm.split("#"); const after = post.replace(/^\S+/, "").replace(/[,(].*$/, "").replace(/\b(holo|reverse|1st|edition|unlimited|sar|ar|alt|art|full|secret|rare)\b.*$/i, "").trim();
            let w = ((/^\d{4} /.test(nm) && !/promos?\s*$/i.test(pre.trim())) || !after ? pre.replace(/(\s+(holo|reverse|1st|edition|unlimited))+\s*$/i, "") : after).replace(/\(.*?\)/g, " ").replace(/[^A-Za-z0-9' .-]/g, " ").trim().split(/\s+/);
            const tail = []; if (/^(ex|v|gx|vmax|vstar|lv\.?x?|star)$/i.test(w[w.length - 1] || "")) tail.unshift(w.pop());
            const name = [w.pop()]; if (w.length && (/(dark|light|shining|crystal|mega|alolan|galarian|hisuian|paldean|radiant|team|rocket's|'s)$/i.test(w[w.length - 1]))) name.unshift(w.pop());
            return [...name, ...tail].join(" "); };
          // 19 Dec 23:20 (owner: "deeper analysis"): for names like "Raichu Lv X #26", "Gyarados G #28", "Staraptor Fb Lv X #81" or "Mime Jr. #016"
          // pokeOf picked the last word ("X", "G", "Fb", "Jr.") and the Miner searched "X 26 japanese": Alt answered junk, the Miner took it for
          // "Alt resting" and the card failed with "Alt showed: nothing". Such a word is replaced by the Pokemon's name from the card's id.
          const idName = () => { const t = c.id.split("-"); const two = /^(dark|light|shining|crystal|team|mime|porygon|ho|mr|black|white|lt|misty|grey|double|jet|burned|beginning|professor|tropical|entei|rayquaza|celebi|raging|bianca|kagemaru)$/; return (two.test(t[0]) && t[1] ? t[0] + " " + t[1] : t[0]); };
          const pk = (() => { const p = pokeOf(c.n || ""); const w0 = p.split(" ")[0] || ""; return (!w0 || w0.length < 3 || /^(lv\.?x?|fb|jr\.?|prime|foil|legend|door|tower|sparkle|pearl|energy|promo|wind|unleashed|elm|star|ex|gx|vmax|vstar)$/i.test(w0) || /^\d+$/.test(w0)) ? idName() : p; })();
          const named = c.n && c.n.includes("#") ? [pk, wn.num || "", wn.japanese ? "japanese" : ""].join(" ").replace(/\s+/g, " ").trim() : "";
          if (c.url && /alt\.xyz\/itm\/.+\/(sold|external)$/.test(c.url)) cands.push([c.url, ""]);
          else for (const q of (qs = [named, short, c.alt, c.n || c.q, c.q].filter((x, k, a) => x && a.indexOf(x) === k))) {
            {   // 9 Dec 02:05: Alt sometimes drops a query with "#" in it, or is slow to answer: search without "#", and try a slow search once more
              url = "/browse?query=" + encodeURIComponent(q.replace(/#/g, " ").replace(/\s+/g, " ").trim()) + "&soldListings=true&sortBy=newest_first";
              if (!(await load(url, (d) => hitsOf(d).length > 0, 25000))) { seen = []; if (q === qs[0]) break; continue; } }   // 19 Dec 13:18 (owner): a blank answer to the FIRST (short) wording means Alt is resting: stop searching, wait once below, instead of firing 3 more searches at it   // 10:40: 1, then 2, then 3 minutes (owner checked: the results do come back)   // 9 Dec 10:40: Alt stops answering searches for a minute or two after ~25 quick ones; an empty page means wait, not "no match"
            for (let z = 0; z < 5; z++) { nudge(); await sleep(500); }   // let every result's name arrive before matching (20 Dec: nudging, so a page nobody looks at draws the whole list)
            let allHits = hitsOf(frame.contentDocument);
            // 10:55: a resting Alt can also show OTHER results (football cards, the last search's card): none share a word with this card, so wait and search again
            // 14:05 (owner: "once a card isn't found, the machine haywires"): a card Alt simply doesn't have was taken for "Alt resting"
            // and waited 6 minutes. Now only results with NO Pokemon card at all (football cards, a blank list) count as resting;
            // Pokemon results without this card are a real no-match: log what Alt showed and move on.
            const junk = (h) => h.length && h.filter(([, nm]) => /pok[eé]mon/i.test(nm || "")).length * 2 < h.length;   // 17:15: Alt's "resting" list is mostly sports cards with a stray Pokemon card or two
            for (const w of [60000, 120000]) { if (!junk(allHits)) break; M.blocked = (M.blocked || 0) + 1; M.saw = sees(); M.waitUntil = Date.now() + w; await sleep(w); M.waitUntil = 0; newFrame(); await load(url, (d) => hitsOf(d).length > 0, 25000); await sleep(2500); allHits = hitsOf(frame.contentDocument); } seen = allHits.map(([, nm]) => nm).filter(Boolean).slice(0, 3); cands = allHits.filter(([, nm]) => (matches(nm || "", c, wn) || sameAlt(nm, c))).slice(0, 3); await sleep(1000);
            if (cands.length) break; }
          // 15:45: if EVERY wording came back empty, Alt itself was blank (the 14:41 shift failed 16 cards that were found this morning
          // with "Alt showed: nothing"). Wait one minute with a fresh frame and try the short wording once more before calling it a miss.
          if (!cands.length && !seen.length && !c.url) { M.blocked = (M.blocked || 0) + 1; M.saw = sees(); M.waitUntil = Date.now() + 60000; await sleep(60000); M.waitUntil = 0; newFrame();
            url = "/browse?query=" + encodeURIComponent(short) + "&soldListings=true&sortBy=newest_first";
            if (await load(url, (d) => hitsOf(d).length > 0, 15000)) { await sleep(2500); const h2 = hitsOf(frame.contentDocument); seen = h2.map(([, nm]) => nm).filter(Boolean).slice(0, 3); cands = h2.filter(([, nm]) => (matches(nm || "", c, wn) || sameAlt(nm, c))).slice(0, 3); } }
          if (!cands.length) {   // 14:05 (owner): no retries at the end of the line; every miss goes on the fail list and the manager works that list once all cards are done
            // 19 Dec 13:18 (owner): the end-of-queue second go for blank answers (added 04:50) doubled the searches while Alt was pushing back; removed.
            M.fail.push({ id: c.id, why: "no exact match in Alt search; Alt showed: " + (seen.join(" / ") || "nothing") }); await sleep(6000); continue; }
          let best = null, bestUrl = "", bestName = "";
          for (const [url, nm] of cands) { const r = await readUrl(url); if (r && (!best || sales(r) > sales(best))) { best = r; bestUrl = url; bestName = nm; } if (best && sales(best) >= 5) break; await sleep(6000); }
          if (best && bestName) best.title = bestName;   // the frame keeps Alt's default title; the matched search name is the card's name
          if (!best || !best.rows) M.fail.push({ id: c.id, why: "no sales on " + (bestUrl || cands[0][0]) });
          else if (bestName && !matches(best.title, c, wn) && !sameAlt(best.title, c)) M.fail.push({ id: c.id, why: "page title does not match: " + best.title });
          else if (sales(best) < 1) M.fail.push({ id: c.id, why: "no sales in the last 12 months on " + bestUrl });   // 16:32 (owner): every completed sale is saved, even 1 to 4 (the old 5-sale minimum is gone)
          else M.done.push({ id: c.id, url: bestUrl, title: best.title, rows: best.rows });
        } catch (e) { M.fail.push({ id: c.id, why: String(e).slice(0, 80) }); }
        await sleep(2000); }
      M.running = false; M.now = ""; })();
    return M.status(); };
  return "machine ready: " + M.status();
})();
