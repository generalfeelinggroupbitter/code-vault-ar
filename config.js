// Code accounts (Supabase). Both values are public by design: they sit in the app, and the database's security rules decide what anyone can do.
// Never put the secret (service_role) key or the database password here.
window.CV_SUPABASE = {
  url: "https://wtazmuoonyggaetezkqs.supabase.co",
  key: "sb_publishable_lxwDW-ktr8mq2HKGNM7YvQ_5kNm3UPP",
};

// 11 Dec 2026 (security check): the scan service only serves signed-in members, each with their own daily limit,
// so every call to it carries this phone's sign-in. Nothing else about the request changes.
(function () {
  const W = "https://codevault-scans.generalfeelinggroup.workers.dev", f = window.fetch;
  window.fetch = function (u, o) {
    try {
      if (String((u && u.url) || u).startsWith(W)) {
        const a = JSON.parse(localStorage.getItem("cv.auth") || "null");
        if (a && a.access_token) { o = { ...(o || {}) }; o.headers = { ...(o.headers || {}), Authorization: "Bearer " + a.access_token }; }
      }
    } catch (e) {}
    return f.call(this, u, o);
  };
})();
