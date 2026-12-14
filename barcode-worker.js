// 14 Dec 2026 (owner: "I need a faster scanner"): reading the slab's barcode runs here, beside the page, instead of on the page
// itself. On iPhone it used to freeze the camera picture for a moment several times a second while it searched each frame.
// The barcode library is served from our own site, so it also works with no internet.
importScripts("lib/zxing-0.21.3.min.js");
const Z = self.ZXing, hints = new Map();
hints.set(Z.DecodeHintType.POSSIBLE_FORMATS, [Z.BarcodeFormat.CODE_128, Z.BarcodeFormat.CODE_39, Z.BarcodeFormat.QR_CODE]);
hints.set(Z.DecodeHintType.TRY_HARDER, true);
const reader = new Z.MultiFormatReader(); reader.setHints(hints);
self.onmessage = (e) => {
  const { id, w, h, buf } = e.data; let text = null;
  try {
    const d = new Uint8ClampedArray(buf), lum = new Uint8ClampedArray(w * h);
    for (let i = 0, j = 0; i < lum.length; i++, j += 4) lum[i] = (d[j] * 77 + d[j + 1] * 150 + d[j + 2] * 29) >> 8;
    text = reader.decode(new Z.BinaryBitmap(new Z.HybridBinarizer(new Z.RGBLuminanceSource(lum, w, h)))).getText();
  } catch (err) { text = null; } finally { reader.reset(); }
  self.postMessage({ id, text });
};
self.postMessage({ ready: true });
