// Code Vault push sender: a Cloudflare Worker. 16 Dec 2026 (owner: "Add a enable notification button so I can receive message outside the app").
// Supabase calls POST /hook (a Database Webhook on INSERT into public.dms and public.follows) with header x-hook-secret.
// The worker looks up the receiver's phone tokens (public.push_tokens, section 20) and sends each an Apple push.
// Secrets (set by the owner in Cloudflare, never in this file): APNS_KEY (the .p8 file's text), APNS_KEY_ID, SUPABASE_SERVICE_KEY, HOOK_SECRET.
const SUPA = "https://wtazmuoonyggaetezkqs.supabase.co";
const TEAM_ID = "9ZWJR97CYZ", TOPIC = "com.generalfeeling.codevault";

const b64u = (buf) => btoa(String.fromCharCode(...new Uint8Array(buf))).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
const b64uStr = (s) => b64u(new TextEncoder().encode(s));
let jwtCache = { t: 0, v: "" };
async function appleJwt(env) {   // ES256 token, reused for 50 minutes (Apple allows up to 60)
  if (jwtCache.v && Date.now() - jwtCache.t < 50 * 60 * 1000) return jwtCache.v;
  const pem = String(env.APNS_KEY || "").replace(/-----[^-]+-----/g, "").replace(/\s+/g, "");
  const der = Uint8Array.from(atob(pem), (c) => c.charCodeAt(0));
  const key = await crypto.subtle.importKey("pkcs8", der, { name: "ECDSA", namedCurve: "P-256" }, false, ["sign"]);
  const head = b64uStr(JSON.stringify({ alg: "ES256", kid: env.APNS_KEY_ID })), body = b64uStr(JSON.stringify({ iss: TEAM_ID, iat: Math.floor(Date.now() / 1000) }));
  const sig = await crypto.subtle.sign({ name: "ECDSA", hash: "SHA-256" }, key, new TextEncoder().encode(head + "." + body));
  jwtCache = { t: Date.now(), v: head + "." + body + "." + b64u(sig) }; return jwtCache.v;
}
async function db(env, path) {
  const r = await fetch(SUPA + "/rest/v1/" + path, { headers: { apikey: env.SUPABASE_SERVICE_KEY, Authorization: "Bearer " + env.SUPABASE_SERVICE_KEY } });
  return r.ok ? r.json() : [];
}
async function push(env, token, title, body, url, sandbox) {
  const host = sandbox ? "https://api.sandbox.push.apple.com" : "https://api.push.apple.com";
  const r = await fetch(host + "/3/device/" + token, { method: "POST", headers: { authorization: "bearer " + (await appleJwt(env)), "apns-topic": TOPIC, "apns-push-type": "alert", "apns-priority": "10", "content-type": "application/json" },
    body: JSON.stringify({ aps: { alert: { title, body }, sound: "default", badge: 1 }, url }) });
  return { status: r.status, reason: r.status === 200 ? "" : ((await r.json().catch(() => ({}))).reason || "") };
}

export default {
  async fetch(req, env, ctx) {
    const url = new URL(req.url);
    if (url.pathname !== "/hook" || req.method !== "POST") return new Response("Code Vault push sender");
    if (!env.HOOK_SECRET || req.headers.get("x-hook-secret") !== env.HOOK_SECRET) return new Response("no", { status: 403 });
    let ev; try { ev = await req.json(); } catch (e) { return new Response("bad json", { status: 400 }); }
    const rec = ev && ev.record; if (!rec || ev.type !== "INSERT") return new Response("skip");
    let to, title, body, link;
    if (ev.table === "dms") {   // a new message
      const from = (await db(env, "people?select=code&user_id=eq." + rec.from_id))[0];
      to = rec.to_id; title = "@" + ((from && from.code) || "someone"); body = String(rec.text || "").slice(0, 180); link = "hub.html#dm/" + ((from && from.code) || "");
    } else if (ev.table === "follows") {   // someone added you to their crew
      const from = (await db(env, "people?select=code&user_id=eq." + rec.follower))[0];
      to = rec.followee; title = "New crew"; body = "@" + ((from && from.code) || "someone") + " added you to their crew"; link = "hub.html#@" + ((from && from.code) || "");
    } else return new Response("skip");
    const toks = await db(env, "push_tokens?select=token,platform&user_id=eq." + to);
    const out = [];
    for (const t of toks) {
      if (t.platform !== "ios") continue;
      let r = await push(env, t.token, title, body, link, false);
      if (r.status === 400 && r.reason === "BadDeviceToken") r = await push(env, t.token, title, body, link, true);   // a TestFlight / Xcode build uses Apple's sandbox
      out.push(r.status + (r.reason ? " " + r.reason : ""));
      if (r.reason === "Unregistered") ctx.waitUntil(fetch(SUPA + "/rest/v1/push_tokens?token=eq." + t.token, { method: "DELETE", headers: { apikey: env.SUPABASE_SERVICE_KEY, Authorization: "Bearer " + env.SUPABASE_SERVICE_KEY } }));   // app deleted: forget the phone
    }
    console.log("push", ev.table, toks.length, "phones", out.join(","));
    return new Response(JSON.stringify({ sent: out }), { headers: { "content-type": "application/json" } });
  },
};
