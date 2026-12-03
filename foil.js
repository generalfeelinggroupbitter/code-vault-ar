/* Holo for every slab: a slab added in the app (or shared by a friend) gets its foil pattern from the words on its label,
   the same patterns the app's own slabs use. Hand-set foil always wins; this only fills in what's missing.
   CVAutoFoil(labelText, grader) → { front: { mode, pattern, strength, rect, noTrace? } } or null for a non-holo card. */
(function () {
  const CARD = { PSA: [0.10, 0.245, 0.90, 0.95], CGC: [0.121, 0.292, 0.895, 0.937], BGS: [0.10, 0.27, 0.90, 0.94], TAG: [0.10, 0.25, 0.90, 0.95] };
  const box = (g) => CARD[String(g || "").toUpperCase()] || CARD.PSA;
  // where the artwork sits on a standard card, and the whole card face
  const art = (g) => { const [x0, y0, x1, y1] = box(g), w = x1 - x0, h = y1 - y0; return [+(x0 + w * 0.085).toFixed(3), +(y0 + h * 0.1).toFixed(3), +(x1 - w * 0.085).toFixed(3), +(y0 + h * 0.53).toFixed(3)]; };
  const face = (g) => { const [x0, y0, x1, y1] = box(g), w = x1 - x0, h = y1 - y0; return [+(x0 + w * 0.03).toFixed(3), +(y0 + h * 0.03).toFixed(3), +(x1 - w * 0.03).toFixed(3), +(y1 - h * 0.03).toFixed(3)]; };
  const has = (t, re) => re.test(t);
  window.CVAutoFoil = function (label, grader) {
    const t = " " + String(label || "").toUpperCase().replace(/[^A-Z0-9.]+/g, " ") + " ";
    if (has(t, / NON HOLO | NON-HOLO /)) return null;
    const f = (pattern, where, strength, noTrace) => ({ front: { mode: 1, pattern, strength, rect: where === "face" ? face(grader) : art(grader), auto: true, ...(noTrace ? { noTrace: true } : {}) } });
    if (has(t, / SPECTRATECH | UV COATED /)) return f("spectratech", "art", 0.85);
    if (has(t, / DISCO /)) return f("disco", "face", 0.9, true);
    if (has(t, / COSMOS /)) return f("cosmos", "art", 0.95);
    if (has(t, / REV\.? ?FOIL | REVERSE | REV\.? ?HOLO /)) return f("reverse_sheen", "face", 0.7, true);
    if (has(t, / RAINBOW /)) return f("rainbow_rare", "face", 0.9, true);
    if (has(t, / GOLD STAR /)) return f("galaxy", "art", 1);
    if (has(t, / GOLD | SECRET /) && has(t, / FULL ART | SECRET | HYPER /)) return f("gold", "face", 0.9, true);
    if (has(t, / FULL ART | ALT ART | ALTERNATE ART | ILLUSTRATION RARE | SPECIAL ART | SIR | SAR | AR | CHR | CSR | TRAINER GALLERY | ETCHED | VMAX | VSTAR | V MAX | V STAR | GX | TAG TEAM | EX FULL /)) return f("etched", "face", 0.9, true);
    if (has(t, / SHINING | CRYSTAL | STAR HOLO | PRISM /)) return f("galaxy", "art", 1);
    if (has(t, / HOLO | FOIL | HOLOFOIL | HOLOGRAPHIC /)) {
      if (has(t, / NEO | GENESIS | DISCOVERY | REVELATION | DESTINY /)) return f("confetti", "art", 0.95);
      if (has(t, / BASE | JUNGLE | FOSSIL | ROCKET | GYM | 1999 | 2000 /)) return f("classic", "art", 1);
      return f("classic", "art", 0.95);
    }
    if (has(t, / V /) || (has(t, / EX /) && has(t, / 20(1|2)\d /))) return f("etched", "face", 0.8, true);   // modern V and ex cards are foil all over (the 2003-07 "EX" sets are not)   // modern ultra rares are foil all over
    return null;
  };
})();
