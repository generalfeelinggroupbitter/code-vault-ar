// Code Vault scan inbox: a Cloudflare Worker (free plan).
// The app posts each new scan here; Claude reads the queue, checks the platforms, and publishes the comps to scans.json.
// Needs one KV namespace bound as SCANS.
const ORIGIN = "https://generalfeelinggroupbitter.github.io";
const FIELDS = ["key", "name", "grader", "grade", "cert", "year", "num"];

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    const cors = { "Access-Control-Allow-Origin": ORIGIN, "Access-Control-Allow-Methods": "GET, POST, OPTIONS", "Access-Control-Allow-Headers": "content-type" };
    if (req.method === "OPTIONS") return new Response(null, { headers: cors });

    // the app sends a scan: card, grade and cert only
    if (url.pathname === "/scan" && req.method === "POST") {
      const text = await req.text();
      if (text.length > 2000) return new Response("Too big", { status: 413, headers: cors });
      let note; try { note = JSON.parse(text); } catch (e) { return new Response("Bad JSON", { status: 400, headers: cors }); }
      const scan = {};
      for (const k of FIELDS) if (note[k] != null && note[k] !== "") scan[k] = String(note[k]).slice(0, 120);
      if (!scan.name && !scan.cert) return new Response("Nothing to check", { status: 400, headers: cors });
      scan.at = new Date().toISOString();
      await env.SCANS.put("scan:" + scan.at + ":" + crypto.randomUUID().slice(0, 6), JSON.stringify(scan), { expirationTtl: 60 * 60 * 24 * 30 });
      return Response.json({ ok: true }, { headers: cors });
    }

    // the latest scans, newest first
    if (url.pathname === "/queue" && req.method === "GET") {
      const list = await env.SCANS.list({ prefix: "scan:" });
      const keys = list.keys.slice(-30).reverse();
      const items = (await Promise.all(keys.map((k) => env.SCANS.get(k.name)))).filter(Boolean).map((v) => JSON.parse(v));
      return Response.json(items, { headers: { ...cors, "Cache-Control": "no-store" } });
    }

    // live prices for a scanned card from PokemonPriceTracker (the key stays here, as the secret PPT_KEY); cached for 12 hours
    if (url.pathname === "/price" && req.method === "GET") {
      if (!env.PPT_KEY) return Response.json({ error: "no key" }, { status: 500, headers: cors });
      const q = (url.searchParams.get("q") || "").slice(0, 160).trim(), lang = url.searchParams.get("lang") === "japanese" ? "japanese" : "", via = url.searchParams.get("via") === "parse" ? "parse" : "search";
      if (!q) return Response.json({ error: "no query" }, { status: 400, headers: cors });
      const ck = "price:" + via + ":" + lang + ":" + (url.searchParams.get("set") || "") + ":" + (url.searchParams.get("limit") || "") + ":" + q.toLowerCase(), fresh = url.searchParams.get("fresh") === "1";
      if (!fresh) { const c = await env.SCANS.get(ck); if (c) return new Response(c, { headers: { ...cors, "content-type": "application/json" } }); }
      const H = { Authorization: "Bearer " + env.PPT_KEY, "content-type": "application/json" }, base = "https://www.pokemonpricetracker.com/api/v2/";
      const r = via === "parse"
        ? await fetch(base + "parse-title", { method: "POST", headers: H, body: JSON.stringify({ title: q, ...(lang ? { language: lang } : {}) }) })
        : await fetch(base + "cards?" + new URLSearchParams({ search: q, includeEbay: "true", days: "90", limit: String(Math.min(20, +url.searchParams.get("limit") || 8)), ...(lang ? { language: lang } : {}), ...(url.searchParams.get("set") ? { set: url.searchParams.get("set").slice(0, 80) } : {}) }), { headers: H });
      const data = await r.json().catch(() => null), body = JSON.stringify({ status: r.status, q, via, data });
      if (r.ok) await env.SCANS.put(ck, body, { expirationTtl: 60 * 60 * 12 });
      return new Response(body, { status: r.ok ? 200 : 502, headers: { ...cors, "content-type": "application/json" } });
    }

    return new Response("Code Vault scan inbox", { headers: cors });
  },
};
