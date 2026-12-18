// Code accounts (Supabase). Both values are public by design: they sit in the app, and the database's security rules decide what anyone can do.
// Never put the secret (service_role) key or the database password here.
// Sign in with Apple: switch to true once Apple is turned on in Supabase (Authentication › Providers › Apple)
window.CV_APPLE_ON = true;
// 16 Dec 2026 (owner: email the invoice directly): switch to true once Cloudflare Email Sending is on for crackthehiddencode.com and the
// codevault-mail worker (worker/invoice-mail.js) is deployed. Until then "Email invoice" opens the phone's share sheet.
window.CV_MAIL_ON = true;   // ON 16 Dec 2026 01:53: codevault-mail live (version 4a163cbe), Email Sending enabled for crackthehiddencode.com   // 12 Dec 2026 17:10: Apple switched on in Supabase (Services ID com.generalfeeling.codevault.signin, key GZCCAT4WU6; secret expires ~12 Jun 2027)
// 19 Dec 2026 01:25 (owner: "make everything free until i say so, hide the subscription page"): while true, everyone gets every feature
// with no scan limit, and the Subscription plans page, its row and the Try Unlimited pop-up are hidden. Set to false to bring plans back.
window.CV_ALL_FREE = !window.__CV_TEST_PLANS;   // the test phones set __CV_TEST_PLANS so the plan checks still test the plans
window.CV_SUPABASE = {
  url: "https://wtazmuoonyggaetezkqs.supabase.co",
  key: "sb_publishable_lxwDW-ktr8mq2HKGNM7YvQ_5kNm3UPP",
};

// 11 Dec 2026 (security check): the scan service only serves signed-in members, each with their own daily limit,
// so every call to it carries this phone's sign-in. Nothing else about the request changes.
(function () {
  const W = ["https://codevault-scans.generalfeelinggroup.workers.dev", "https://codevault-mail.generalfeelinggroup.workers.dev"], f = window.fetch;   // 16 Dec 2026: the invoice mailer too
  window.fetch = function (u, o) {
    try {
      const us = String((u && u.url) || u); if (W.some((w) => us.startsWith(w))) {
        const a = JSON.parse(localStorage.getItem("cv.auth") || "null");
        if (a && a.access_token) { o = { ...(o || {}) }; o.headers = { ...(o.headers || {}), Authorization: "Bearer " + a.access_token }; }
      }
    } catch (e) {}
    return f.call(this, u, o);
  };
})();

// 12 Dec 2026 (owner: "Remember me still logs me out every time I swipe away", and Creator not showing):
// three parts of the app each renewed your login at the same moment with the same one-time refresh key. The server only accepts it once,
// so the others failed and one of them threw your login away. Now there is ONE renewal, shared by every part of the app, and a login is
// only dropped if the server refuses the very key still saved on this phone.
(function () {
  const SB = window.CV_SUPABASE, AUTH = "cv.auth"; let busy = null;
  const get = () => { try { return JSON.parse(localStorage.getItem(AUTH) || "null"); } catch (e) { return null; } };
  window.cvSession = function () {
    const a = get(); if (!SB || !a || !a.refresh_token) return Promise.resolve(null);
    if (a.expires_at && a.expires_at * 1000 > Date.now() + 60000) return Promise.resolve(a);
    if (busy) return busy;
    busy = (async () => {
      try {
        const r = await fetch(SB.url + "/auth/v1/token?grant_type=refresh_token", { method: "POST", headers: { apikey: SB.key, "Content-Type": "application/json" }, body: JSON.stringify({ refresh_token: a.refresh_token }) });
        if (!r.ok) { const now = get(); if (now && now.refresh_token !== a.refresh_token) return now;   // renewed elsewhere meanwhile: use that
          if (r.status === 400 || r.status === 401) { try { localStorage.removeItem(AUTH); } catch (e) {} } return null; }
        const j = await r.json(); const n = { access_token: j.access_token, refresh_token: j.refresh_token, expires_at: j.expires_at || Math.floor(Date.now() / 1000) + (j.expires_in || 3600), uid: (j.user && j.user.id) || a.uid };
        try { localStorage.setItem(AUTH, JSON.stringify(n)); } catch (e) {} return n;
      } catch (e) { return a; }   // offline: keep what we have
      finally { setTimeout(() => { busy = null; }, 0); }
    })();
    return busy;
  };
})();

// 12 Dec 2026 (owner: personal referral codes): remember who invited this person, from a share link like …/?ref=DISSCO.
// The first invite wins and is kept for 30 days; it's saved to Supabase once they've signed in and picked a Code Name (store.js).
(function () {
  try {
    const r = new URLSearchParams(location.search).get("ref");
    if (r && /^[A-Za-z0-9_.]{2,24}$/.test(r)) {
      const old = JSON.parse(localStorage.getItem("cv.ref") || "null");
      if (!old || Date.now() - old.at > 30 * 864e5) localStorage.setItem("cv.ref", JSON.stringify({ code: r, at: Date.now() }));
    }
  } catch (e) {}
})();

// 12 Dec 2026 (owner: the History tab didn't show in the iPhone app): GitHub lets phones keep a page for 10 minutes, and the
// iPhone app has no service worker to refresh it, so a release could stay invisible. Opening another page of the app now
// always asks for the newest copy (?t=<now>; offline, the service worker still serves the saved copy).
window.cvFresh = function (page) { const u = String(page), i = u.indexOf("#"), b = i < 0 ? u : u.slice(0, i), h = i < 0 ? "" : u.slice(i); return b + (b.indexOf("?") < 0 ? "?" : "&") + "t=" + Date.now() + h; };
document.addEventListener("click", function (e) {
  const a = e.target && e.target.closest ? e.target.closest("a[href]") : null; if (!a || a.target === "_blank" || e.defaultPrevented) return;
  const href = a.getAttribute("href") || ""; if (!/^[\w-]+\.html([?#].*)?$/.test(href) || /[?&]t=\d/.test(href)) return;
  e.preventDefault(); location.href = window.cvFresh(href);
}, true);
