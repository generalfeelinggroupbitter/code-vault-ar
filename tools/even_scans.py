"""Even out slab scans: white balance from the slab label, levels, gentle saturation match."""
import sys, numpy as np
from PIL import Image
def even(im, target_sat=0.30):
    a = np.asarray(im.convert('RGB')).astype(np.float32) / 255
    H, W, _ = a.shape
    top = a[: int(H * 0.2)].reshape(-1, 3)
    mx, mn = top.max(1), top.min(1); lum = top.mean(1)
    neutral = top[(lum > np.percentile(lum, 70)) & ((mx - mn) < 0.12)]
    if len(neutral) > 200:
        ref = neutral.mean(0); a = a * (ref.mean() / np.maximum(ref, 1e-3))   # label whites become neutral
    l = a.mean(2)
    lo, hi = np.percentile(l, 1.0), np.percentile(l, 99.3)
    a = (a - lo) / max(hi - lo, 1e-3) * (0.965 - 0.035) + 0.035           # same black and white points everywhere
    l = a.mean(2, keepdims=True)
    sat = (a.max(2) - a.min(2)).mean()
    k = float(np.clip((target_sat / max(sat, 1e-3)) ** 0.6, 0.8, 1.25))   # nudge colour strength toward the same level
    a = l + (a - l) * k
    return Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)), k
if __name__ == "__main__":
    for f in sys.argv[1:]:
        im = Image.open(f); out, k = even(im); out.save(f, quality=92); print(f, round(k, 2))
