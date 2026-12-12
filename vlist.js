/* Vendor list: the slabs a vendor is selling, kept on this phone (cv.vlist). Used by the display case, the AR view and list.html. */
(function () {
  const K = "cv.vlist", PK = "cv.vlist.pct", HK = "cv.vlist.history", PCTS = [70, 75, 80, 85, 90, 95];
  const read = () => { try { const v = JSON.parse(localStorage.getItem(K) || "[]"); return Array.isArray(v) ? v : []; } catch (e) { return []; } };
  const write = (a) => { try { localStorage.setItem(K, JSON.stringify(a)); return true; } catch (e) { return false; } };
  const slim = (sales) => (sales || []).filter((x) => x && x.usd > 0 && !x.x).sort((a, b) => String(b.d).localeCompare(String(a.d))).slice(0, 40).map((x) => ({ d: x.d, usd: x.usd, g: x.g, v: x.v }));
  const thumb = (src, h) => new Promise((res) => {
    if (!src) return res("");
    if (typeof Blob !== "undefined" && src instanceof Blob) {   // 12 Dec: a saved photo itself (the iPhone app can't always open its link)
      const fr = new FileReader(); fr.onload = () => thumb(fr.result, h).then(res); fr.onerror = () => res(""); fr.readAsDataURL(src); return; } h = h || 240; const i = new Image(); i.crossOrigin = "anonymous";
    i.onload = () => { try { const s = Math.min(1, h / i.naturalHeight), c = document.createElement("canvas"); c.width = Math.round(i.naturalWidth * s); c.height = Math.round(i.naturalHeight * s); c.getContext("2d").drawImage(i, 0, 0, c.width, c.height); res(c.toDataURL("image/jpeg", 0.8)); } catch (e) { res(typeof src === "string" && !/^blob:/.test(src) ? src : ""); } };
    i.onerror = () => res(""); i.src = src;
  });
  const api = {
    PCTS, slim, thumb, all: read, count: () => read().length, has: (id) => read().some((x) => x.id === id),
    defaultPct: () => { try { const p = parseInt(localStorage.getItem(PK), 10); return PCTS.includes(p) ? p : 80; } catch (e) { return 80; } },
    setDefaultPct: (p) => { try { localStorage.setItem(PK, String(p)); } catch (e) {} },
    add: (it) => { const a = read(); if (a.some((x) => x.id === it.id)) return "exists"; a.push({ pct: null, price: null, added: Date.now(), ...it, sales: slim(it.sales) }); return write(a) ? "added" : "full"; },
    set: (id, patch) => { const a = read(), i = a.findIndex((x) => x.id === id); if (i < 0) return; a[i] = { ...a[i], ...patch }; write(a); },
    remove: (id) => write(read().filter((x) => x.id !== id)),
    clear: () => write([]),
    /* 12 Dec 2026 (owner: "a history tab ... people can see what they have bought after they have pressed save"):
       a saved deal = the invoice at that moment, kept on this phone (cv.vlist.history), newest first. */
    history: () => { try { const v = JSON.parse(localStorage.getItem(HK) || "[]"); return Array.isArray(v) ? v : []; } catch (e) { return []; } },
    saveDeal: async (deal) => {
      const items = await Promise.all(deal.items.map(async (x) => ({ ...x, photo: x.photo ? await thumb(x.photo, 120) : "" })));
      const d = { id: "d" + Date.now(), at: Date.now(), ...deal, items }, h = api.history(); h.unshift(d);
      try { localStorage.setItem(HK, JSON.stringify(h)); return d; } catch (e) {}
      d.items = d.items.map((x) => ({ ...x, photo: "" }));   // phone storage full: keep the deal without its photos
      try { localStorage.setItem(HK, JSON.stringify(h)); return d; } catch (e) { return null; }
    },
    removeDeal: (id) => { try { localStorage.setItem(HK, JSON.stringify(api.history().filter((x) => x.id !== id))); } catch (e) {} },
    /* A button for the Market tab: adds this slab to the vendor list. get() returns {id, name, grader, grade, cert, src, sales, pop}. */
    button: (box, get) => {
      const it = get(); if (!it || !it.id) return; const b = document.createElement("button"); b.type = "button"; b.className = "vladd";
      const draw = () => { const on = api.has(it.id); b.textContent = on ? "✓ On your vendor list · open" : "＋ Add to vendor list"; b.setAttribute("aria-pressed", String(on)); };
      b.addEventListener("click", async (e) => { e.stopPropagation(); if (api.has(it.id)) { location.href = (window.cvFresh ? cvFresh("list.html") : "list.html"); return; } b.disabled = true; b.textContent = "Adding…";
        const photo = await thumb(it.src); const r = api.add({ id: it.id, name: it.name, grader: it.grader, grade: it.grade, cert: it.cert, photo, sales: it.sales, pop: it.pop }); b.disabled = false; draw();
        if (r === "full") b.textContent = "Phone storage is full"; });
      draw(); box.append(b);
    }
  };
  window.CVList = api;
  if (!document.getElementById("vlcss")) { const s = document.createElement("style"); s.id = "vlcss"; s.textContent = ".vladd { display: block; width: 100%; margin: 8px 0 4px; padding: 11px 14px; border: 0; border-radius: 14px; background: #e80012; color: #fff; font: 800 13px Poppins, sans-serif; cursor: pointer; } .vladd[aria-pressed=true] { background: #1e8e3e; }"; (document.head || document.documentElement).append(s); }
})();
