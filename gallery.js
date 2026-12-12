/* Code Vault gallery: AR photos people post, with where they took them ("Tokyo 🇯🇵").
   Kept on this phone (IndexedDB) and, when signed in and Supabase is set up, posted to the public "gallery" bucket + "posts" table so others see them on your profile. */
(function () {
  const SB = window.CV_SUPABASE || null;
  const db = () => new Promise((res, rej) => { const r = indexedDB.open("codevault-gallery", 1); r.onupgradeneeded = () => r.result.createObjectStore("posts", { keyPath: "id" }); r.onsuccess = () => res(r.result); r.onerror = () => rej(r.error); });
  const all = async () => { const d = await db(); return new Promise((res) => { const q = d.transaction("posts", "readonly").objectStore("posts").getAll(); q.onsuccess = () => res((q.result || []).sort((a, b) => b.at - a.at)); q.onerror = () => res([]); }); };
  const put = async (v) => { const d = await db(); return new Promise((res, rej) => { const t = d.transaction("posts", "readwrite"); t.objectStore("posts").put(v); t.oncomplete = res; t.onerror = () => rej(t.error); }); };
  const del = async (id) => { const d = await db(); return new Promise((res) => { const t = d.transaction("posts", "readwrite"); t.objectStore("posts").delete(id); t.oncomplete = res; t.onerror = res; }); };
  const auth = () => { try { return JSON.parse(localStorage.getItem("cv.auth") || "null"); } catch (e) { return null; } };
  const me = () => { try { return JSON.parse(localStorage.getItem("cv.social.me") || "{}"); } catch (e) { return {}; } };
  const uidOf = (a) => a.uid || (() => { try { return JSON.parse(atob(a.access_token.split(".")[1].replace(/-/g, "+").replace(/_/g, "/"))).sub; } catch (e) { return null; } })();

  async function shrink(blob, max) {   // photos go up at 2048px on the long side (13 Dec; was 1280)
    const img = await new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = URL.createObjectURL(blob); });
    const k = Math.min(1, max / Math.max(img.naturalWidth, img.naturalHeight)), c = document.createElement("canvas"); c.width = Math.round(img.naturalWidth * k); c.height = Math.round(img.naturalHeight * k);
    c.getContext("2d").drawImage(img, 0, 0, c.width, c.height); URL.revokeObjectURL(img.src);
    return new Promise((res) => c.toBlob(res, "image/jpeg", 0.85));
  }
  async function upload(post) {
    const a = auth(), m = me(); if (!SB || !a || !m.code) return false;
    try {
      const uid = uidOf(a), path = uid + "/" + post.id + ".jpg";
      const r = await fetch(SB.url + "/storage/v1/object/gallery/" + path, { method: "POST", headers: { apikey: SB.key, Authorization: "Bearer " + a.access_token, "Content-Type": "image/jpeg", "x-upsert": "true" }, body: post.blob });
      if (!r.ok) return false;
      const r2 = await fetch(SB.url + "/rest/v1/posts", { method: "POST", headers: { apikey: SB.key, Authorization: "Bearer " + a.access_token, "Content-Type": "application/json", Prefer: "return=minimal" }, body: JSON.stringify({ id: post.id, code: m.code, place: post.place || "", path, slab: post.slab || "" }) });
      return r2.ok;
    } catch (e) { return false; }
  }
  async function add(blob, place, slab) {
    const small = await shrink(blob, 2048).catch(() => blob);   // 13 Dec: 2048 px (was 1280) so AR photos stay sharp full screen
    const post = { id: (crypto.randomUUID ? crypto.randomUUID() : String(Date.now())), blob: small, place: String(place || "").trim().slice(0, 60), slab: slab || "", at: Date.now(), up: false };
    await put(post); post.up = await upload(post); if (post.up) await put(post);
    return post;
  }
  async function mine() { return (await all()).map((p) => ({ id: p.id, url: URL.createObjectURL(p.blob), place: p.place, caption: p.caption || "", at: p.at, slab: p.slab, mine: true })); }
  async function describe(id, caption, place) {   // add or change a photo's description (and place) any time later
    const d = await db(); const p = await new Promise((res) => { const q = d.transaction("posts", "readonly").objectStore("posts").get(id); q.onsuccess = () => res(q.result); q.onerror = () => res(null); });
    if (!p) return false; p.caption = String(caption || "").slice(0, 300); if (place != null) p.place = String(place).slice(0, 60); await put(p);
    const a = auth(); if (SB && a && p.up) try { await fetch(SB.url + "/rest/v1/posts?id=eq." + encodeURIComponent(id), { method: "PATCH", headers: { apikey: SB.key, Authorization: "Bearer " + a.access_token, "Content-Type": "application/json", Prefer: "return=minimal" }, body: JSON.stringify({ caption: p.caption, place: p.place }) }); } catch (e) {}
    return true;
  }
  async function remove(id) {
    await del(id); const a = auth();
    if (SB && a) try { await fetch(SB.url + "/rest/v1/posts?id=eq." + encodeURIComponent(id), { method: "DELETE", headers: { apikey: SB.key, Authorization: "Bearer " + a.access_token } }); } catch (e) {}
  }
  async function of(code) {   // someone's posted photos, newest first
    if (!SB || !code) return [];
    try { const q = (cols) => fetch(SB.url + "/rest/v1/posts?select=" + cols + "&code=eq." + encodeURIComponent(code) + "&order=created_at.desc&limit=40", { headers: { apikey: SB.key } });
      let r = await q("id,place,caption,path,slab,created_at"); if (!r.ok) r = await q("id,place,path,slab,created_at");   // before descriptions were set up
      if (!r.ok) return []; return (await r.json()).map((p) => ({ id: p.id, url: SB.url + "/storage/v1/object/public/gallery/" + p.path, place: p.place, caption: p.caption || "", at: Date.parse(p.created_at), slab: p.slab })); } catch (e) { return []; }
  }
  async function retry() { for (const p of await all()) if (!p.up && await upload(p)) { p.up = true; await put(p); } }   // posts made before Supabase was ready go up later
  window.CVGallery = { add, mine, of, remove, retry, describe };
  if (auth()) setTimeout(() => retry().catch(() => {}), 6000);
})();
