"""Must-read text check on a direction frame (the v3 reviewers' measure): glyph mask = pixels inside the text's
projected box brighter than a threshold (cream text on darker ground), core = mask eroded 2 px (median L), ring =
2-6 px outside the glyphs (95th percentile L), ratio = (Lcore+0.05)/(Lring+0.05); halo check: ring median against the
6-14 px band beyond it (a dark patch round the words shows as ring/band < 0.92). Also writes the 480 px and 390 px
copies. usage: python3 dmeasure.py IMAGE x0 y0 x1 y1 [threshold]   (box in 1920x1080 px)"""
import sys
import json
import numpy as np
from PIL import Image, ImageFilter


def lum(im):
    c = np.asarray(im.convert('RGB')).astype(np.float32) / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]


def measure(p, box, th=None):
    im = Image.open(p)
    x0, y0, x1, y1 = box
    pad = 16
    X0, Y0, X1, Y1 = max(0, x0 - pad), max(0, y0 - pad), min(im.width, x1 + pad), min(im.height, y1 + pad)
    Lf = lum(im)
    L = Lf[Y0:Y1, X0:X1]
    inner = np.zeros_like(L, bool)
    inner[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0] = True
    if th is None:
        th = 0.55 * float(np.percentile(L[inner], 99.5))
    m = ((L > th) & inner).astype(np.uint8) * 255
    M = Image.fromarray(m)
    core = np.asarray(M.filter(ImageFilter.MinFilter(5))) > 0
    d2 = np.asarray(M.filter(ImageFilter.MaxFilter(5))) > 0
    d6 = np.asarray(M.filter(ImageFilter.MaxFilter(13))) > 0
    d14 = np.asarray(M.filter(ImageFilter.MaxFilter(29))) > 0
    ring = d6 & ~d2
    band = d14 & ~d6
    lc = float(np.median(L[core])) if core.any() else float('nan')
    lr = float(np.percentile(L[ring], 95))
    rm, bm = float(np.median(L[ring])), float(np.median(L[band]))
    ys, xs = np.where(m > 0)
    return dict(core_L=round(lc, 3), ring_p95_L=round(lr, 3), ratio=round((lc + 0.05) / (lr + 0.05), 2),
                ring_median=round(rm, 3), band_median=round(bm, 3), halo_ratio=round((rm + 0.02) / (bm + 0.02), 2),
                ink_box=[int(xs.min() + X0), int(ys.min() + Y0), int(xs.max() + X0), int(ys.max() + Y0)],
                title_safe=bool(xs.min() + X0 >= 96 and xs.max() + X0 <= 1824 and ys.min() + Y0 >= 54 and ys.max() + Y0 <= 1026))


def views(p):
    im = Image.open(p).convert('RGB')
    im.resize((480, 270), Image.LANCZOS).save(p.replace('.png', '_480.png'))
    im.resize((390, 219), Image.LANCZOS).save(p.replace('.png', '_390.png'))


if __name__ == '__main__':
    p = sys.argv[1]
    box = [int(v) for v in sys.argv[2:6]]
    th = float(sys.argv[6]) if len(sys.argv) > 6 else None
    print(json.dumps(measure(p, box, th)))
