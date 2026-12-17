/* Code Vault sync: your Code Name, settings and vault follow your Google account to any device.
   Profile + settings → profiles table. Slabs → slabs table, photos → private "slabs" storage folder.
   Uses only the public Supabase URL + publishable key from config.js; the database's own rules keep each account private. */
(function () {
  const SB = window.CV_SUPABASE; if (!SB) return;
  const AUTH = "cv.auth", GONE = "cv.sync.gone", SENT = "cv.sync.sent";
  const SYNC_KEYS = (k) => (k.startsWith("cv.social.") || k === "cv.tour.done" || k === "cvar.hidden" || k.startsWith("cvar.order.") ||
    k === "cv.scansUsed" || k === "cvar.info" || k === "cvar.comp" || k === "cvar.seenVals" || k.startsWith("codevault."));
  const jget = (k, d) => { try { const v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } };
  const jset = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} };

  async function session() { return window.cvSession ? window.cvSession() : null; }   // 12 Dec: one shared login renewal (config.js)

  const uidOf = (a) => a.uid || (() => { try { return JSON.parse(atob(a.access_token.split(".")[1].replace(/-/g, "+").replace(/_/g, "/"))).sub; } catch (e) { return null; } })();
  const H = (a, extra) => ({ apikey: SB.key, Authorization: "Bearer " + a.access_token, ...(extra || {}) });
  const rest = (a, path, opt) => fetch(SB.url + "/rest/v1/" + path, { ...(opt || {}), headers: H(a, (opt || {}).headers) });

  // ---- vault on this phone (same IndexedDB the app uses)
  const idb = () => new Promise((res, rej) => { const r = indexedDB.open("codevault-ar", 1); r.onupgradeneeded = () => r.result.createObjectStore("slabs", { keyPath: "id" }); r.onsuccess = () => res(r.result); r.onerror = () => rej(r.error); });
  const idbAll = async () => { const db = await idb(); return new Promise((res) => { const q = db.transaction("slabs", "readonly").objectStore("slabs").getAll(); q.onsuccess = () => res(q.result || []); q.onerror = () => res([]); }); };
  const idbPut = async (v) => { const db = await idb(); return new Promise((res, rej) => { const t = db.transaction("slabs", "readwrite"); t.objectStore("slabs").put(v); t.oncomplete = res; t.onerror = () => rej(t.error); }); };

  // slab → plain JSON (photos travel separately; typed arrays become base64)
  const enc = (v) => JSON.parse(JSON.stringify(v, (k, x) => {
    if (x instanceof Blob) return undefined;
    if (ArrayBuffer.isView(x)) { let s = ""; const u = new Uint8Array(x.buffer, x.byteOffset, x.byteLength); for (let i = 0; i < u.length; i += 8192) s += String.fromCharCode.apply(null, u.subarray(i, i + 8192)); return { __ta: x.constructor.name, b: btoa(s) }; }
    return x;
  }));
  const dec = (v) => JSON.parse(JSON.stringify(v), (k, x) => {
    if (x && x.__ta && typeof x.b === "string") { const u = Uint8Array.from(atob(x.b), (c) => c.charCodeAt(0)); const T = self[x.__ta] || Uint8Array; return T === Uint8Array ? u : new T(u.buffer); }
    return x;
  });
  const hash = (s) => { let h = 0; for (let i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) | 0; return String(h); };

  // ---- profile + settings
  function profilePayload() {
    const data = {}; for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); if (k && SYNC_KEYS(k)) data[k] = localStorage.getItem(k); }
    const me = jget("cv.social.me", {}); return { code: me.code || null, data };
  }
  async function pushProfile(a) {
    const uid = uidOf(a), p = profilePayload(); if (!p.code) return;   // nothing to save until you've picked a Code Name
    const h = hash(JSON.stringify(p)), sent = jget(SENT, {}); if (sent.profile === h) return;
    const r = await rest(a, "profiles?on_conflict=id", { method: "POST", headers: { "Content-Type": "application/json", Prefer: "resolution=merge-duplicates,return=minimal" }, body: JSON.stringify({ id: uid, code: p.code, data: p.data, updated_at: new Date().toISOString() }) });
    if (r.ok) { sent.profile = h; jset(SENT, sent); } else if (r.status === 409) window.dispatchEvent(new CustomEvent("cv-sync", { detail: { taken: p.code } }));
  }
  async function pullProfile(a) {
    const r = await rest(a, "profiles?select=code,data&id=eq." + uidOf(a)); if (!r.ok) return null;
    const rows = await r.json(); const row = rows[0]; if (!row) return null;
    Object.entries(row.data || {}).forEach(([k, v]) => { if (SYNC_KEYS(k) && typeof v === "string") try { if (k === "cv.scansUsed") v = String(Math.max(parseInt(v) || 0, parseInt(localStorage.getItem(k)) || 0)); localStorage.setItem(k, v); } catch (e) {} });   // free scans used: the higher count wins, so reinstalling doesn't reset it
    const sent = jget(SENT, {}); sent.profile = hash(JSON.stringify(profilePayload())); jset(SENT, sent);
    return row;
  }

  // ---- slabs + photos
  const photoPath = (uid, id, side) => uid + "/" + id + "-" + side + ".jpg";
  async function upPhoto(a, path, blob) {
    const r = await fetch(SB.url + "/storage/v1/object/slabs/" + path, { method: "POST", headers: H(a, { "Content-Type": blob.type || "image/jpeg", "x-upsert": "true" }), body: blob });
    return r.ok;
  }
  async function downPhoto(a, path) {
    const r = await fetch(SB.url + "/storage/v1/object/authenticated/slabs/" + path, { headers: H(a) }); return r.ok ? r.blob() : null;
  }
  async function pushSlabs(a) {
    const uid = uidOf(a), owner = jget("cv.sync.owner", null); if (!owner) jset("cv.sync.owner", uid); else if (owner !== uid) return;   // this phone's vault belongs to the account that first synced it
    const sent = jget(SENT, {}), ss = sent.slabs || (sent.slabs = {}), mine = await idbAll();
    for (const s of mine) {
      if (!s || !s.id || s.builtin) continue;
      const rec = ss[s.id] || (ss[s.id] = {});
      for (const side of ["front", "back"]) if (s[side] instanceof Blob && !rec[side]) { if (await upPhoto(a, photoPath(uid, s.id, side), s[side])) rec[side] = 1; }
      const data = enc(s); data.photos = { front: !!rec.front, back: !!rec.back };
      const h = hash(JSON.stringify(data)); if (rec.h === h) continue;
      const r = await rest(a, "slabs?on_conflict=user_id,id", { method: "POST", headers: { "Content-Type": "application/json", Prefer: "resolution=merge-duplicates,return=minimal" }, body: JSON.stringify({ user_id: uid, id: s.id, data, deleted: false, updated_at: new Date().toISOString() }) });
      if (r.ok) rec.h = h; jset(SENT, sent);
    }
    const gone = jget(GONE, []);
    if (gone.length) {
      const left = [];
      for (const id of gone) { const r = await rest(a, "slabs?on_conflict=user_id,id", { method: "POST", headers: { "Content-Type": "application/json", Prefer: "resolution=merge-duplicates,return=minimal" }, body: JSON.stringify({ user_id: uid, id, data: {}, deleted: true, updated_at: new Date().toISOString() }) }); if (!r.ok) left.push(id); else delete ss[id]; }
      jset(GONE, left); jset(SENT, sent);
    }
  }
  async function pullSlabs(a) {   // bring down anything this phone doesn't have yet
    const uid = uidOf(a), owner = jget("cv.sync.owner", null); if (owner && owner !== uid) return 0; if (!owner) jset("cv.sync.owner", uid);
    const r = await rest(a, "slabs?select=id,data,deleted&order=updated_at.asc"); if (!r.ok) return 0;
    const rows = await r.json(), have = new Set((await idbAll()).map((s) => s.id)), gone = new Set(jget(GONE, [])), sent = jget(SENT, {}), ss = sent.slabs || (sent.slabs = {});
    let added = 0;
    for (const row of rows) {
      if (row.deleted || have.has(row.id) || gone.has(row.id)) continue;
      const s = dec(row.data || {}); const ph = s.photos || {}; delete s.photos; s.id = row.id;
      for (const side of ["front", "back"]) if (ph[side]) { const b = await downPhoto(a, photoPath(uid, row.id, side)); if (b) s[side] = b; }
      if (!s.front) continue;
      try { await idbPut(s); added++; ss[row.id] = { front: ph.front ? 1 : 0, back: ph.back ? 1 : 0, h: hash(JSON.stringify(row.data)) }; } catch (e) {}
    }
    jset(SENT, sent); return added;
  }

  let busy = null;
  async function push() { if (busy) return busy; busy = (async () => { await claimed; const a = await session(); if (!a) return; if (owner() !== uidOf(a)) return;   /* never upload a copy that isn't this account's */ try { await pushProfile(a); await pushSlabs(a); } catch (e) {} })().finally(() => (busy = null)); return busy; }
  async function pullAll() {   // right after signing in: your account's profile and vault come to this phone
    const a = await session(); if (!a) return { profile: null, added: 0 };
    try { localStorage.setItem(OWN, uidOf(a)); } catch (e) {}   // this phone's copy now belongs to this account
    let profile = null, added = 0; try { profile = await pullProfile(a); } catch (e) {} try { added = await pullSlabs(a); } catch (e) {}
    return { profile, added };
  }
  function forget(id) { const g = jget(GONE, []); if (!g.includes(id)) { g.push(id); jset(GONE, g); } setTimeout(push, 500); }
  function reset() { try { localStorage.removeItem(SENT); localStorage.removeItem(GONE); } catch (e) {} }

  // 12 Dec 2026 (owner: a new account still showed the last account's slab and asked for a Code Name again): when a DIFFERENT
  // account signs in on this phone, the last account's copy (vault, settings, vendor list) is put aside under its own id and the
  // phone starts clean, so nothing of one account is shown in, or uploaded to, another. If that account signs in here again,
  // anything it had that hadn't reached the server yet comes back.
  const bak = () => new Promise((res, rej) => { const r = indexedDB.open("codevault-bak", 1); r.onupgradeneeded = () => r.result.createObjectStore("acct", { keyPath: "uid" }); r.onsuccess = () => res(r.result); r.onerror = () => rej(r.error); });
  const bakOp = async (mode, fn) => { const db = await bak(); return new Promise((res) => { const t = db.transaction("acct", mode), st = t.objectStore("acct"), q = fn(st); t.oncomplete = () => res(q && q.result); t.onerror = () => res(null); }); };
  const idbClear = async () => { const db = await idb(); return new Promise((res) => { const t = db.transaction("slabs", "readwrite"); t.objectStore("slabs").clear(); t.oncomplete = res; t.onerror = res; }); };
  const MINE = (k) => SYNC_KEYS(k) || k.startsWith("cv.vlist") || k === "cv.plan" || k === "cv.planUntil" || k === "cv.planCheck" || k === "cv.ref" ||
    k === "cvar.lastScan" || k === "cvar.current" || k === "cv.passkey" || k === "cv.faceAsked" || k === "cv.vendor" || k === "cv.case.seenNewest";   // 12 Dec privacy sweep: last scan, Face ID link, vendor %
  // 12 Dec 19:29 (owner: "there is already an uploaded slab"): the AR photo gallery on this phone belongs to an account too
  const gdb = () => new Promise((res, rej) => { const r = indexedDB.open("codevault-gallery", 1); r.onupgradeneeded = () => r.result.createObjectStore("posts", { keyPath: "id" }); r.onsuccess = () => res(r.result); r.onerror = () => rej(r.error); });
  const gAll = async () => { const d = await gdb(); return new Promise((res) => { const q = d.transaction("posts", "readonly").objectStore("posts").getAll(); q.onsuccess = () => res(q.result || []); q.onerror = () => res([]); }); };
  const gClear = async () => { const d = await gdb(); return new Promise((res) => { const t = d.transaction("posts", "readwrite"); t.objectStore("posts").clear(); t.oncomplete = res; t.onerror = res; }); };
  const gPut = async (v) => { const d = await gdb(); return new Promise((res) => { const t = d.transaction("posts", "readwrite"); t.objectStore("posts").put(v); t.oncomplete = res; t.onerror = res; }); };
  async function switchAccount(oldUid) {
    const ls = {}; for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); if (k && MINE(k)) ls[k] = localStorage.getItem(k); }
    let slabs = [], photos = []; try { slabs = await idbAll(); } catch (e) {} try { photos = await gAll(); } catch (e) {}
    if (oldUid) { try { await bakOp("readwrite", (st) => st.put({ uid: oldUid, ls, slabs, photos, at: Date.now() })); } catch (e) {} }
    Object.keys(ls).forEach((k) => { if (k !== "cv.ref") try { localStorage.removeItem(k); } catch (e) {} });
    try { await idbClear(); } catch (e) {} try { await gClear(); } catch (e) {} reset();
  }
  async function restoreAccount(uid) {
    let b = null; try { b = await bakOp("readonly", (st) => st.get(uid)); } catch (e) {} if (!b) return 0;
    Object.keys(b.ls || {}).forEach((k) => { if (localStorage.getItem(k) == null) try { localStorage.setItem(k, b.ls[k]); } catch (e) {} });
    let n = 0; try { const have = new Set((await idbAll()).map((x) => x.id)); for (const v of b.slabs || []) if (!have.has(v.id)) { await idbPut(v); n++; } } catch (e) {}
    try { const gh = new Set((await gAll()).map((x) => x.id)); for (const v of b.photos || []) if (!gh.has(v.id)) await gPut(v); } catch (e) {}
    try { await bakOp("readwrite", (st) => st.delete(uid)); } catch (e) {} return n;
  }

  // 12 Dec 2026 (owner: the slab showed "Add a card photo" in the iPhone app): when the phone's own copy of a photo can't be opened,
  // fetch the copy saved online for your account (same photo, uploaded when the slab synced).
  async function photo(id, side) { const a = await session(); if (!a) return null; try { return await downPhoto(a, photoPath(uidOf(a), id, side)); } catch (e) { return null; } }
  // 12 Dec 2026 19:45 (owner still saw the old Mawile, gallery photo and vendor deals in @applereview): those reached the phone
  // BEFORE the switch fix, so the phone thought they were this account's. Now every phone's copy is stamped with the account it
  // belongs to (cv.data.owner). On opening, a copy stamped for another account, or not stamped at all (from before today), is put
  // aside, and the signed-in account's own vault, profile and settings come back from the server. Nothing is deleted: a set-aside
  // copy returns if its account signs in here again.
  const OWN = "cv.data.owner", owner = () => { try { return localStorage.getItem(OWN); } catch (e) { return null; } };
  async function claim() {
    if (/[#?&](access_token|code)=/.test(location.href)) return;   // coming back from sign-in: the sign-in page does the switch itself
    const a = await session(); if (!a) return; const uid = uidOf(a), was = owner(); if (was === uid) return;
    try { if (sessionStorage.getItem("cv.claimed") === uid) return; sessionStorage.setItem("cv.claimed", uid); } catch (e) {}
    await switchAccount(was || "unclaimed"); await pullAll(); if (was) await restoreAccount(uid);
    try { if (owner() === uid) location.reload(); } catch (e) {}
  }
  const claimed = claim().catch(() => {});
  window.CVSync = { push, pullAll, forget, reset, photo, switchAccount, restoreAccount, signedIn: () => !!jget(AUTH, null) };
  // keep the account up to date: shortly after opening, every minute while open, and when you leave the app
  // 12 Dec 2026: this also runs when you've only just signed in on this page (it used to start only if you were already signed in,
  // so a new member's Code Name didn't reach the server until the app was reopened, and another phone asked for it again)
  setTimeout(() => { if (jget(AUTH, null)) push(); }, 4000); setInterval(() => { if (document.visibilityState === "visible" && jget(AUTH, null)) push(); }, 60000);
  document.addEventListener("visibilitychange", () => { if (document.visibilityState === "hidden" && jget(AUTH, null)) push(); });
})();

// 15 Dec 2026 01:06 (owner: "sales are still not tappable"): in the iPhone app a link that opens a new tab did nothing, because the
// app has no tabs. Any link to another site (sales, sources, listings) now opens in the in-app browser sheet; on the web it opens a tab as before.
(function () {
  document.addEventListener("click", (e) => {
    const a = e.target && e.target.closest && e.target.closest("a[href]"); if (!a) return;
    let u; try { u = new URL(a.href, location.href); } catch (err) { return; }
    if (u.origin === location.origin || !/^https?:$/.test(u.protocol)) return;
    const C = window.Capacitor, B = C && C.isNativePlatform && C.isNativePlatform() && C.Plugins && C.Plugins.Browser;
    const native = C && C.isNativePlatform && C.isNativePlatform(); if (!native) return;
    e.preventDefault();
    if (B && B.open) B.open({ url: u.href, presentationStyle: "popover" }).catch(() => { location.href = u.href; });
    else location.href = u.href;   // the app hands other sites to Safari
  }, true);
})();

// 15 Dec 2026 01:08 (owner OK): notifications. In the iPhone app, once you're signed in, the app asks iOS once for permission and
// saves this phone's notification address (token) to your account, so Code Vault can tell you about messages, price alerts and giveaways.
(function () {
  const C = window.Capacitor; if (!(C && C.isNativePlatform && C.isNativePlatform())) return;
  const P = C.Plugins && C.Plugins.PushNotifications; if (!P) return;   // needs app version 1.0.2 or later
  const SB = window.CV_SUPABASE; if (!SB) return;
  let saved = false;
  P.addListener("registration", async (t) => {
    try {
      const a = window.cvSession ? await window.cvSession() : null; if (!a || !t || !t.value || saved) return;
      const uid = a.uid || JSON.parse(atob(a.access_token.split(".")[1].replace(/-/g, "+").replace(/_/g, "/"))).sub;
      await fetch(SB.url + "/rest/v1/push_tokens?on_conflict=token", { method: "POST", headers: { apikey: SB.key, Authorization: "Bearer " + a.access_token, "content-type": "application/json", Prefer: "resolution=merge-duplicates" },
        body: JSON.stringify({ token: t.value, user_id: uid, platform: "ios", updated_at: new Date().toISOString() }) });
      saved = true;
    } catch (e) {}
  });
  // 17 Dec 2026 (owner: ask at a good moment, "Yeah, do that"): no cold iOS pop-up at start. A phone that already said yes
  // registers quietly; otherwise Code asks in its own words at a moment that makes sense (after you pick your Code Name,
  // add someone to your crew, send a message or join a base), and only a "Turn on" there brings up Apple's pop-up.
  setTimeout(async () => {
    try {
      const a = window.cvSession ? await window.cvSession() : null; if (!a) return;   // only for signed-in people
      const st = await P.checkPermissions(); if (st.receive === "granted") { await P.register(); return; }
      let me = {}; try { me = JSON.parse(localStorage.getItem("cv.social.me") || "{}"); } catch (e) {}
      if (me.code && window.cvPush) window.cvPush.ask("welcome");
    } catch (e) {}
  }, 4000);
  // 16 Dec 2026 (owner: "Add a enable notification button so I can receive message outside the app"): the Code Name page's switch
  window.cvPush = { status: async () => { try { return (await P.checkPermissions()).receive; } catch (e) { return "unknown"; } },
    enable: async () => { let st = await P.checkPermissions(); if (st.receive === "prompt" || st.receive === "prompt-with-rationale") st = await P.requestPermissions(); if (st.receive === "granted") { saved = false; await P.register(); } return st.receive; },
    // a soft ask in Code's own words; each moment asks once, "Not now" rests every ask for 3 days, and never more than 3 asks in all
    ask: async (moment) => {
      try {
        if (document.getElementById("cvPushAsk")) return;
        const st = (await P.checkPermissions()).receive; if (st !== "prompt" && st !== "prompt-with-rationale") return;
        const K = "cv.pushAsk", m = JSON.parse(localStorage.getItem(K) || "{}"), now = Date.now();
        if (m[moment] || (m.rest || 0) > now || Object.keys(m).filter((k) => k !== "rest").length >= 3) return;
        const W = { welcome: ["Don't miss a thing", "Get a ping when friends message you, add you to their crew or post in your bases."],
          follow: ["Know when they reply", "Get a ping when your crew messages you or adds you back."],
          dm: ["Get their reply instantly", "Turn on notifications to hear back even when Code is closed."],
          base: ["Stay in the loop", "Get a ping when people post in your base."] }[moment] || ["Turn on notifications", "Get a ping when friends message you."];
        m[moment] = now; localStorage.setItem(K, JSON.stringify(m));
        const box = document.createElement("div"); box.id = "cvPushAsk"; box.setAttribute("role", "dialog"); box.setAttribute("aria-label", W[0]);
        box.style.cssText = "position:fixed;left:12px;right:12px;bottom:calc(16px + env(safe-area-inset-bottom));z-index:99999;background:#fff;color:#111;border-radius:20px;padding:18px 18px 14px;box-shadow:0 12px 40px rgba(0,0,0,.35);font:15px/1.4 Poppins,system-ui,sans-serif;max-width:460px;margin:0 auto";
        const h = document.createElement("b"); h.textContent = "\u{1F514} " + W[0]; h.style.cssText = "display:block;font-size:17px;margin-bottom:4px";
        const t = document.createElement("div"); t.textContent = W[1]; t.style.cssText = "color:#555";
        const row = document.createElement("div"); row.style.cssText = "display:flex;gap:10px;margin-top:14px";
        const no = document.createElement("button"), yes = document.createElement("button"); no.type = yes.type = "button";
        no.textContent = "Not now"; yes.textContent = "Turn on";
        no.style.cssText = "flex:1;min-height:46px;border-radius:999px;border:1.5px solid #ddd;background:#fff;color:#111;font:600 15px Poppins,system-ui,sans-serif";
        yes.style.cssText = "flex:1;min-height:46px;border-radius:999px;border:0;background:#e80012;color:#fff;font:700 15px Poppins,system-ui,sans-serif";
        row.append(no, yes); box.append(h, t, row); document.body.append(box);
        no.onclick = () => { m.rest = Date.now() + 3 * 864e5; localStorage.setItem(K, JSON.stringify(m)); box.remove(); };
        yes.onclick = async () => { box.remove(); await window.cvPush.enable().catch(() => {}); };
      } catch (e) {}
    } };
})();
