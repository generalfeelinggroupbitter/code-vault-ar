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

    return new Response("Code Vault scan inbox", { headers: cors });
  },
};
