// Code Vault scan inbox: a Cloudflare Worker (free plan).
// /scan   the app records a scan (card, grade, cert)
// /queue  removed 11 Dec 2026 (owner: "scans should be whatever one user scans, not all"): nobody can list other people's scans
// /read   Claude reads a slab label from a photo (grader, grade, cert, name)
// /foil   works out the exact card, then looks up that card's holo foil on the internet (cached per card)
// /usage  how many paid calls today (label reads, web checks); daily caps 300 / 40, and only the app can call them
// /check  finds a scanned card's recent sales with Claude (web search + fetch), each sale with a link; saved, so a card is paid for once
// Needs: KV namespace bound as SCANS, secret ANTHROPIC_API_KEY.
// LIVE on Cloudflare (16 Dec 2026 01:31): version e4d932ff = the 14 Dec code (ad8c29d) + the o.raw debug line only. The other 15 Dec changes in this file (shorter answer, timer, PSA lookup) are NOT deployed yet.
const ORIGIN = "https://generalfeelinggroupbitter.github.io";
// 11 Dec 2026 (security check): only signed-in Code Vault members can use the paid calls, each with their own daily limit,
// so nobody can use up the day's scans for everyone. The app sends its Supabase sign-in; we ask Supabase who it belongs to.
const SUPA = "https://wtazmuoonyggaetezkqs.supabase.co", SUPA_KEY = "sb_publishable_lxwDW-ktr8mq2HKGNM7YvQ_5kNm3UPP";
const REQUIRE_AFTER = Date.parse("2026-12-12T16:00:00Z");   // until then, phones still on the old page may call without a sign-in
const PER_USER = { read: 5000, check: 20, foil: 30, scan: 200 };   // per person per day
async function whoIs(req, env) {
  const h = req.headers.get("Authorization") || "", t = h.startsWith("Bearer ") ? h.slice(7) : "";
  if (!t) return null;
  const d = Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(t)))).slice(0, 12).map((x) => x.toString(16).padStart(2, "0")).join("");
  const hit = await env.SCANS.get("tok:" + d); if (hit) return hit === "-" ? null : hit;
  let uid = null;
  try { const r = await fetch(SUPA + "/auth/v1/user", { headers: { apikey: SUPA_KEY, Authorization: "Bearer " + t } }); if (r.ok) uid = (await r.json()).id || null; } catch (e) {}
  await env.SCANS.put("tok:" + d, uid || "-", { expirationTtl: 600 });
  return uid;
}
async function overLimit(env, uid, kind, ctx) {
  const k = "u:" + uid + ":" + kind + ":" + new Date().toISOString().slice(0, 10), n = parseInt((await env.SCANS.get(k)) || "0");
  if (n >= PER_USER[kind]) return true;
  // 14 Dec 2026 (owner: "faster scanner"): the count is saved after the answer goes back, not before (a save to the store took ~0.1-0.3 s each)
  const save = env.SCANS.put(k, String(n + 1), { expirationTtl: 172800 }); if (ctx) ctx.waitUntil(save); else await save; return false;
}
const FIELDS = ["key", "name", "grader", "grade", "cert", "year", "num"];
const MODEL = "claude-haiku-5-5";
const FOIL_MODEL = "claude-sonnet-5-5";   // naming a foil from its texture needs a sharper eye than reading a label

export default {
  async fetch(req, env, ctx) {
    const url = new URL(req.url);
    const cors = { "Access-Control-Allow-Origin": ORIGIN, "Access-Control-Allow-Methods": "GET, POST, OPTIONS", "Access-Control-Allow-Headers": "content-type, authorization" };
    const json = (o, status) => new Response(JSON.stringify(o), { status: status || 200, headers: { ...cors, "content-type": "application/json", "Cache-Control": "no-store" } });
    if (req.method === "OPTIONS") return new Response(null, { headers: { ...cors, "Access-Control-Max-Age": "86400" } });   // 14 Dec 2026: the phone asks "may I send this?" once a day instead of before every label read

    if (url.pathname === "/queue") return json({ error: "gone" }, 404);
    let uid = null;
    if (["/scan", "/read", "/check", "/foil"].includes(url.pathname)) {
      uid = await whoIs(req, env);
      if (!uid && Date.now() > REQUIRE_AFTER) return json({ error: "sign in first" }, 401);
      const kind = url.pathname.slice(1);
      if (uid && (await overLimit(env, uid, kind, ctx))) return json({ error: "daily limit" }, 429);
    }

    if (url.pathname === "/scan" && req.method === "POST") {
      const text = await req.text();
      if (text.length > 2000) return json({ error: "too big" }, 413);
      let note; try { note = JSON.parse(text); } catch (e) { return json({ error: "bad json" }, 400); }
      const scan = {};
      for (const k of FIELDS) if (note[k] != null && note[k] !== "") scan[k] = String(note[k]).slice(0, 120);
      if (!scan.name && !scan.cert) return json({ error: "nothing to check" }, 400);
      scan.at = new Date().toISOString(); if (uid) scan.uid = uid;   // each scan belongs to the person who made it
      await env.SCANS.put("scan:" + scan.at + ":" + crypto.randomUUID().slice(0, 6), JSON.stringify(scan), { expirationTtl: 60 * 60 * 24 * 30 });
      return json({ ok: true });
    }


    if ((url.pathname === "/read" || url.pathname === "/check" || url.pathname === "/foil") && req.headers.get("Origin") !== ORIGIN) return json({ error: "not allowed" }, 403); if (url.pathname === "/cert") { const c = (url.searchParams.get("c") || "").replace(/\D/g, ""); const v = c.length >= 6 ? await env.SCANS.get("cert:" + c) : null; if (v) return json(JSON.parse(v));
      // 15 Dec 2026 (owner: "build the best scanner"): a barcode we've never seen is asked of PSA itself (under a second, no AI read).
      // Needs the owner's free PSA API key as the secret PSA_TOKEN (100 lookups a day); every answer is kept a year, so a cert costs one lookup ever.
      if (c.length >= 7 && c.length <= 10 && env.PSA_TOKEN && req.headers.get("Origin") === ORIGIN) { const o = await psaCert(env, c, ctx); if (o) return json(o); }
      return json({}); } if (url.pathname === "/usage") { const d = new Date().toISOString().slice(0, 10); return json({ day: d, reads: parseInt((await env.SCANS.get("readn:" + d)) || "0"), checks: parseInt((await env.SCANS.get("checkn:" + d)) || "0") }); } if (url.pathname === "/read" && req.method === "POST") { const t = await req.text(); if (t.length > 1500000) return json({ error: "too big" }, 413); let b; try { b = JSON.parse(t); } catch (e) { return json({ error: "bad json" }, 400); } const img = String(b.img || "").replace(/^data:image\/\w+;base64,/, ""); if (!img || !env.ANTHROPIC_API_KEY) return json({ error: "no image" }, 400); const day = "readn:" + new Date().toISOString().slice(0, 10), n = parseInt((await env.SCANS.get(day)) || "0"); if (n >= 50000) return json({ error: "daily limit" }, 429); ctx.waitUntil(env.SCANS.put(day, String(n + 1), { expirationTtl: 172800 })); const t0 = Date.now(); const r = await fetch("https://api.anthropic.com/v1/messages", { method: "POST", headers: { "x-api-key": env.ANTHROPIC_API_KEY, "anthropic-version": "2023-06-01", "content-type": "application/json" }, body: JSON.stringify({ model: MODEL, max_tokens: 220, temperature: 0, messages: [{ role: "user", content: [{ type: "image", source: { type: "base64", media_type: "image/jpeg", data: img } }, { type: "text", text: 'Photo (usually a black-and-white crop) of a graded trading card slab label (PSA, CGC, BGS, SGC, TAG or similar). Read it exactly. Reply with ONLY compact JSON, no spaces or other text: {"grader":"PSA","grade":"10","cert":"digits only","name":"card name as printed","year":"","set":"","num":"card number","lang":"","desc":"the card description printed on the label, one line"}. Grade: the number only (9.5, Pristine 10); Authentic is AU. Use "" for anything not clearly readable. No label visible: {"none":true}.' }] }] }) }); const j = await r.json(); if (!r.ok) return json({ error: (j.error && j.error.message) || "API error" }, 502); const out = ((j.content || []).find((c) => c.type === "text") || {}).text || ""; const m = out.match(/\{[\s\S]*\}/); let o = {}; try { o = m ? JSON.parse(m[0]) : {}; } catch (e) {} if (!o.none && !o.name && !o.cert) o.raw = String(j.stop_reason || "") + " " + out.slice(0, 160); const cc = String(o.cert || "").replace(/\D/g, ""); if (!o.none && o.name && cc.length >= 6) ctx.waitUntil(env.SCANS.put("cert:" + cc, JSON.stringify(o), { expirationTtl: 31536000 })); o.ms = Date.now() - t0; return json(o); }

    if (url.pathname === "/check" && req.method === "GET") {
      const p = {}; for (const k of FIELDS) p[k] = (url.searchParams.get(k) || "").slice(0, 120);
      const key = p.key || (p.cert ? "cert:" + p.cert : "");
      if (!key || (!p.name && !p.cert)) return json({ error: "nothing to check" }, 400);
      const saved = await env.SCANS.get("res:" + key);
      if (saved && url.searchParams.get("fresh") !== "1") return new Response(saved, { headers: { ...cors, "content-type": "application/json" } });
      if (!env.ANTHROPIC_API_KEY) return json({ error: "no key" }, 500);
      if (await env.SCANS.get("lock:" + key)) return json({ pending: true });   // a check for this card is already running
      { const cd = "checkn:" + new Date().toISOString().slice(0, 10), cn = parseInt((await env.SCANS.get(cd)) || "0"); if (cn >= 40) return json({ error: "daily limit" }, 429); await env.SCANS.put(cd, String(cn + 1), { expirationTtl: 172800 }); } await env.SCANS.put("lock:" + key, "1", { expirationTtl: 300 });
      try {
        let r = await research(env, p, false);
        const mine = (x) => String(x.g).toLowerCase().replace(/\s+/g, " ") === (p.grader + " " + p.grade).toLowerCase().trim();
        if (!r.sales.some(mine)) {   // nothing in the scanned grade: one deeper look before giving up
          const r2 = await research(env, p, true), seen = new Set(r.sales.map((x) => x.d + x.usd));
          r = { ...r2, sales: [...r2.sales, ...r.sales.filter((x) => !seen.has(x.d + x.usd))].sort((a, b) => (a.d < b.d ? 1 : -1)).slice(0, 20), story: r2.story.length ? r2.story : r.story, checked: [...new Set([...(r.checked || []), ...(r2.checked || [])])] };
        }
        const body = JSON.stringify(r);
        await env.SCANS.put("res:" + key, body, { expirationTtl: r.sales && r.sales.length ? 604800 : 86400 });
        return new Response(body, { headers: { ...cors, "content-type": "application/json" } });
      } catch (e) {
        return json({ error: String(e && e.message || e).slice(0, 200) }, 502);
      } finally { await env.SCANS.delete("lock:" + key); }
    }

    // /foil  1) work out the exact card from its label, 2) look up that card's holo foil on the internet, 3) return it (cached per card)
    if (url.pathname === "/foil" && req.method === "POST") {
      const t = await req.text(); if (t.length > 1500000) return json({ error: "too big" }, 413);
      let b; try { b = JSON.parse(t); } catch (e) { return json({ error: "bad json" }, 400); }
      const label = String(b.label || "").slice(0, 300), key = String(b.key || "").slice(0, 120), keys = Array.isArray(b.keys) ? b.keys.slice(0, 30).map((k) => String(k).slice(0, 300)) : [];
      const img = String(b.img || "").replace(/^data:image\/\w+;base64,/, "");
      if (!label || !keys.length || !env.ANTHROPIC_API_KEY) return json({ error: "nothing to look up" }, 400);
      const ck = "foil2:" + (key || label.toLowerCase().replace(/[^a-z0-9]+/g, "-").slice(0, 100));
      const hit = await env.SCANS.get(ck); if (hit) return new Response(hit, { headers: { ...cors, "content-type": "application/json" } });
      const day = "foiln:" + new Date().toISOString().slice(0, 10), n = parseInt((await env.SCANS.get(day)) || "0"); if (n >= 120) return json({ error: "daily limit" }, 429);
      await env.SCANS.put(day, String(n + 1), { expirationTtl: 172800 });
      const prompt = `A collector added a graded trading card slab to his app. Its label reads: "${label}".
Step 1. Work out exactly which card this is: game, set, year, card number, language, and version (1st Edition, Shadowless, Unlimited, reverse holo, promo, test print...). Search the web if the label is unclear.
Step 2. Look up on the internet what holofoil THIS exact card has (for example Bulbapedia's set and card pages, PSA's card facts, PriceCharting, TCGplayer, collector guides). Different versions of the same card can differ, so match the version.
Step 3. Pick the one foil key below that matches what the sources describe for this card:
${keys.map((k) => "- " + k).join("\n")}
and where the foil is on the card: "art" (only the art box: a normal holo), "reverse" (the card body but not the art), "whole" (edge to edge: full art, etched, rainbow, gold), or "none" if this card has no foil at all.
${img ? "A photo of the card's art window is attached; use it only to confirm what the sources say.\n" : ""}Never guess: if you can't find what foil this exact card has, say so with confidence "low".
Reply with ONLY a JSON object: {"card":"exact card, set, number, version","foil":"key","area":"art|reverse|whole|none","source":"URL of the page that told you","why":"one short sentence","confidence":"high|medium|low"}`;
      const content = img ? [{ type: "image", source: { type: "base64", media_type: "image/jpeg", data: img } }, { type: "text", text: prompt }] : prompt;
      let messages = [{ role: "user", content }], msg = null;
      try {
        for (let turn = 0; turn < 5; turn++) {
          const r = await fetch("https://api.anthropic.com/v1/messages", { method: "POST", headers: { "x-api-key": env.ANTHROPIC_API_KEY, "anthropic-version": "2023-06-01", "content-type": "application/json" },
            body: JSON.stringify({ model: FOIL_MODEL, max_tokens: 4000, messages, tools: [{ type: "web_search_20250305", name: "web_search", max_uses: 4 }, { type: "web_fetch_20250910", name: "web_fetch", max_uses: 3 }] }) });
          msg = await r.json(); if (!r.ok) return json({ error: (msg.error && msg.error.message) || "API error" }, 502);
          if (msg.stop_reason !== "pause_turn") break;
          messages = [...messages, { role: "assistant", content: msg.content }];
        }
      } catch (e) { return json({ error: String(e && e.message || e).slice(0, 200) }, 502); }
      const out = (msg.content || []).filter((c) => c.type === "text").map((c) => c.text).join("\n"), m = out.match(/\{[\s\S]*\}/); let o = {}; try { o = m ? JSON.parse(m[0]) : {}; } catch (e) {}
      const body = JSON.stringify({ card: String(o.card || "").slice(0, 160), foil: String(o.foil || "").slice(0, 30), area: String(o.area || "").slice(0, 10), source: String(o.source || "").slice(0, 300), why: String(o.why || "").slice(0, 240), confidence: String(o.confidence || "low").slice(0, 8) });
      if (o.foil && o.confidence !== "low") await env.SCANS.put(ck, body, { expirationTtl: 31536000 });
      return new Response(body, { headers: { ...cors, "content-type": "application/json" } });
    }

    return new Response("Code Vault scan inbox", { headers: cors });
  },
};

async function research(env, p, deep) {
  const grade = (p.grader + " " + p.grade).trim();
  const card = [p.year, p.name, p.num ? "#" + p.num : ""].filter(Boolean).join(" ");
  const q = encodeURIComponent((card + " " + grade).replace(/#/g, "").trim());
  const prompt = `A collector just scanned a graded trading card slab (any game or sport). The card line below is copied from the slab label.
Card: ${card}
Grade: ${grade}${p.cert ? "\nCert: " + p.cert : ""}

Find its SOLD prices. Check every source below, and do not stop at the first one that comes up empty:
1. eBay sold listings: web_fetch https://www.ebay.com/sch/i.html?_nkw=${q}&LH_Sold=1&LH_Complete=1&_sop=13 and also search eBay with other wordings.
2. 130point (eBay sales including accepted best offers): web_fetch https://130point.com/sales/?search=${q}
3. PSA auction prices realized on psacard.com/auctionprices (for PSA slabs), and the cert page if a cert is given.
4. Alt, Goldin (sold), Heritage (auction archive), Fanatics Collect, PWCC, PriceCharting, Card Ladder, and collector forums or marketplaces that show completed sales.
Search with several wordings: the set or promo name with the card number (for example "PR061"), the card name with the grade, the event or variant words, and the year. Work out the exact card first (year, set, number, language, edition) and ignore look-alike cards.
Rules:
- Only completed sales. No asking prices, no live bids, no "best offer accepted" sales unless the accepted price is shown.
- Every sale must come from a page you actually saw, with that page's URL.
- Focus on ${grade}; also include the nearest grades and, if graded sales are rare, ungraded ("Raw") sales. Up to 15 sales, newest first. Go back up to 3 years if recent sales are rare.
- Never invent a sale. If you find none, return an empty list.
Also give 2 to 4 short facts about the card's history (its background, not prices), each from a page you saw, and list the sources you checked.
Reply with ONLY a JSON object, no other text:
{"card":"exact card name, set, number","sales":[{"d":"YYYY-MM-DD","g":"PSA 10","usd":1234.5,"v":"eBay","url":"https://..."}],"story":[["1999","one-sentence fact about the card"]],"checked":["eBay sold","130point"],"note":"one short sentence on how sure you are"}`;
  let messages = [{ role: "user", content: prompt }], msg = null;
  for (let turn = 0; turn < 6; turn++) {
    const res = await fetch("https://api.anthropic.com/v1/messages", {
      method: "POST",
      headers: { "x-api-key": env.ANTHROPIC_API_KEY, "anthropic-version": "2023-06-01", "content-type": "application/json" },
      body: JSON.stringify({ model: MODEL, max_tokens: 12000, messages, tools: [{ type: "web_search_20250305", name: "web_search", max_uses: deep ? 8 : 5 }, { type: "web_fetch_20250910", name: "web_fetch", max_uses: deep ? 8 : 5 }] }),
    });
    msg = await res.json();
    if (!res.ok) throw new Error((msg.error && msg.error.message) || "API error " + res.status);
    if (msg.stop_reason !== "pause_turn") break;
    messages = [...messages, { role: "assistant", content: msg.content }];   // long searches pause; carry on where it stopped
  }
  const text = (msg.content || []).filter((b) => b.type === "text").map((b) => b.text).join("\n");
  const m = text.match(/\{[\s\S]*\}/);
  let out = { card: "", sales: [], note: "" };
  try { if (m) out = JSON.parse(m[0]); } catch (e) {}
  // a reply cut off by the length limit: keep every complete sale and history fact
  if (!Array.isArray(out.sales) || !out.sales.length) out.sales = (text.match(/\{"d":"[^"]*","g":"[^"]*","usd":[\d.]+,"v":"[^"]*","url":"[^"]*"\}/g) || []).map((x) => { try { return JSON.parse(x); } catch (e) { return null; } }).filter(Boolean);
  if (!Array.isArray(out.story)) { const si = text.indexOf('"story"'); out.story = si < 0 ? [] : (text.slice(si).match(/\["[^"]{1,20}","[^"]{10,300}"\]/g) || []).map((x) => { try { return JSON.parse(x); } catch (e) { return null; } }).filter(Boolean); }
  const sales = (Array.isArray(out.sales) ? out.sales : [])
    .filter((s) => s && /^\d{4}-\d{2}(-\d{2})?$/.test(String(s.d)) && +s.usd > 0 && /^https?:\/\//.test(String(s.url || "")))
    .slice(0, 20).map((s) => ({ d: String(s.d), g: String(s.g || grade).slice(0, 40), usd: Math.round(+s.usd * 100) / 100, v: String(s.v || "Sale").slice(0, 40), url: String(s.url).slice(0, 400) }));
  const dbg = sales.length ? undefined : { stop: msg.stop_reason, use: msg.usage && msg.usage.server_tool_use, tail: text.slice(-600) };
  return { dbg, cert: p.cert, story: (Array.isArray(out.story) ? out.story : []).filter((x) => Array.isArray(x) && x.length >= 2).slice(0, 4).map((x) => [String(x[0]).slice(0, 20), String(x[1]).slice(0, 240)]), name: String(out.card || p.name).slice(0, 120), sales, checked: (Array.isArray(out.checked) ? out.checked : []).slice(0, 12).map((x) => String(x).slice(0, 40)), note: String(out.note || "").slice(0, 300), source: "Claude web check · " + [...new Set(sales.map((s) => s.v))].join(" · "), asOf: new Date().toISOString().slice(0, 10) };
}

// 15 Dec 2026: PSA's own cert lookup (https://www.psacard.com/publicapi/documentation), for a barcode the memory hasn't seen.
// Waits at most 2.5 s; at most 95 a day (the free plan allows 100); a hit is kept in the cert memory like a label read.
async function psaCert(env, c, ctx) {
  const day = "psan:" + new Date().toISOString().slice(0, 10), n = parseInt((await env.SCANS.get(day)) || "0"); if (n >= 95) return null;
  ctx.waitUntil(env.SCANS.put(day, String(n + 1), { expirationTtl: 172800 }));
  const ctl = new AbortController(), t = setTimeout(() => ctl.abort(), 2500);
  try {
    const r = await fetch("https://api.psacard.com/publicapi/cert/GetByCertNumber/" + c, { headers: { Authorization: "bearer " + env.PSA_TOKEN }, signal: ctl.signal });
    if (!r.ok) return null; const j = await r.json(), p = j && (j.PSACert || j.psaCert); if (!p || !p.Subject) return null;
    const gd = String(p.CardGrade || p.GradeDescription || ""), num = (gd.match(/\d+(\.5)?/) || [""])[0];
    const o = { grader: "PSA", grade: /auth/i.test(gd) ? "AU" : num, cert: c, name: String(p.Subject || "").trim(), year: String(p.Year || "").trim(), set: String(p.Brand || "").trim(), num: String(p.CardNumber || "").trim(),
      lang: /japan/i.test(String(p.Brand || "") + " " + String(p.Category || "")) ? "Japanese" : "", desc: [p.Year, p.Brand, p.Subject, p.CardNumber ? "#" + p.CardNumber : "", p.Variety].filter(Boolean).join(" "), via: "psa" };
    if (!o.grade) return null;
    ctx.waitUntil(env.SCANS.put("cert:" + c, JSON.stringify(o), { expirationTtl: 31536000 })); return o;
  } catch (e) { return null; } finally { clearTimeout(t); }
}
