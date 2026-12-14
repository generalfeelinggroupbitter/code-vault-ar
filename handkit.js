// 14 Dec 2026 (owner: "the hand loader doesn't work when there is no internet"): the hand tracker's files (~17 MB) are kept on
// the phone in the page's own storage (IndexedDB), not only in the service worker. The iPhone app has no service worker
// (Apple only allows one there for "app-bound" sites), so before this it had to download them again every time.
// Once they're stored, AR's hand tracking starts with no internet at all, in the app and on the website.
// cvHand.load() gives { mod, files, model } for HandLandmarker; cvHand.prefetch() quietly stores them ahead of time, once.
(function () {
  const VER = "0.10.14";
  const LOCAL = new URL("vendor/mp/", location.href).href;
  const CDN = "https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@" + VER + "/";
  const MODEL_CDN = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task";
  const OLD = "cv-mp-" + VER;
  let dbp = null;
  function db() {
    if (!dbp) dbp = new Promise((ok, no) => { const r = indexedDB.open("cv-hand", 1); r.onupgradeneeded = () => r.result.createObjectStore("f"); r.onsuccess = () => ok(r.result); r.onerror = () => no(r.error); });
    dbp.catch(() => { dbp = null; });
    return dbp;
  }
  function tx(mode, fn) { return db().then((d) => new Promise((ok, no) => { const t = d.transaction("f", mode), q = fn(t.objectStore("f")); t.oncomplete = () => ok(q && q.result); t.onerror = t.onabort = () => no(t.error); })); }
  const get = (k) => tx("readonly", (s) => s.get(VER + "/" + k)).catch(() => null);
  const put = (k, v) => tx("readwrite", (s) => s.put(v, VER + "/" + k)).catch(() => {});
  const busy = {};
  // one file: from the phone if stored, else from our own site, else the outside site; stored on the phone after download
  function grab(name, outside) {
    if (busy[name]) return busy[name];
    return (busy[name] = (async () => {
      const have = await get(name); if (have && have.byteLength) return have;
      let r = null;
      try { const c = window.caches && (await caches.open(OLD)); r = c ? (await c.match(new URL(LOCAL + name).pathname)) || null : null; } catch (e) { r = null; }   // kept by the website's old store (13 Dec)
      if (!r) try { r = await fetch(LOCAL + name); if (!r.ok) r = null; } catch (e) { r = null; }
      if (!r) { try { r = await fetch(outside); } catch (e) { throw new Error("needs internet the first time"); } if (!r.ok) throw new Error("download " + r.status); }
      const buf = await r.arrayBuffer(); await put(name, buf); return buf;
    })().finally(() => { delete busy[name]; }));
  }
  const url = (buf, type) => URL.createObjectURL(new Blob([buf], { type }));
  let pp = null;
  function parts() { if (!pp) { pp = parts1(); pp.catch(() => { pp = null; }); } return pp; }
  async function parts1() {
    const mod = await import(url(await grab("vision_bundle.mjs", CDN + "vision_bundle.mjs"), "text/javascript"));
    const w = "wasm/vision_wasm_" + ((await mod.FilesetResolver.isSimdSupported()) ? "" : "nosimd_") + "internal";
    return { mod, w };
  }
  async function load() {
    const { mod, w } = await parts();
    const [js, wasm, model] = await Promise.all([grab(w + ".js", CDN + w + ".js"), grab(w + ".wasm", CDN + w + ".wasm"), grab("hand_landmarker.task", MODEL_CDN)]);
    return { mod, files: { wasmLoaderPath: url(js, "text/javascript"), wasmBinaryPath: url(wasm, "application/wasm") }, model: new Uint8Array(model) };
  }
  async function ready() {
    try { const { w } = await parts(); for (const n of [w + ".js", w + ".wasm", "hand_landmarker.task"]) { const v = await get(n); if (!v || !v.byteLength) return false; } } catch (e) { return false; }
    try { if (window.caches) caches.delete(OLD); } catch (e) {}   // all stored here now: the old copy isn't needed
    return true;
  }
  // stores the files one at a time in the background, so AR works later with no internet; skipped once they're stored
  let pre = null;
  function prefetch() {
    if (pre) return pre;
    return (pre = (async () => {
      if (await ready()) return true;
      const { w } = await parts();
      await grab(w + ".js", CDN + w + ".js"); await grab(w + ".wasm", CDN + w + ".wasm"); await grab("hand_landmarker.task", MODEL_CDN);
      return ready();
    })().catch(() => { pre = null; return false; }));
  }
  window.cvHand = { load, prefetch, ready };
  // 25 s after a page opens (once it's quiet), store the files if they aren't stored yet. One file at a time, nothing else waits on it.
  if (!/[?&]nohandprefetch=1/.test(location.search)) setTimeout(() => {
    const go = () => { if (document.visibilityState === "visible" && navigator.onLine !== false) prefetch(); };
    if (window.requestIdleCallback) requestIdleCallback(go, { timeout: 5000 }); else go();
  }, 25000);
})();
