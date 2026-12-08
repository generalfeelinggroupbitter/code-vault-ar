/* Paste into javascript_tool on an Alt card page (an /external listing that has "Recent transactions").
   Usage, one call per grade:   await readGrade('8=286')   <- the chip's "grade=pop" text, e.g. '9=232', '9.5=7'
   It clicks the grade chip, opens VIEW ALL, clicks SHOW MORE until gone, reads every row and returns ONE compact line:
     "<n> rows | skipped <k> pending/unpaid/relisted :: YYMMDD:price:VT,..."   V = A(Alt) E(eBay) P(PWCC/Fanatics) G(Goldin) H(Heritage)
     T = a(auction) b(best offer) n(buy now) f(fixed price).   Rows marked Pending/Unpaid/Relisted are NOT in the list.
   Then:  python3 db/tools/ingest_alt.py <card-id> "PSA 8" "<the line after ::>"   (skips rows already saved, +-3 days) */
window.readGrade = async (lab) => {
  const chip = [...document.querySelectorAll('button')].filter(e => (e.innerText || '').trim().replace('\n', '=') === lab).pop();
  if (chip) { chip.click(); await new Promise(r => setTimeout(r, 2500)); }
  let va = [...document.querySelectorAll('*')].find(e => !e.children.length && /^view all$/i.test(e.textContent.trim()));
  if (va && !document.querySelector('[role=dialog]')) { va.click(); await new Promise(r => setTimeout(r, 2500)); }
  for (let k = 0; k < 25; k++) { const s = [...document.querySelectorAll('button,div,span')].find(e => !e.children.length && /^show more$/i.test(e.textContent.trim())); if (!s) break; s.click(); await new Promise(r => setTimeout(r, 1500)); }
  const rows = [];
  document.querySelectorAll('img').forEach(i => { const v = i.alt || ''; if (!/^(Alt|eBay|PWCC.*|Goldin.*|Heritage.*|Fanatics.*|CardHobby.*)$/i.test(v)) return;
    let r = i; for (let n = 0; n < 6 && r; n++) { const t = r.innerText || ''; if (/\$[\d,]+/.test(t) && /20\d\d/.test(t) && t.length < 80) break; r = r.parentElement; } if (!r) return;
    const m = r.innerText.replace(/\n+/g, ' ').trim().match(/(Auction|Best offer|Buy now|Fixed price)\s+([A-Z][a-z]{2} \d{1,2}, \d{4})\s+\$([\d,]+)\s*(.*)$/); if (m) rows.push([v, m[1], m[2], m[3], m[4]]); });
  const seen = new Set(), ok = [], skip = [];
  rows.forEach(r => { const k = r.join('~'); if (seen.has(k)) return; seen.add(k); (r[4] ? skip : ok).push(r); });
  const enc = ok.map(([v, t, d, p]) => { const x = new Date(d + ' UTC'); return String(x.getUTCFullYear() % 100) + String(x.getUTCMonth() + 1).padStart(2, '0') + String(x.getUTCDate()).padStart(2, '0') + ':' + p.replace(/,/g, '') + ':' + ({ Alt: 'A', eBay: 'E' }[v] || (/PWCC|Fanatics/i.test(v) ? 'P' : /Goldin/i.test(v) ? 'G' : /CardHobby/i.test(v) ? 'C' : 'H')) + ({ Auction: 'a', 'Best offer': 'b', 'Buy now': 'n', 'Fixed price': 'f' }[t]); });
  return lab + ': ' + ok.length + ' rows | skipped ' + skip.length + ' pending/unpaid/relisted :: ' + enc.join(',');
};
'readGrade ready'
