/* Code social, shared between accounts (Supabase): people, crew (follows), bases with chat, direct messages.
   Only the public URL + publishable key from config.js; the database's own rules decide who can read what.
   Works only when you're signed in with Google; signed out, the app falls back to this phone only. */
(function () {
  const SB = window.CV_SUPABASE; if (!SB) return;
  const jget = (k, d) => { try { const v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } };
  const jset = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} };

  async function session() { return window.cvSession ? window.cvSession() : null; }   // 12 Dec: one shared login renewal (config.js)

  const uidOf = (a) => a.uid || (() => { try { return JSON.parse(atob(a.access_token.split(".")[1].replace(/-/g, "+").replace(/_/g, "/"))).sub; } catch (e) { return null; } })();
  async function rest(path, opt) {
    const a = await session(); if (!a) throw new Error("signed out");
    // 11 Dec 2026 (owner): the community filter. Anything typed that goes to a shared table is checked before it is sent.
    if (opt && (opt.method === "POST" || opt.method === "PATCH") && /^(base_messages|base_threads|thread_comments|dms|people|bases|posts)\b/.test(path) && window.CVMod && opt.body) {
      let b = {}; try { b = JSON.parse(opt.body); } catch (e) {}
      const txt = ["text", "title", "body", "bio", "name", "about", "code", "caption", "place"].map((k) => (b && typeof b[k] === "string" ? b[k] : "")).join(" \n ");
      if (window.CVMod.bad(txt)) { const e = new Error(window.CVMod.MSG); e.abuse = true; throw e; }
    }
    const o = opt || {}, r = await fetch(SB.url + "/rest/v1/" + path, { ...o, headers: { apikey: SB.key, Authorization: "Bearer " + a.access_token, "Content-Type": "application/json", ...(o.headers || {}) } });
    if (!r.ok) { const t = await r.text().catch(() => ""); const e = new Error(t || ("HTTP " + r.status)); e.status = r.status; throw e; }
    const t = await r.text(); return t ? JSON.parse(t) : null;
  }
  const q = encodeURIComponent;

  try { if (!jget("cv.social.pubDefault1", false)) { jset("cv.social.pubDefault1", true); const m0 = jget("cv.social.me", null); if (m0 && !m0.visChosen && m0.visibility !== "public") jset("cv.social.me", { ...m0, visibility: "public" }); } } catch (e) {}   // vaults are public unless you choose Private
  const S = { on: false, uid: null, people: [], byUid: {}, byCode: {}, follows: [], bases: [], members: [], keys: {}, msgs: {}, dms: [] };

  async function load() {
    const a = await session(); if (!a) { S.on = false; return S; }
    S.uid = uidOf(a);
    // 12 Dec 2026 (owner still saw the last account's crew): this phone's copy of crew, requests, bases and chats belongs to one account.
    // A different account clears it; the real lists come back from the server just below.
    try { const own = localStorage.getItem("cv.social.owner"); if (own !== S.uid) Object.keys(localStorage).filter((k) => k.indexOf("cv.social.") === 0 && k !== "cv.social.me").forEach((k) => localStorage.removeItem(k)); localStorage.setItem("cv.social.owner", S.uid); } catch (e) {}
    await Promise.race([myPlan(), new Promise((r) => setTimeout(r, 4000))]);   // 11 Dec 2026: the plan always comes from the server; 12 Dec (owner couldn't see Creator): waited for, so the page shows it the first time
    try {
      const [people, follows, bases, members, keys, dms] = await Promise.all([
        // 12 Dec 2026 (privacy check): the slab pictures of a private vault only reach its owner's crew. The server hands
        // them out through vault_thumbs(); until that is set up (Supabase section 19), the old column read still works.
        rest("rpc/vault_thumbs", { method: "POST", body: "{}" }).then((t) => ({ thumbs: t }), () => null).then(async (x) => x
          ? { rows: await rest("people?select=user_id,code,pic,bio,ig,dm,allows,visibility,slabs,updated_at&limit=2000"), thumbs: x.thumbs }
          : { rows: await rest("people?select=user_id,code,pic,bio,ig,dm,allows,visibility,slabs,thumbs,updated_at&limit=2000"), thumbs: null }).then((r) => {
            if (r.thumbs) { const m = {}; (r.thumbs || []).forEach((t) => (m[t.user_id] = t.thumbs || [])); (r.rows || []).forEach((p) => (p.thumbs = m[p.user_id] || [])); }
            return r.rows; }),
        rest("follows?select=follower,followee"),
        rest("bases?select=*&order=created_at.desc&limit=500"),
        rest("base_members?select=*&limit=5000"),
        rest("base_keys?select=base_id,key"),
        rest("dms?select=id,from_id,to_id,text,at&order=at.desc&limit=500"),
      ]);
      S.people = people || []; S.byUid = {}; S.byCode = {}; S.people.forEach((p) => { S.byUid[p.user_id] = p; S.byCode[p.code] = p; });
      S.follows = follows || []; S.bases = bases || []; S.members = members || []; S.dms = (dms || []).reverse();
      S.keys = {}; (keys || []).forEach((k) => (S.keys[k.base_id] = k.key));
      const mine = S.members.filter((m) => m.user_id === S.uid).map((m) => m.base_id);
      if (mine.length) {   // recent chat for the bases you're in
        const rows = await rest("base_messages?select=id,base_id,code,text,at&base_id=in.(" + mine.map((x) => '"' + x.replace(/"/g, "") + '"').join(",") + ")&order=at.desc&limit=600");
        S.msgs = {}; (rows || []).reverse().forEach((m) => (S.msgs[m.base_id] = S.msgs[m.base_id] || []).push(m));
      } else S.msgs = {};
      S.on = true;
    } catch (e) { S.on = S.on && e.status !== 404; S.err = e; }   // tables not set up yet (404): stay on this phone only
    return S;
  }

  const codeOf = (uid) => (S.byUid[uid] || {}).code || "";
  const iFollow = (uid) => S.follows.some((f) => f.follower === S.uid && f.followee === uid);
  const followsMe = (uid) => S.follows.some((f) => f.followee === S.uid && f.follower === uid);
  const uidFor = (code) => (S.byCode[code] || {}).user_id;

  // the shapes the app already uses
  function crew() {   // two-way follows, plus public vaults you follow
    return S.people.filter((p) => p.user_id !== S.uid && iFollow(p.user_id) && (followsMe(p.user_id) || p.visibility === "public")).map((p) => p.code);
  }
  const requests = () => S.people.filter((p) => p.user_id !== S.uid && followsMe(p.user_id) && !iFollow(p.user_id)).map((p) => p.code);
  const sent = () => S.people.filter((p) => p.user_id !== S.uid && iFollow(p.user_id) && !followsMe(p.user_id) && p.visibility !== "public").map((p) => p.code);
  function index() {   // everyone but you, as the app's profile cards
    return S.people.filter((p) => p.user_id !== S.uid).map((p) => ({ code: p.code, uid: p.user_id, pic: p.pic, bio: p.bio, ig: p.ig, dm: p.dm, allows: p.allows || [], visibility: p.visibility, slabs: p.slabs, thumbs: p.thumbs || [], kind: "collector", color: "#111", live: true }));
  }
  function bases() {
    return S.bases.map((b) => ({ id: b.id, name: b.name, about: b.about, visibility: b.visibility, color: b.color, icon: b.icon, pic: b.pic, theme: b.theme, pinned: b.pinned || null, key: S.keys[b.id] || "",
      mine: b.created_by === S.uid, owner: codeOf(b.created_by), members: S.members.filter((m) => m.base_id === b.id && m.user_id !== S.uid).map((m) => m.code || codeOf(m.user_id)).filter(Boolean),
      admins: S.members.filter((m) => m.base_id === b.id && m.role === "admin").map((m) => m.code || codeOf(m.user_id)).filter(Boolean),
      chat: (S.msgs[b.id] || []).map((m) => ({ id: m.id, from: m.code, text: m.text, at: m.at })), live: true }));
  }
  const myBaseIds = () => S.members.filter((m) => m.user_id === S.uid).map((m) => m.base_id);
  function dmWith(code) { const u = uidFor(code); return S.dms.filter((m) => (m.from_id === S.uid && m.to_id === u) || (m.from_id === u && m.to_id === S.uid)).map((m) => ({ id: m.id, text: m.text, at: m.at, mine: m.from_id === S.uid })); }
  function dmThreads() {
    const last = {}; S.dms.forEach((m) => { const other = m.from_id === S.uid ? m.to_id : m.from_id; last[other] = m; });
    return Object.entries(last).map(([u, m]) => ({ code: codeOf(u), last: { text: m.text, at: m.at, mine: m.from_id === S.uid } })).filter((t) => t.code).sort((a, b) => (a.last.at < b.last.at ? 1 : -1));
  }

  // ---- writes (each one reloads the bit it changed)
  async function publishMe(me, extra) {   // your public card: Code Name, picture, bio, Instagram, who can message you
    if (!S.on || !me || !me.code) return;
    const row = { user_id: S.uid, code: me.code, pic: me.pic || me.gpic || "", bio: (me.bio || "").slice(0, 300), ig: (me.ig || "").slice(0, 60), dm: ["everyone", "crew", "allow", "nobody"].includes(me.dm) ? me.dm : "everyone",
      allows: extra.allows || [], visibility: me.visibility || "public", updated_at: new Date().toISOString() };
    const h = JSON.stringify(row).length + ":" + JSON.stringify({ ...row, updated_at: 0 }).split("").reduce((x, c) => (x * 31 + c.charCodeAt(0)) | 0, 0);
    if (jget("cv.soc.pub", "") === h) return;
    await rest("people?on_conflict=user_id", { method: "POST", headers: { Prefer: "resolution=merge-duplicates,return=minimal" }, body: JSON.stringify(row) });
    jset("cv.soc.pub", h);
  }
  async function follow(code) { const u = uidFor(code); if (!u) return; await rest("follows", { method: "POST", headers: { Prefer: "resolution=ignore-duplicates,return=minimal" }, body: JSON.stringify({ follower: S.uid, followee: u }) }); S.follows.push({ follower: S.uid, followee: u }); if (window.cvPush) window.cvPush.ask("follow"); }
  async function unfollow(code) { const u = uidFor(code); if (!u) return; await rest("follows?follower=eq." + S.uid + "&followee=eq." + u, { method: "DELETE" }); S.follows = S.follows.filter((f) => !(f.follower === S.uid && f.followee === u)); }
  async function deny(code) { const u = uidFor(code); if (!u) return; await rest("follows?follower=eq." + u + "&followee=eq." + S.uid, { method: "DELETE" }); S.follows = S.follows.filter((f) => !(f.follower === u && f.followee === S.uid)); }
  async function createBase(b, myCode) {
    await rest("bases", { method: "POST", headers: { Prefer: "return=minimal" }, body: JSON.stringify({ id: b.id, name: b.name, about: b.about || "", visibility: b.visibility, color: b.color, icon: b.icon || "", pic: b.pic || "", created_by: S.uid }) });
    if (b.visibility === "private" && b.key) await rest("base_keys", { method: "POST", headers: { Prefer: "return=minimal" }, body: JSON.stringify({ base_id: b.id, key: b.key }) });
    await join(b.id, myCode);
  }
  async function updateBase(id, patch) { await rest("bases?id=eq." + q(id), { method: "PATCH", headers: { Prefer: "return=minimal" }, body: JSON.stringify(patch) }); }
  async function join(id, myCode) { await rest("base_members", { method: "POST", headers: { Prefer: "resolution=ignore-duplicates,return=minimal" }, body: JSON.stringify({ base_id: id, user_id: S.uid, code: myCode || "" }) }); if (!S.members.some((m) => m.base_id === id && m.user_id === S.uid)) S.members.push({ base_id: id, user_id: S.uid, code: myCode }); }
  async function leave(id) { await rest("base_members?base_id=eq." + q(id) + "&user_id=eq." + S.uid, { method: "DELETE" }); S.members = S.members.filter((m) => !(m.base_id === id && m.user_id === S.uid)); }
  // 10 Dec 16:54 (owner): redeem codes for creators; the code is checked on the server (supabase section 12), never in the app
  async function redeem(code) { const r = await rest("rpc/redeem_code", { method: "POST", body: JSON.stringify({ p_code: code }) }); if (r && r.plan) savePlan(r); return r; }
  async function myPlan() { let ok = true, why = ""; const r = await rest("rpc/my_plan", { method: "POST", body: "{}" }).catch((e) => { ok = false; why = String((e && (e.status || e.message)) || "error").slice(0, 60); return null; });
    try { localStorage.setItem("cv.planCheck", JSON.stringify({ at: Date.now(), uid: S.uid, plan: r && r.plan ? r.plan : ok ? "none" : "error " + why })); } catch (e) {}   /* 12 Dec: what the server said, shown on the plans page */ if (r && r.plan) savePlan(r); else if (ok) savePlan({ plan: "free", until: "" }); return r; }   // the server decides: a plan set only on this phone doesn't count
  function savePlan(r) { try { localStorage.setItem("cv.plan", r.plan); localStorage.setItem("cv.planUntil", r.until || ""); window.dispatchEvent(new Event("cv-plan")); } catch (e) {} }
  async function joinKey(k) { const id = await rest("rpc/join_with_key", { method: "POST", body: JSON.stringify({ k }) }); return id || null; }
  async function say(id, text, myCode) { const r = await rest("base_messages", { method: "POST", headers: { Prefer: "return=representation" }, body: JSON.stringify({ base_id: id, user_id: S.uid, code: myCode, text }) }); const m = r && r[0]; if (m) (S.msgs[id] = S.msgs[id] || []).push(m); return m; }
  async function newMessages(id, afterId) {
    const rows = await rest("base_messages?select=id,base_id,code,text,at&base_id=eq." + q(id) + "&id=gt." + (afterId || 0) + "&order=id.asc&limit=100");
    (rows || []).forEach((m) => { const L = (S.msgs[id] = S.msgs[id] || []); if (!L.some((x) => x.id === m.id)) L.push(m); });
    return (rows || []).map((m) => ({ id: m.id, from: m.code, text: m.text, at: m.at }));
  }
  // threads (owner, 9 Dec 2026): Reddit-style posts in a base, with comments and upvotes
  async function threads(id) {
    // 10 Dec: photos in threads (the pics column comes with section 11 of run-next.sql; until it's there, threads load without photos)
    const withPics = (path, cols) => rest(path.replace("SEL", cols + ",pics")).catch(() => rest(path.replace("SEL", cols)));
    const [t, c, v, pv] = await Promise.all([withPics("base_threads?select=SEL&base_id=eq." + q(id) + "&order=at.desc&limit=200", "id,base_id,code,title,body,at,kind,options"),
      withPics("thread_comments?select=SEL&base_id=eq." + q(id) + "&order=at.asc&limit=2000", "id,thread_id,code,text,at"), rest("thread_votes?select=thread_id,code&base_id=eq." + q(id) + "&limit=5000"),
      rest("poll_votes?select=thread_id,code,choice&base_id=eq." + q(id) + "&limit=5000").catch(() => [])]);
    return { threads: t || [], comments: c || [], votes: v || [], polls: pv || [] };
  }
  async function upPic(blob) {   // 10 Dec (owner: "not as high res so the files wouldn't be too big"): photos are shrunk on the phone before upload
    const a = await session(); if (!a || !blob) return ""; const path = S.uid + "/threads/" + Date.now().toString(36) + Math.random().toString(36).slice(2, 7) + ".jpg";
    const r = await fetch(SB.url + "/storage/v1/object/gallery/" + path, { method: "POST", headers: { apikey: SB.key, Authorization: "Bearer " + a.access_token, "Content-Type": "image/jpeg" }, body: blob });
    if (!r.ok) throw new Error("photo upload failed (" + r.status + ")"); return SB.url + "/storage/v1/object/public/gallery/" + path;
  }
  async function newThread(id, title, body, myCode, options, pics) { const row = { base_id: id, user_id: S.uid, code: myCode, title, body }; if (options && options.length) { row.kind = "poll"; row.options = options; } if (pics && pics.length) row.pics = pics;
    const post = (x) => rest("base_threads", { method: "POST", headers: { Prefer: "return=representation" }, body: JSON.stringify(x) });
    const r = await post(row).catch((e) => { if (row.pics && /pics/i.test(String(e && e.message))) { delete row.pics; noPics(); return post(row); } throw e; }); return r && r[0]; }
  function noPics() { try { window.dispatchEvent(new CustomEvent("cv-no-pics")); } catch (e) {} }   // before section 11 is run, posts still go up, without photos
  // moderation (owner, 9 Dec 2026)
  async function editThread(tid, title, body) { await rest("base_threads?id=eq." + tid, { method: "PATCH", headers: { Prefer: "return=minimal" }, body: JSON.stringify({ title, body, edited_at: new Date().toISOString() }) }); }
  async function deleteThread(tid) { await rest("base_threads?id=eq." + tid, { method: "DELETE" }); }
  async function editComment(cid, text) { await rest("thread_comments?id=eq." + cid, { method: "PATCH", headers: { Prefer: "return=minimal" }, body: JSON.stringify({ text, edited_at: new Date().toISOString() }) }); }
  async function deleteComment(cid) { await rest("thread_comments?id=eq." + cid, { method: "DELETE" }); }
  async function setRole(id, code, role) { const u = uidFor(code); if (!u) throw new Error("no such person"); await rest("base_members?base_id=eq." + q(id) + "&user_id=eq." + u, { method: "PATCH", headers: { Prefer: "return=minimal" }, body: JSON.stringify({ role }) });
    S.members.forEach((m) => { if (m.base_id === id && m.user_id === u) m.role = role; }); }
  async function removeMember(id, code) { const u = uidFor(code); if (!u) throw new Error("no such person"); await rest("base_members?base_id=eq." + q(id) + "&user_id=eq." + u, { method: "DELETE" }); S.members = S.members.filter((m) => !(m.base_id === id && m.user_id === u)); }
  async function ban(id, code) { const u = uidFor(code); if (!u) throw new Error("no such person"); await rest("base_bans", { method: "POST", headers: { Prefer: "resolution=ignore-duplicates,return=minimal" }, body: JSON.stringify({ base_id: id, user_id: u, code, by_id: S.uid }) }); await removeMember(id, code).catch(() => {}); }
  async function unban(id, code) { const u = uidFor(code); if (!u) throw new Error("no such person"); await rest("base_bans?base_id=eq." + q(id) + "&user_id=eq." + u, { method: "DELETE" }); }
  async function bans(id) { const r = await rest("base_bans?select=code,user_id,at&base_id=eq." + q(id)).catch(() => []); return (r || []).map((x) => x.code || codeOf(x.user_id)); }
  async function pollVote(id, threadId, myCode, choice) {
    await rest("poll_votes?thread_id=eq." + threadId + "&user_id=eq." + S.uid, { method: "DELETE" });
    await rest("poll_votes", { method: "POST", headers: { Prefer: "return=minimal" }, body: JSON.stringify({ base_id: id, thread_id: threadId, user_id: S.uid, code: myCode, choice }) });
  }
  async function comment(id, threadId, text, myCode, pics) { const row = { base_id: id, thread_id: threadId, user_id: S.uid, code: myCode, text }; if (pics && pics.length) row.pics = pics;
    const post = (x) => rest("thread_comments", { method: "POST", headers: { Prefer: "return=representation" }, body: JSON.stringify(x) });
    const r = await post(row).catch((e) => { if (row.pics && /pics/i.test(String(e && e.message))) { delete row.pics; noPics(); return post(row); } throw e; }); return r && r[0]; }
  async function vote(id, threadId, myCode, on) {
    if (on) await rest("thread_votes", { method: "POST", headers: { Prefer: "resolution=ignore-duplicates,return=minimal" }, body: JSON.stringify({ base_id: id, thread_id: threadId, user_id: S.uid, code: myCode }) });
    else await rest("thread_votes?thread_id=eq." + threadId + "&user_id=eq." + S.uid, { method: "DELETE" });
  }
  async function dm(code, text) { const u = uidFor(code); if (!u) throw new Error("no such person"); const r = await rest("dms", { method: "POST", headers: { Prefer: "return=representation" }, body: JSON.stringify({ from_id: S.uid, to_id: u, text }) }); if (r && r[0]) S.dms.push(r[0]); if (window.cvPush) setTimeout(() => window.cvPush.ask("dm"), 800); }
  async function newDms() {
    const last = S.dms.reduce((n, m) => Math.max(n, m.id), 0);
    const rows = await rest("dms?select=id,from_id,to_id,text,at&id=gt." + last + "&order=id.asc&limit=100"); (rows || []).forEach((m) => S.dms.push(m)); return (rows || []).length;
  }
  async function showcaseOf(code) {   // someone's shared slabs (front and back pictures live in the public gallery folder)
    const p = S.byCode[code]; if (!p) return null;
    let list = null; try { list = await rest("rpc/vault_of", { method: "POST", body: JSON.stringify({ p: p.user_id }) }); } catch (e) {}   // 12 Dec: only if you may see it (section 19)
    if (list == null) { const rows = await rest("people?select=showcase&user_id=eq." + p.user_id); list = rows && rows[0] && rows[0].showcase; }
    return (list || []).map((x) => ({ ...x, back: x.back || x.front }));   // a slab shared without a back photo shows its front on both sides
  }
  async function publishShowcase(list) {   // [{id, name, sub, grader, grade, cert, front: Blob|url, back: Blob|url}]
    if (!S.on || !list) return;
    const a = await session(); if (!a) return;
    const shrink = async (src, h) => {   // a smaller JPEG copy, so the shared vault stays light
      if (!src) return null; const url = src instanceof Blob ? URL.createObjectURL(src) : src;
      try { const i = await new Promise((ok, no) => { const im = new Image(); im.crossOrigin = "anonymous"; im.onload = () => ok(im); im.onerror = no; im.src = url; });
        const k = Math.min(1, h / i.naturalHeight), c = document.createElement("canvas"); c.width = Math.round(i.naturalWidth * k); c.height = Math.round(i.naturalHeight * k); c.getContext("2d").drawImage(i, 0, 0, c.width, c.height);
        return await new Promise((ok) => c.toBlob(ok, "image/jpeg", 0.84)); } catch (e) { return null; } finally { if (src instanceof Blob) URL.revokeObjectURL(url); }
    };
    const up = async (blob, name) => {
      if (!blob) return ""; const path = S.uid + "/show/" + name + ".jpg";
      const r = await fetch(SB.url + "/storage/v1/object/gallery/" + path, { method: "POST", headers: { apikey: SB.key, Authorization: "Bearer " + a.access_token, "Content-Type": "image/jpeg" }, body: blob });
      return r.ok || r.status === 409 || r.status === 400 ? SB.url + "/storage/v1/object/public/gallery/" + path : "";
    };
    const done = jget("cv.soc.show", {}), out = [];
    for (const s of list.slice(0, 24)) {
      const sig = s.id + ":" + (s.sig || "");
      if (!done[sig]) { const f = await up(await shrink(s.front, 900), s.id.replace(/[^a-z0-9_-]/gi, "") + "-" + Date.now().toString(36) + "-f"); const b = await up(await shrink(s.back, 700), s.id.replace(/[^a-z0-9_-]/gi, "") + "-" + Date.now().toString(36) + "-b"); if (!f) continue; done[sig] = { f, b }; }
      const lite = (f) => f ? { mode: f.mode || 1, pattern: f.pattern, ...(f.patternIndex != null ? { patternIndex: f.patternIndex } : {}), strength: f.strength, rect: (f.mask && f.mask.rect) || f.rect, ...(f.card ? { card: f.card } : {}) } : undefined;   // pattern and place only: friends' phones trace the map themselves
      out.push({ id: s.id, name: s.name || "Slab", sub: s.sub || "", front: done[sig].f, back: done[sig].b || "", info: { grader: s.grader || "", grade: s.grade || "", cert: s.cert || "" }, ...(s.foil && (s.foil.front || s.foil.back) ? { foil: { front: lite(s.foil.front), back: lite(s.foil.back) } } : {}) });
    }
    jset("cv.soc.show", done);
    const sh = JSON.stringify(out).length + ":" + out.map((x) => x.id).join(","); if (jget("cv.soc.showsig", "") === sh) return;
    await rest("people?user_id=eq." + S.uid, { method: "PATCH", headers: { Prefer: "return=minimal" }, body: JSON.stringify({ showcase: out, slabs: out.length, thumbs: out.slice(0, 3).map((x) => x.front) }) });
    jset("cv.soc.showsig", sh);
  }

  // ---- your shared vault and card go up from whichever page you open (not just Code Base)
  const idbAll = () => new Promise((res) => { try { const r = indexedDB.open("codevault-ar", 1); r.onupgradeneeded = () => r.result.createObjectStore("slabs", { keyPath: "id" });
    r.onsuccess = () => { try { const q2 = r.result.transaction("slabs", "readonly").objectStore("slabs").getAll(); q2.onsuccess = () => res(q2.result || []); q2.onerror = () => res([]); } catch (e) { res([]); } }; r.onerror = () => res([]); } catch (e) { res([]); } });
  let pubRun = null;
  function autoPublish() {
    if (pubRun) return pubRun;
    pubRun = (async () => {
      const me = jget("cv.social.me", {}); if (!S.on || !me.code) return;
      await publishMe(me, { allows: jget("cv.social.dmallow", []) });
      const list = [];
      if (false) try {   // (owner mode removed 11 Dec 2026)
        const hid = jget("cvar.hidden", []), j = await (await fetch("slabs.json", { cache: "no-cache" })).json();
        j.filter((x) => !x.grail && !hid.includes(x.id)).forEach((x) => { const i = x.info || {}; list.push({ id: x.id, name: x.name, sub: x.sub || "", grader: i.grader, grade: i.grade, cert: i.cert, front: x.front, back: x.back, sig: "app", foil: x.foil }); });
      } catch (e) {}
      (await idbAll()).forEach((x) => { const i = x.info || {}; list.push({ id: x.id, name: x.name || "My slab", sub: x.set || "", grader: i.grader || x.grader, grade: i.grade || x.grade, cert: i.cert || x.cert, front: x.front, back: x.back, sig: String((x.front && x.front.size) || "") + "-" + String((x.back && x.back.size) || ""), foil: x.foil }); });   // with its checked holo, so friends see the same foil
      await publishShowcase(list);
    })().catch(() => {}).finally(() => setTimeout(() => (pubRun = null), 30000));
    return pubRun;
  }

  // ---- new messages: a dot on Code Base, a little banner, and the app badge
  const dmRead = () => jget("cv.soc.dmread", {});
  const markDmRead = (code) => { const r = dmRead(); r[code] = new Date().toISOString(); jset("cv.soc.dmread", r); };
  const unreadDms = () => { const r = dmRead(); return S.dms.filter((m) => m.to_id === S.uid && m.at > (r[codeOf(m.from_id)] || "")); };
  const unreadDmFrom = (code) => unreadDms().filter((m) => codeOf(m.from_id) === code).length;
  function unreadBase() {
    const me = jget("cv.social.me", {}).code || ""; let n = 0, last = null;
    Object.entries(S.msgs).forEach(([id, L]) => { if (jget("cv.social.notify." + id, true) === null) return; const rd = jget("cv.social.read." + id, ""); L.forEach((m) => { if (m.code !== me && m.at > rd) { n++; if (!last || m.at > last.at) last = { ...m, base: id }; } }); });
    return { n, last };
  }
  function banner(text, href) {
    if (!document.body) return; let b = document.getElementById("cvBanner");
    if (!b) { b = document.createElement("a"); b.id = "cvBanner"; b.style.cssText = "position:fixed;left:12px;right:12px;top:calc(env(safe-area-inset-top,0px) + 10px);z-index:9999;display:block;padding:12px 16px;border-radius:16px;background:#111;color:#fff;font:600 14px/1.35 Poppins,sans-serif;text-decoration:none;box-shadow:0 10px 30px rgba(0,0,0,.3);transform:translateY(calc(-100% - 40px - env(safe-area-inset-top,0px)));opacity:0;visibility:hidden;transition:transform .3s,opacity .3s,visibility 0s .3s"; document.body.append(b); }
    b.textContent = text; b.href = href; requestAnimationFrame(() => { b.style.transition = "transform .3s,opacity .3s"; b.style.visibility = "visible"; b.style.opacity = "1"; b.style.transform = "none"; });
    // 16 Dec 2026 (owner: "The message doesn't disappear fully"): slides fully past the notch and the status bar, fades out and is hidden
    clearTimeout(banner.t); banner.t = setTimeout(() => { b.style.transition = "transform .3s,opacity .3s,visibility 0s .3s"; b.style.transform = "translateY(calc(-100% - 40px - env(safe-area-inset-top,0px)))"; b.style.opacity = "0"; b.style.visibility = "hidden"; }, 4500);
  }
  function notifyCheck() {
    if (!S.on) return 0;
    const dms = unreadDms(), bs = unreadBase(), n = dms.length + bs.n;
    document.querySelectorAll('a[href="hub.html"], #tCodebase').forEach((t) => t.classList.toggle("has", n > 0));
    try { if (navigator.setAppBadge) n ? navigator.setAppBadge(n) : navigator.clearAppBadge(); } catch (e) {}
    const seen = jget("cv.soc.seen", { dm: 0, base: "" }), h = location.hash;
    const newDm = dms.filter((m) => m.id > seen.dm).pop();
    // someone new added you to their crew: a banner once (the first time this phone looks, everyone already there counts as seen)
    const fans = S.follows.filter((f) => f.followee === S.uid && f.follower !== S.uid).map((f) => f.follower), seenF = jget("cv.soc.seenFans", null);
    const newFan = seenF ? fans.find((u) => !seenF.includes(u) && codeOf(u)) : null; if (!seenF) jset("cv.soc.seenFans", fans);
    if (!jget("cv.welcome.seen", false) && h !== "#welcome") { banner("👋 Welcome to Code Vault! A message from us is waiting · tap to read", "hub.html#welcome"); jset("cv.welcome.seen", true); }   // 16 Dec 2026 (owner)
    else if (newDm && h !== "#dm/" + codeOf(newDm.from_id)) banner("💬 @" + codeOf(newDm.from_id) + ": " + newDm.text.slice(0, 80), "hub.html#dm/" + codeOf(newDm.from_id));
    else if (newFan) { banner("👋 @" + codeOf(newFan) + " added you to their crew · tap to see their vault", "hub.html#@" + codeOf(newFan)); jset("cv.soc.seenFans", [...seenF, newFan]); }   // 16 Dec 2026 (owner: "Notify them whenever someone adds them as a crew")
    else if (bs.last && bs.last.at > seen.base && h !== "#b/" + bs.last.base) { const b = S.bases.find((x) => x.id === bs.last.base); banner("💬 " + (b ? b.name : "Your base") + " · @" + bs.last.code + ": " + bs.last.text.slice(0, 70), "hub.html#b/" + bs.last.base); }
    jset("cv.soc.seen", { dm: Math.max(seen.dm, ...dms.map((m) => m.id), 0), base: bs.last && bs.last.at > seen.base ? bs.last.at : seen.base });
    return n;
  }
  if (!window.CV_SOCIAL_MANUAL) {   // display case and AR pages: catch up quietly, publish your vault, and keep an eye out for messages
    const tick = async () => { if (document.hidden) return; await load(); notifyCheck(); };
    setTimeout(async () => { await load(); autoPublish(); notifyCheck(); }, 1500);
    setInterval(tick, 20000);
  }

  // Report and delete account (owner, 11 Dec 2026: Apple needs both before review; Supabase section 13)
  async function report(kind, target, code, reason, text) { await rest("reports", { method: "POST", headers: { Prefer: "return=minimal" }, body: JSON.stringify({ kind, target: String(target || ""), about_code: code || null, reason, excerpt: String(text || "").slice(0, 300) }) }); }
  async function deleteMe() { await rest("rpc/delete_my_account", { method: "POST", body: "{}" }); }
  // 16 Dec 2026 (owner): each member's plan (creator / unlimited / plus) for profile badges; section 21. Missing function: no badges
  const planCache = {};
  async function plansOf(codes) { const need = codes.filter((c) => !(c in planCache)); if (need.length && S.on) { try { const r = await rest("rpc/plans_of", { method: "POST", body: JSON.stringify({ codes: need }) }); need.forEach((c) => (planCache[c] = null)); (r || []).forEach((x) => (planCache[x.code] = x.plan || null)); } catch (e) {} } const out = {}; codes.forEach((c) => (out[c] = planCache[c] || null)); return out; }
  window.CVSocial = { S, load, plansOf, upPic, redeem, myPlan, report, deleteMe, on: () => S.on, uid: () => S.uid, crew, requests, sent, index, bases, myBaseIds, dmWith, dmThreads, iFollow: (c) => iFollow(uidFor(c)), followsMe: (c) => followsMe(uidFor(c)),
    myPlan: () => session().then((a) => { if (!a) return null; S.uid = S.uid || uidOf(a); return myPlan(); }), publishMe, publishShowcase, autoPublish, republish: () => { pubRun = null; return autoPublish(); }, notifyCheck, unreadDms, unreadDmFrom, markDmRead, follow, unfollow, deny, createBase, updateBase, join, leave, joinKey, say, newMessages, dm, newDms, showcaseOf, threads, newThread, comment, vote, pollVote, editThread, deleteThread, editComment, deleteComment, setRole, removeMember, ban, unban, bans };
})();
