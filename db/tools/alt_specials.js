// Specials sweeps (test prints, trophies, staff, prerelease, errors, other languages): load after alt_sweep.js.
// Adds the words that set these cards apart (TEST PRINT, STAFF, TROPHY, language...) to the new card id,
// so a special never shares an id with the normal card. After import run fixmatch so the match words carry them too.
(() => {
  const S = window.cvSw, orig = S.__orig || S.idOf; S.__orig = orig;
  const MARK = [[/ spanish /,'spanish'],[/ french /,'french'],[/ german /,'german'],[/ italian /,'italian'],[/ korean /,'korean'],[/ chinese /,'chinese'],[/ portuguese /,'portuguese'],
    [/test print/,'test-print'],[/ disco /,'disco'],[/make-ready/,'make-ready'],[/matchprint/,'matchprint'],[/no opaque layer/,'no-opaque-layer'],[/spectratech/,'spectratech'],
    [/without text/,'without-text'],[/partial print/,'partial-print'],[/ trophy /,'trophy'],[/ staff /,'staff'],[/ prerelease /,'prerelease'],[/ winner /,'winner'],
    [/ error /,'error'],[/ misprint /,'misprint'],[/ shadowless /,'shadowless'],[/ signed /,'signed'],[/ gold /,'gold'],[/ silver /,'silver'],[/ bronze /,'bronze']];
  S.idOf = (a) => { const r = orig(a); if (!r) return r; const nm = ' ' + String(a.n).toLowerCase().replace(/["“”]/g, '') + ' ';
    const add = MARK.filter(([re]) => re.test(nm)).map(([, w]) => w);
    const parts = r.id.split('-'), tail = []; while (parts.length && /^(\d+|holo|reverse|[a-z]*\d+[a-z]*)$/.test(parts[parts.length - 1])) tail.unshift(parts.pop());
    const seen = new Set(), out = []; for (const w of [...parts, ...add.flatMap((w) => w.split('-'))]) { const k = w.replace(/s$/, ''); if (seen.has(k)) continue; seen.add(k); out.push(w); }
    r.id = [...out, ...tail].join('-'); return r; };
  S.review = () => ({ st: S.status(), ids: (S.built || []).map((g) => g.id + ' (' + Object.keys(g.s).length + ') ' + Object.keys(g.names)[0]), bad: S.badl });
})();
