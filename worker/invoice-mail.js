// Code Vault invoice mailer: a Cloudflare Worker (needs Workers Paid for Email Sending).
// 16 Dec 2026 (owner: "Can it email directly since it's already linked to their Gmail"): the vendor list's "Email invoice" sends the
// invoice straight from invoices@crackthehiddencode.com, marked as from the signed-in member, with reply-to their own email and a copy to them.
// POST /send  { to, no, kind, name, text, png }   (png = base64 PNG of the invoice, made on the phone)
// LIVE: codevault-mail version 0345874e (16 Dec 2026 01:58).
// Bindings: send_email "EMAIL" (Email Service, sender domain crackthehiddencode.com onboarded), KV "SCANS" (the scan inbox's store, for limits).
const ORIGIN = "https://generalfeelinggroupbitter.github.io";
const SUPA = "https://wtazmuoonyggaetezkqs.supabase.co", SUPA_KEY = "sb_publishable_lxwDW-ktr8mq2HKGNM7YvQ_5kNm3UPP";
const FROM = "invoices@crackthehiddencode.com", PER_DAY = 20;
const okMail = (s) => typeof s === "string" && s.length <= 200 && /^[^\s@<>"',;]+@[^\s@<>"',;]+\.[a-z]{2,}$/i.test(s);
const clean = (s, n) => String(s || "").replace(/[\r\n<>]+/g, " ").trim().slice(0, n);

export default {
  async fetch(req, env, ctx) {
    const cors = { "Access-Control-Allow-Origin": ORIGIN, "Access-Control-Allow-Methods": "POST, OPTIONS", "Access-Control-Allow-Headers": "content-type, authorization" };
    const json = (o, status) => new Response(JSON.stringify(o), { status: status || 200, headers: { ...cors, "content-type": "application/json", "Cache-Control": "no-store" } });
    if (req.method === "OPTIONS") return new Response(null, { headers: { ...cors, "Access-Control-Max-Age": "86400" } });
    const url = new URL(req.url);
    if (url.pathname !== "/send" || req.method !== "POST") return new Response("Code Vault invoice mailer", { headers: cors });
    if (req.headers.get("Origin") !== ORIGIN) return json({ error: "not allowed" }, 403);

    // who is sending: the member's own Supabase sign-in (their email is the reply-to and gets a copy)
    const h = req.headers.get("Authorization") || "", t = h.startsWith("Bearer ") ? h.slice(7) : "";
    if (!t) return json({ error: "sign in first" }, 401);
    let me = null;
    try { const r = await fetch(SUPA + "/auth/v1/user", { headers: { apikey: SUPA_KEY, Authorization: "Bearer " + t } }); if (r.ok) me = await r.json(); } catch (e) {}
    if (!me || !me.id) return json({ error: "sign in first" }, 401);

    const k = "mail:" + me.id + ":" + new Date().toISOString().slice(0, 10), n = parseInt((await env.SCANS.get(k)) || "0");
    if (n >= PER_DAY) return json({ error: "daily limit" }, 429);

    const raw = await req.text(); if (raw.length > 4000000) return json({ error: "too big" }, 413);
    let b; try { b = JSON.parse(raw); } catch (e) { return json({ error: "bad json" }, 400); }
    const to = String(b.to || "").trim(); if (!okMail(to)) return json({ error: "check the email address" }, 400);
    const no = clean(b.no, 30) || "Invoice", kind = b.kind === "sell" ? "sale" : "purchase", name = clean(b.name, 60) || clean(me.email, 60).split("@")[0] || "A Code Vault member";
    const text = String(b.text || "").slice(0, 8000), png = String(b.png || "").replace(/^data:image\/png;base64,/, "");
    const mine = okMail(me.email) ? me.email : null;

    const intro = name + " sent you an invoice for a " + kind + " made with Code Vault.";
    const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
    const html = `<div style="font-family:-apple-system,Segoe UI,Helvetica,Arial,sans-serif;max-width:620px;color:#111"><p style="font-size:16px">${esc(intro)}</p>${png ? '<p><img src="cid:invoice" alt="Invoice ' + esc(no) + '" style="width:100%;max-width:620px;border:1px solid #eee;border-radius:8px"></p>' : ""}<pre style="white-space:pre-wrap;font:14px/1.5 -apple-system,Helvetica,Arial,sans-serif;background:#f6f6f7;padding:14px;border-radius:8px">${esc(text)}</pre><p style="color:#888;font-size:12px">Reply to this email to reach ${esc(name)} directly.</p></div>`;
    const msg = { from: { name: name + " via Code Vault", email: FROM }, to, subject: "Invoice " + no + " from " + name, text: intro + "\n\n" + text, html };
    if (mine) { msg.replyTo = mine; if (mine.toLowerCase() !== to.toLowerCase()) msg.bcc = mine; }   // a copy for the sender's own records
    const bin = png ? Uint8Array.from(atob(png), (c) => c.charCodeAt(0)) : null;   // 16 Dec 01:58: bytes, not a base64 string (the picture arrived as "unsupported file type")
    if (png) msg.attachments = [{ content: bin, filename: no + ".png", type: "image/png", disposition: "inline", contentId: "invoice" }, { content: bin, filename: no + ".png", type: "image/png", disposition: "attachment" }];
    try {
      const r = await env.EMAIL.send(msg);
      ctx.waitUntil(env.SCANS.put(k, String(n + 1), { expirationTtl: 172800 }));
      return json({ ok: true, id: r && r.messageId, copy: !!msg.bcc });
    } catch (e) { return json({ error: (e && e.code) || "send failed", detail: String(e && e.message || "").slice(0, 160) }, 502); }
  },
};
