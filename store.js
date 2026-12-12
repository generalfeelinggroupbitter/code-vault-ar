// Code Vault store (12 Dec 2026): iPhone subscriptions through Apple, and referrals.
// In the iPhone app (a build with the NativePurchases plugin) Plus and Unlimited are bought with Apple's own sheet;
// the store worker then asks Apple about the purchase and saves the plan in Supabase. On the website the buttons explain
// that subscriptions are in the iPhone app. Referral rewards are Apple offer codes, redeemed in Apple's own sheet.
window.CVStore = (function () {
  const WORKER = "https://codevault-store.generalfeelinggroup.workers.dev";
  const PRODUCT = { plus: "codevault.plus.monthly", unlimited: "codevault.unlimited.monthly" };
  const SITE = "https://generalfeelinggroupbitter.github.io/code-vault-ar/";
  const SB = window.CV_SUPABASE;
  const cap = () => window.Capacitor;
  const native = () => { const c = cap(); return !!(c && c.isNativePlatform && c.isNativePlatform() && c.isPluginAvailable && c.isPluginAvailable("NativePurchases")); };
  const call = (m, o) => cap().nativePromise("NativePurchases", m, o || {});
  const sess = async () => (window.cvSession ? await window.cvSession() : null);
  const uidOf = (a) => a && (a.uid || (() => { try { return JSON.parse(atob(a.access_token.split(".")[1].replace(/-/g, "+").replace(/_/g, "/"))).sub; } catch (e) { return ""; } })());
  async function verify(a, transactionId) {
    const r = await fetch(WORKER + "/verify", { method: "POST", headers: { Authorization: "Bearer " + a.access_token, "Content-Type": "application/json" }, body: JSON.stringify({ transactionId: String(transactionId) }) });
    const j = await r.json().catch(() => ({})); if (!r.ok || !j.ok) throw new Error(j.why || "Couldn't confirm the purchase");
    try { if (window.CVSocial && CVSocial.myPlan) await CVSocial.myPlan(); } catch (e) {}
    try { dispatchEvent(new Event("cv-plan")); } catch (e) {}
    return j;
  }
  async function buy(plan) {
    if (!native()) throw new Error("Subscriptions are in the Code Vault iPhone app");
    const a = await sess(); if (!a) throw new Error("Sign in first");
    const t = await call("purchaseProduct", { productIdentifier: PRODUCT[plan], productType: "subs", appAccountToken: uidOf(a), quantity: 1 });
    return verify(a, t.transactionId);
  }
  async function restore() {
    if (!native()) throw new Error("Restore works in the Code Vault iPhone app");
    const a = await sess(); if (!a) throw new Error("Sign in first");
    try { await call("restorePurchases"); } catch (e) {}
    const r = await call("getPurchases", { productType: "subs" }), list = (r && r.purchases) || [];
    let last = null; for (const p of list) { if (!Object.values(PRODUCT).includes(p.productIdentifier)) continue; try { last = await verify(a, p.transactionId); } catch (e) {} }
    if (!last) throw new Error("No Code Vault subscription found on this Apple ID");
    return last;
  }
  const redeem = () => (native() ? call("presentOfferCodeRedeemSheet") : Promise.reject(new Error("Codes are redeemed in the Code Vault iPhone app")));
  const manage = () => (native() ? call("manageSubscriptions") : Promise.resolve(window.open("https://apps.apple.com/account/subscriptions", "_blank")));
  // ---- referrals ----
  const inviteLink = (code) => SITE + "?ref=" + encodeURIComponent(code);
  async function saveReferral() {   // once signed in with a Code Name: tell Supabase who invited them (the server refuses self-invites)
    let r = null; try { r = JSON.parse(localStorage.getItem("cv.ref") || "null"); } catch (e) {}
    if (!r || r.sent || !SB) return;
    const a = await sess(); if (!a) return;
    let me = {}; try { me = JSON.parse(localStorage.getItem("cv.social.me") || "{}"); } catch (e) {}
    if (!me.code) return;
    if (me.code.toLowerCase() === String(r.code).toLowerCase()) { r.sent = "self"; localStorage.setItem("cv.ref", JSON.stringify(r)); return; }
    const x = await fetch(SB.url + "/rest/v1/referrals", { method: "POST", headers: { apikey: SB.key, Authorization: "Bearer " + a.access_token, "Content-Type": "application/json", Prefer: "return=minimal" }, body: JSON.stringify({ referrer_code: r.code }) });
    if (x.ok || x.status === 409) { r.sent = Date.now(); localStorage.setItem("cv.ref", JSON.stringify(r)); }
  }
  async function mine() {   // { joined, rewards: [{ code, tier, at }] }
    const a = await sess(); if (!a || !SB) return null;
    const r = await fetch(SB.url + "/rest/v1/rpc/my_referrals", { method: "POST", headers: { apikey: SB.key, Authorization: "Bearer " + a.access_token, "Content-Type": "application/json" }, body: "{}" });
    return r.ok ? r.json() : null;
  }
  setTimeout(() => { saveReferral().catch(() => {}); }, 2500);
  return { native, buy, restore, redeem, manage, inviteLink, saveReferral, mine, PRODUCT };
})();
