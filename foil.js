/* Holo for every slab, the same way the app identifies it for its own slabs (shared with case.html's rules):
   1. the label names the foil (Spectratech, Disco, Cosmos, Reverse...), else
   2. the set's era tells the holo-rare foil (Base/Jungle/Fossil classic, Base Set 2 through Call of Legends incl. Neo cosmos, ...), and
   3. full art cards are foil all over; then the card is found in the photo and the art window placed by its layout.
   Hand-set foil always wins; this only fills in what's missing.
   CVAutoFoil(labelText, grader) -> { front: { mode (1 art, 2 reverse, 3 whole), pattern (key), patternIndex, strength, card, rect, layout, auto } } | null
   CVFitFoil(foil, img)          -> finds the card's border in the photo and re-places card + art window (true if it moved) */
(function () {
const PATTERN_KEYS = ["classic", "cosmos", "cracked_ice", "rainbow_sheen", "galaxy", "reverse_sheen", "fireworks", "crosshatch", "etched", "rainbow_rare", "gold", "swirl", "sparkle", "disco", "spectratech", "confetti", "tinsel", "sheen", "water_web", "line", "mirage"];
const PATTERNS = PATTERN_KEYS.map((key) => ({ key }));
const CARD = { PSA: [0.10, 0.245, 0.90, 0.95], CGC: [0.121, 0.292, 0.895, 0.937], BGS: [0.10, 0.27, 0.90, 0.94], TAG: [0.10, 0.25, 0.90, 0.95] };
const LAYOUTS = {
  wotc:           [0.10, 0.12, 0.89, 0.515],
  wotc_trainer:   [0.08, 0.235, 0.92, 0.55],
  modern:         [0.075, 0.105, 0.925, 0.50],
  modern_trainer: [0.075, 0.16, 0.925, 0.47],
};
function artWindow(c, layout) {
  const L = LAYOUTS[layout] || LAYOUTS.wotc, w = c[2]-c[0], h = c[3]-c[1];
  return [c[0]+w*L[0], c[1]+h*L[1], c[0]+w*L[2], c[1]+h*L[3]].map((v) => +v.toFixed(4));
}
function detectCard(img) {
  const W = 180, H = Math.round(180 * img.height / img.width), c = document.createElement("canvas"); c.width = W; c.height = H;
  const g = c.getContext("2d", { willReadFrequently: true }); g.drawImage(img, 0, 0, W, H);
  const d = g.getImageData(0, 0, W, H).data;
  const tryMask = (test) => {
    const rows = new Array(H).fill(0), cols = new Array(W).fill(0);
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = (y * W + x) * 4; if (test(d[i], d[i+1], d[i+2])) { rows[y]++; cols[x]++; } }
    const ys = rows.map((v, i) => v > W * 0.35 ? i : -1).filter((i) => i >= 0), xs = cols.map((v, i) => v > H * 0.25 ? i : -1).filter((i) => i >= 0);
    if (ys.length < 3 || xs.length < 3) return null;
    const box = [xs[0] / W, ys[0] / H, (xs[xs.length-1] + 1) / W, (ys[ys.length-1] + 1) / H];
    const aspect = ((box[2]-box[0]) * img.width) / ((box[3]-box[1]) * img.height);
    return aspect > 0.62 && aspect < 0.82 && (box[3]-box[1]) > 0.45 ? box.map((v) => +v.toFixed(4)) : null;
  };
  return tryMask((r, g2, b) => r > 170 && g2 > 135 && b < 130 && r - b > 70)
      || tryMask((r, g2, b) => Math.abs(r - g2) < 14 && Math.abs(g2 - b) < 18 && r > 150 && r < 225);
}
function fullArtFromLabel(lines) {
  const t = (Array.isArray(lines) ? lines.join(" ") : String(lines || "")).toLowerCase();
  return /full\s*art|\bfa\b|special illustration|illustration rare|\bsir\b|alt(ernate)?\s*art|secret|rainbow|gold|hyper rare|ultra rare|super rare|\bsr\b|\bur\b/.test(t);
}
function foilFromLabel(lines) {
  const t = (Array.isArray(lines) ? lines.join(" ") : String(lines || "")).toLowerCase();
  const key = (k) => PATTERNS.findIndex((p) => p.key === k);
  if (/spectra\s*tech/.test(t)) return { pattern: key("spectratech"), mode: 1 };
  if (/disco/.test(t)) return { pattern: key("disco"), mode: 1 };
  if (/cosmos/.test(t)) return { pattern: key("cosmos"), mode: 1 };
  if (/cracked\s*ice/.test(t)) return { pattern: key("cracked_ice"), mode: 1 };
  if (/galaxy|starlight/.test(t)) return { pattern: key("galaxy"), mode: 1 };
  if (/fireworks/.test(t)) return { pattern: key("fireworks"), mode: 1 };
  if (/swirl/.test(t)) return { pattern: key("swirl"), mode: 1 };
  if (/rainbow\s*rare|rainbow/.test(t)) return { pattern: key("rainbow_rare"), mode: 3 };
  if (/reverse\s*(holo|foil)/.test(t)) return { pattern: key("reverse_sheen"), mode: 2 };
  return null;
}
function foilFromSet(lines) {
  const t = (Array.isArray(lines) ? lines.join(" ") : String(lines || "")).toLowerCase();
  const key = (k) => PATTERNS.findIndex((p) => p.key === k);
  if (!/holo|foil/.test(t) && !/\b(star|rare)\b/.test(t)) { /* label may omit "holo" on holo rares */ }
  // one standard holo-rare foil per era (Bulbapedia "Holofoil", collector guides)
  const ERA = [
    [/(?=.*\bshining\b)(?=.*\bneo\b)/, "sparkle"],   // Neo Shining Pokemon: reflective foil on the Pokemon itself (database rule)
    [/(?=.*(japanese|\bjp\b|\bjpn\b|pocket monsters|no rarity|vending|rocket gang|expansion pack))(?=.*(base set|jungle|fossil|vending|rocket gang|expansion pack|pocket monsters))/, "cosmos"],   // Japanese cards used the cosmos foil from their first set (database rule)
    [/base set 2|base 2|\bneo\b|team rocket|gym heroes|gym challenge|legendary collection|expedition|aquapolis|skyridge|southern islands|\bex\b|ruby|sapphire|firered|leafgreen|deoxys|emerald|unseen forces|delta species|legend maker|holon phantoms|crystal guardians|dragon frontiers|power keepers|diamond|pearl|mysterious treasures|secret wonders|great encounters|majestic dawn|legends awakened|stormfront|platinum|rising rivals|supreme victors|arceus|heartgold|soulsilver|unleashed|undaunted|triumphant|call of legends/, "cosmos"],
    [/base set|jungle|fossil/, "classic"],
    [/black (&|and) white|emerging powers|noble victories|next destinies|dark explorers|dragons exalted|boundaries crossed|plasma storm|plasma freeze|plasma blast|legendary treasures/, "tinsel"],
    [/\bxy\b|flashfire|furious fists|phantom forces|primal clash|roaring skies|ancient origins|breakthrough|breakpoint|fates collide|steam siege|evolutions|generations/, "sheen"],
    [/sun (&|and) moon|guardians rising|burning shadows|shining legends|crimson invasion|ultra prism|forbidden light|celestial storm|dragon majesty|lost thunder|team up|unbroken bonds|unified minds|hidden fates|cosmic eclipse/, "water_web"],
    [/sword (&|and) shield|rebel clash|darkness ablaze|champion.s path|vivid voltage|shining fates|battle styles|chilling reign|evolving skies|celebrations|fusion strike|brilliant stars|astral radiance|pok.mon go|lost origin|silver tempest|crown zenith/, "line"],
    [/scarlet (&|and) violet|paldea|obsidian flames|\b151\b|paradox rift|paldean fates|temporal forces|twilight masquerade|shrouded fable|stellar crown|surging sparks|prismatic evolutions|journey together|destined rivals|black bolt|white flare|mega evolution/, "mirage"],
  ];
  for (const [re, k] of ERA) if (re.test(t)) return { pattern: key(k), mode: 1 };
  if (/legendary collection/.test(t) && /reverse/.test(t)) return { pattern: key("fireworks"), mode: 2 };
  return null;
}

const isHolo = (t) => /holo|foil|spectra\s*tech|disco|cosmos|cracked\s*ice|galaxy|starlight|shining|crystal|gold star|\bstar\b|prism|full\s*art|illustration rare|\bsir\b|alt(ernate)?\s*art|secret|rainbow|hyper rare|\b(v|vmax|vstar|gx)\b|\bex\b.*\b20(1|2)\d\b|\b20(1|2)\d\b.*\bex\b/.test(t);
function layoutOf(t) {
  const y = +((t.match(/\b(19|20)\d\d\b/) || [])[0] || 0), trainer = /trainer|supporter|stadium|\bitem\b|energy/.test(t) && !/holo.*(trainer)/.test("");
  const wotc = (y && y <= 2003) || /pokemon game|base set|jungle|fossil|rocket|gym (heroes|challenge)|\bneo\b|legendary collection|expedition|aquapolis|skyridge/.test(t);
  return (wotc ? "wotc" : "modern") + (trainer ? "_trainer" : "");
}
window.CVAutoFoil = function (label, grader) {
  const raw = String(label || ""), t = raw.toLowerCase().replace(/pok[eé]mon/g, "pokemon");
  if (/non[\s-]?holo/.test(t) || !isHolo(t)) return null;
  // PSA prints Base Set as "POKEMON GAME" and Team Rocket as "POKEMON ROCKET"
  const yr = +((t.match(/\b(19|20)\d\d\b/) || [])[0] || 0);
  let t2 = t.replace(/\bpokemon game\b/, "pokemon base set").replace(/\bpokemon rocket\b/, "team rocket").replace(/\brev\.?\s*(foil|holo)\b/g, "reverse $1");
  if (yr >= 2010) t2 = t2.replace(/\bex\b/g, "ex-card");   // modern "ex" cards aren't the 2003-07 EX-era sets
  const NICE = { water_web: "Water web (wavy ripples)", cosmos: "Cosmos (circles and dots)", classic: "Classic starlight", etched: "Etched ridges", rainbow_sheen: "Rainbow sheen", reverse_sheen: "Reverse sheen", sparkle: "Sparkle", swirl: "Swirl", tinsel: "Tinsel", sheen: "Sheen bands", line: "Vertical lines", mirage: "Mirage" };
  const mk = (pattern, mode, why) => { const key = PATTERN_KEYS[PATTERN_KEYS.indexOf(pattern)] || pattern, card = (CARD[String(grader || "").toUpperCase()] || CARD.PSA).slice(), layout = layoutOf(t2); return { front: { mode, pattern: key, patternIndex: PATTERN_KEYS.indexOf(key), strength: 1, card, rect: artWindow(card, layout), layout, auto: true, why: (NICE[pattern] || pattern) + ". " + why } }; };
  // Gold Star rule (researched 7 Dec 2026): Gold Star cards are Ultra Rares of the EX era and carry COSMOS foil (circles, dots and the
  // occasional swirl) on the art, like the rest of their set (Collexy holofoil database; Bulbapedia: cosmos is the foil from Base Set 2 to
  // Call of Legends; Goldin lot notes on EX Deoxys Rayquaza Gold Star mention the swirls in its cosmos foil).
  // The one exception is EX Dragon Frontiers: its Gold Stars (Charizard, Mew) got plain refractor foil on the Pokemon itself.
  if (/\bgold star\b/.test(t2)) {
    if (/dragon frontier/.test(t2)) return mk("rainbow_sheen", 1, "Rule: Gold Star in EX Dragon Frontiers, the one set whose Gold Stars have plain smooth foil on the Pokemon instead of cosmos (Collexy, Bulbapedia).");
    return mk("cosmos", 1, "Rule: the label says GOLD STAR; EX-era Gold Stars carry cosmos foil (circles, dots and a few swirls) like their set (Collexy foil database, Bulbapedia, Goldin lot notes).");
  }
  const named = foilFromLabel(t2), rule = named || foilFromSet(t2);
  let mode = rule ? rule.mode : 1;
  if (mode !== 2 && (fullArtFromLabel(t2) || /\b(v|vmax|vstar|gx)\b/.test(t2))) mode = 3;
  const eraCosmos = !named && !rule && yr >= 1996 && yr <= 2011;   // no set rule, but every set from Base Set 2 to Call of Legends (2011) used cosmos foil (Bulbapedia)
  const key = named ? PATTERN_KEYS[named.pattern] : mode === 3 ? "etched" : rule ? PATTERN_KEYS[rule.pattern] : eraCosmos ? "cosmos" : "rainbow_sheen";
  const card = (CARD[String(grader || "").toUpperCase()] || CARD.PSA).slice(), layout = layoutOf(t2);
  const why = (NICE[key] || key) + ". " + (named ? "Rule: this card's label names its own foil." : mode === 3 ? "Rule: full art, V, VMAX, VSTAR and GX cards use etched ridges across the whole card." : rule ? "Rule: the set (" + (yr || "year not on label") + " era) uses this foil." : eraCosmos ? "Rule: no rule for this exact set, but every set from 2000 to 2011 used cosmos foil (Bulbapedia), and this card is from " + yr + "." : "No rule matched this set, so the plain rainbow sheen is used.");
  return { front: { mode, pattern: key, patternIndex: PATTERN_KEYS.indexOf(key), strength: 1, card, rect: artWindow(card, layout), layout, auto: true, why } };
};
window.CVFitFoil = function (foil, img) {
  const f = foil && foil.front; if (!f || !f.auto || f.fitted || !img) return false;
  f.fitted = true; let c = null; try { c = detectCard(img); } catch (e) {}
  if (!c) return false;
  f.card = c; f.rect = artWindow(c, f.layout); return true;
};
window.CVPatternKeys = PATTERN_KEYS;
/* The order for every slab (owner's rule, 3 Dec 2026):
   1. identify the exact card (its cert, else the words on its label, matched against the comps database);
   2. use the holo foil recorded for that exact card in the database (looked up on the internet by the Holo finder);
   3. if the card isn't in the database yet, look its holo up on the internet now (scan service /foil);
   4. only then fall back to the set's era. The card is then found in the photo and the foil placed on it. */
const FOIL_HINTS = { classic: "English WotC holo rare foil from Base Set, Jungle and Fossil (1999): Starlight: soft four-point starbursts of different sizes scattered over the art", cosmos: "circles and dots of many sizes like planets and bubbles", cracked_ice: "angular shard-like facets, like shattered ice", rainbow_sheen: "smooth rainbow wash with no texture", galaxy: "a dense field of tiny pin-prick stars", reverse_sheen: "reverse holo: foil on the card body, not the art", fireworks: "starbursts radiating from points", crosshatch: "fine grid of crossing diagonal lines", etched: "fingerprint-like etched ridges over the whole card (modern ultra rares, full arts)", rainbow_rare: "pastel rainbow over the whole card with etched texture", gold: "gold metallic card with etched texture", swirl: "rings or arcs swirling out from one point (1st edition Base Set swirl)", sparkle: "sheen with bright star sparkles (shiny cards)", disco: "mosaic of small round dots (Disco holo test prints)", spectratech: "hammered-metal texture with one broad rainbow (UV Coated Spectratech test prints)", confetti: "confetti specks and small flower sparkles (not the Neo default: Neo holo rares use cosmos)", tinsel: "fine horizontal stripes (Black & White era)", sheen: "smooth diagonal bands (XY era)", water_web: "wavy rippling lines (Sun & Moon era)", line: "dense vertical lines (Sword & Shield era)", mirage: "smooth horizontal shimmer (Scarlet & Violet era)" };
const AREA = { art: 1, reverse: 2, whole: 3 };
let dbIdx = null;
const norm = (t) => " " + String(t || "").toUpperCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[^A-Z0-9#/.]+/g, " ").replace(/\s+/g, " ").trim() + " ";
const hasW = (t, w) => { const q = norm(w).trim(); if (!q) return false; if (t.includes(" " + q + " ")) return true; const pw = q.split(" ").filter((x) => x !== "OF" && x !== "THE" && x !== "AND"); if (pw.length < 2) return false; const tw = t.replace(/\//g, " ").trim().split(" "); return pw.every((x) => tw.indexOf(x) >= 0); };
async function dbCard(label, cert) {
  if (!dbIdx) dbIdx = (window.__cvIdxP = window.__cvIdxP || fetch("db/index.json?t=" + Math.floor(Date.now() / 300000)).then((r) => r.json())).catch(() => ({ cards: [] }));   /* 16 Dec: shares the page's one read of the card list */
  const idx = await dbIdx, c0 = String(cert || "").replace(/\D/g, "");
  if (c0) { const byCert = (idx.cards || []).find((c) => Object.keys(c.c || {}).some((k) => String(k).replace(/\D/g, "") === c0)); if (byCert) return byCert; }
  const t = norm(label); let hit = null, sc = -1;
  for (const c of idx.cards || []) if (c.m && c.m.length && c.m.every((w) => hasW(t, w)) && !(c.x || []).some((w) => hasW(t, w))) { const v = c.m.join("").length; if (v > sc) { sc = v; hit = c; } }
  return hit;
}
function setFoil(f, key, area, how) {
  if (PATTERN_KEYS.indexOf(key) < 0) return false;
  const mode = AREA[area] || f.mode || 1, changed = key !== f.pattern || mode !== f.mode;
  f.pattern = key; f.patternIndex = PATTERN_KEYS.indexOf(key); f.mode = mode; f.resolved = how;
  if (f.card) f.rect = artWindow(f.card, f.layout);
  return changed;
}
window.CVResolveFoil = async function (foil, opts) {
  const f = foil && foil.front; if (!f || !f.auto) return false;
  // 13 Dec 2026 16:35 (owner: his "UV Coated Spectratech Foil" test print showed cosmos holo): when the label itself names the foil,
  // the label wins over the database and the internet, and a slab that was given another foil before is put right.
  let named = foilFromLabel((opts && opts.label) || "");
  // 17 Dec 2026 (check 204, Dragon Frontiers Milotic "Reverse Foil"): "Reverse Holo/Foil" on a label only says WHERE the foil is, not
  // which foil; when the exact card is in the database with its own foil (EX Dragon Frontiers reverses put a plain sheen on the art), the database wins.
  if (named && PATTERN_KEYS[named.pattern] === "reverse_sheen") { try { const c0 = await dbCard((opts || {}).label, (opts || {}).cert); if (c0 && c0.f && c0.f.p) named = null; } catch (e) {} }
  if (named && PATTERN_KEYS[named.pattern]) { const key = PATTERN_KEYS[named.pattern], ch = key !== f.pattern || (named.mode || 1) !== f.mode; f.pattern = key; f.patternIndex = named.pattern; f.mode = named.mode || 1; f.resolved = "label"; if (f.card) f.rect = artWindow(f.card, f.layout); return ch; }
  if (f.resolved === "db") return false;
  const o = opts || {}, once = (window.__cvFoilAsked = window.__cvFoilAsked || new Set()), k = o.key || o.label;
  if (once.has(k)) return false; once.add(k);
  if (f.resolved) {   // 9 Dec 17:30 (owner's Dark Gyarados): a slab whose foil came from the web or the era rule takes the database's foil once the database has one
    try { const c = await dbCard(o.label, o.cert); if (c && c.f && c.f.p) { if (c.f.a === "none") { f.mode = 0; f.resolved = "db"; return true; } return setFoil(f, c.f.p, c.f.a, "db") || true; } } catch (e) {}
    return false; }
  try {   // 1 + 2: the exact card's foil from the database
    const c = await dbCard(o.label, o.cert);
    if (c && c.f && c.f.p) { if (c.f.a === "none") { f.mode = 0; f.resolved = "db"; return true; } return setFoil(f, c.f.p, c.f.a, "db") || true; }
  } catch (e) {}
  try {   // 3: not in the database yet: look this card's holo up on the internet now
    const body = { label: String(o.label || "").slice(0, 300), key: o.key || "", keys: PATTERN_KEYS.map((x) => x + ": " + (FOIL_HINTS[x] || "")) };
    const img = o.img, r = f.rect;
    if (img && r) { try { const W = img.naturalWidth || img.width, H = img.naturalHeight || img.height, rw = (r[2] - r[0]) * W, rh = (r[3] - r[1]) * H;
      if (rw > 30 && rh > 30) { const cw = Math.min(700, Math.round(rw)), ch = Math.round(cw * rh / rw), cv = document.createElement("canvas"); cv.width = cw; cv.height = ch; cv.getContext("2d").drawImage(img, r[0] * W, r[1] * H, rw, rh, 0, 0, cw, ch); body.img = cv.toDataURL("image/jpeg", 0.85); } } catch (e) {} }
    const res = await (await fetch("https://codevault-scans.generalfeelinggroup.workers.dev/foil", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(body) })).json();
    const key = res && String(res.foil || "").split(":")[0].trim();
    if (res && res.confidence !== "low") {
      if (res.area === "none") { f.mode = 0; f.resolved = "web"; f.source = res.source || ""; return true; }
      if (key) { const ch = setFoil(f, key, res.area, "web"); f.source = res.source || ""; return ch || true; }
    }
  } catch (e) {}
  return false;   // 4: keep the era rule
};
})();
