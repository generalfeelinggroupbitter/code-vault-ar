// Code Vault store: a Cloudflare Worker (free plan) for iPhone subscriptions and referral rewards. (12 Dec 2026)
// POST /verify  the app, right after a purchase or restore: { transactionId }. Signed-in members only.
// POST /apple   Apple's App Store Server Notifications V2 (renewals, cancels, refunds). Set this URL in App Store Connect.
// We never trust what the phone or the notification says: we ask Apple's own App Store Server API for the transaction,
// then write the plan into Supabase's store_subs (my_plan reads it; its trigger gives referral rewards).
// Needs 2 secrets: SUPABASE_SERVICE_KEY and APPLE_PRIVATE_KEY (the text of SubscriptionKey_TS573N3S6W.p8).
const SUPA = "https://wtazmuoonyggaetezkqs.supabase.co", SUPA_KEY = "sb_publishable_lxwDW-ktr8mq2HKGNM7YvQ_5kNm3UPP";
const BUNDLE = "com.generalfeeling.codevault";
// not secret: which In-App Purchase key and which App Store Connect account (12 Dec 2026). The key itself is the APPLE_PRIVATE_KEY secret.
const ISSUER = "be29b480-cf5a-4be4-a2e7-5d5a483e3ba2", KEY_ID = "TS573N3S6W";
const TIER = { "codevault.plus.monthly": "plus", "codevault.unlimited.monthly": "unlimited" };
const ORIGINS = ["https://generalfeelinggroupbitter.github.io", "capacitor://localhost", "https://localhost"];

const b64u = (buf) => btoa(String.fromCharCode(...new Uint8Array(buf))).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
const b64uStr = (s) => b64u(new TextEncoder().encode(s));
const unJws = (jws) => JSON.parse(atob(jws.split(".")[1].replace(/-/g, "+").replace(/_/g, "/")));

async function appleToken(env) {   // a 20-minute App Store Server API token, signed with the In-App Purchase key
  const pem = env.APPLE_PRIVATE_KEY.replace(/-----[^-]+-----/g, "").replace(/\s+/g, "");
  const key = await crypto.subtle.importKey("pkcs8", Uint8Array.from(atob(pem), (c) => c.charCodeAt(0)), { name: "ECDSA", namedCurve: "P-256" }, false, ["sign"]);
  const now = Math.floor(Date.now() / 1000);
  const head = b64uStr(JSON.stringify({ alg: "ES256", kid: env.APPLE_KEY_ID || KEY_ID, typ: "JWT" }));
  const body = b64uStr(JSON.stringify({ iss: env.APPLE_ISSUER_ID || ISSUER, iat: now, exp: now + 1200, aud: "appstoreconnect-v1", bid: BUNDLE }));
  const sig = await crypto.subtle.sign({ name: "ECDSA", hash: "SHA-256" }, key, new TextEncoder().encode(head + "." + body));
  return head + "." + body + "." + b64u(sig);
}
async function appleTx(env, id) {   // live store first, then the sandbox (TestFlight and Apple's reviewers buy in the sandbox)
  const tok = await appleToken(env);
  for (const host of ["https://api.storekit.itunes.apple.com", "https://api.storekit-sandbox.itunes.apple.com"]) {
    const r = await fetch(host + "/inApps/v1/transactions/" + encodeURIComponent(id), { headers: { Authorization: "Bearer " + tok } });
    if (r.ok) { const t = unJws((await r.json()).signedTransactionInfo); t.sandbox = host.includes("sandbox"); return t; }
  }
  return null;
}
async function sb(env, path, opts = {}) {
  return fetch(SUPA + path, { ...opts, headers: { apikey: env.SUPABASE_SERVICE_KEY, Authorization: "Bearer " + env.SUPABASE_SERVICE_KEY, "Content-Type": "application/json", ...(opts.headers || {}) } });
}
async function save(env, t) {   // one Apple transaction -> the person's plan
  const tier = TIER[t.productId], uid = t.appAccountToken;
  if (t.bundleId !== BUNDLE || !tier || !uid) return { ok: false, why: "not a Code Vault subscription" };
  const until = new Date(t.revocationDate ? t.revocationDate : t.expiresDate).toISOString();
  // a paid month (not the free trial, offerType 1) starts the referral reward; store_subs' trigger gives it once
  const paid = !t.revocationDate && t.offerType !== 1 && !(t.price === 0);
  const row = { user_id: uid, tier, expires_at: until, original_tx: String(t.originalTransactionId), sandbox: !!t.sandbox, updated_at: new Date().toISOString() };
  if (paid) row.first_paid_at = new Date(t.purchaseDate).toISOString();
  await sb(env, "/rest/v1/rpc/store_sub_upsert", { method: "POST", body: JSON.stringify({ r: row }) });
  return { ok: true, plan: tier, until };
}
async function whoIs(req) {
  const h = req.headers.get("Authorization") || "", t = h.startsWith("Bearer ") ? h.slice(7) : "";
  if (!t) return null;
  const r = await fetch(SUPA + "/auth/v1/user", { headers: { apikey: SUPA_KEY, Authorization: "Bearer " + t } });
  return r.ok ? (await r.json()).id || null : null;
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url), o = req.headers.get("Origin") || "";
    const cors = { "Access-Control-Allow-Origin": ORIGINS.includes(o) ? o : ORIGINS[0], "Access-Control-Allow-Headers": "Authorization, Content-Type", "Access-Control-Allow-Methods": "POST, OPTIONS" };
    const out = (x, s = 200) => new Response(JSON.stringify(x), { status: s, headers: { ...cors, "Content-Type": "application/json" } });
    if (req.method === "OPTIONS") return new Response(null, { headers: cors });
    if (req.method !== "POST") return out({ ok: false }, 405);
    try {
      if (url.pathname === "/verify") {
        const uid = await whoIs(req); if (!uid) return out({ ok: false, why: "sign in first" }, 401);
        const { transactionId } = await req.json(); if (!transactionId) return out({ ok: false, why: "no transaction" }, 400);
        const t = await appleTx(env, transactionId); if (!t) return out({ ok: false, why: "Apple doesn't know this purchase" }, 404);
        if (t.appAccountToken !== uid) return out({ ok: false, why: "this purchase belongs to another account" }, 403);
        return out(await save(env, t));
      }
      if (url.pathname === "/apple") {   // Apple says something changed; we re-ask Apple for the transaction itself
        const { signedPayload } = await req.json(), n = unJws(signedPayload), info = n.data && n.data.signedTransactionInfo;
        if (!info) return out({ ok: true });
        const t = await appleTx(env, unJws(info).transactionId);
        if (t) await save(env, t);
        return out({ ok: true });
      }
      return out({ ok: false }, 404);
    } catch (e) { return out({ ok: false, why: String(e && e.message || e) }, 500); }
  },
};
