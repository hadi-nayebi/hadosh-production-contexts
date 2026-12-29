"""Round 3 must-read text check on the rendered key frames (R3-T1, T2).

For every must-read text that r3run.py logged in measure3/KFnn.json:
- true em at the 1080p frame (r3run measures the projected em; S.txt sizes a must-read text by sflib.em_factor, so the
  logged em is the true em): at least 63 px;
- title-safe (inside the central 90 % of width and height);
- contrast as the reviewers measure it: the glyphs are the minority class of an Otsu split inside the text's box
  (light text on dark or dark ink on light, found per text); core = glyph mask eroded 2 px, ring = 2-6 px outside the
  glyphs (at 1080p; scaled to the image's height); WCAG ratio of the core's median against the ring's 95th percentile
  toward the text (the ring's brightest 5 % behind light text, its darkest 5 % behind dark ink): at least 4.5:1;
- halo / patch check: the ring's median against the 6-14 px band beyond it (a dark patch behind light text shows as a
  ring darker than its band by more than 0.04 in luminance).
Run: python3 text3.py [ids]   -> prints one row per text and writes measure3/text3.json
"""
import sys, os, json, glob
import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def lum(img):
    a = np.asarray(img.convert('RGB'), np.float64) / 255.0
    a = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]


def otsu(v):
    h, e = np.histogram(v, 128, (0.0, 1.0))
    c = (e[:-1] + e[1:]) / 2
    w0 = np.cumsum(h); w1 = w0[-1] - w0
    m0 = np.cumsum(h * c) / np.maximum(w0, 1); m1 = (np.sum(h * c) - np.cumsum(h * c)) / np.maximum(w1, 1)
    return c[np.argmax(w0 * w1 * (m0 - m1) ** 2)]


def grow(mask, px):
    k = 2 * int(round(px)) + 1
    return np.asarray(Image.fromarray(mask.astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(max(3, k)))) > 0


def shrink(mask, px):
    k = 2 * int(round(px)) + 1
    return np.asarray(Image.fromarray(mask.astype(np.uint8) * 255).filter(ImageFilter.MinFilter(max(3, k)))) > 0


def check(img_path, bbox1080):
    im = Image.open(img_path)
    sc = im.size[1] / 1080.0
    L = lum(im)
    x0, y0, x1, y1 = [int(round(v * sc)) for v in bbox1080]
    pad = int(16 * sc) + 2
    X0, Y0 = max(0, x0 - pad), max(0, y0 - pad)
    X1, Y1 = min(L.shape[1], x1 + pad), min(L.shape[0], y1 + pad)
    box = L[max(0, y0):min(L.shape[0], y1), max(0, x0):min(L.shape[1], x1)]
    if box.size < 16:
        return None
    t = otsu(box.ravel())
    light = np.mean(box > t) < 0.5           # the glyphs are the minority class
    sub = L[Y0:Y1, X0:X1]
    m = (sub > t) if light else (sub < t)
    inb = np.zeros_like(m); inb[max(0, y0) - Y0:min(L.shape[0], y1) - Y0, max(0, x0) - X0:min(L.shape[1], x1) - X0] = True
    m &= inb
    core = shrink(m, 1.0 * sc) if sc >= 0.9 else m
    if core.sum() < 5:
        core = m
    d2, d6, d14 = grow(m, 2 * sc), grow(m, 6 * sc), grow(m, 14 * sc)
    ring = d6 & ~d2; band = d14 & ~d6
    if core.sum() == 0 or ring.sum() == 0 or band.sum() == 0:
        return None
    lc = float(np.median(sub[core]))
    lr = float(np.percentile(sub[ring], 95 if light else 5))
    ratio = (max(lc, lr) + 0.05) / (min(lc, lr) + 0.05)
    return dict(light=bool(light), core=round(lc, 3), ring=round(lr, 3), ratio=round(ratio, 2),
                ring_med=round(float(np.median(sub[ring])), 3), band_med=round(float(np.median(sub[band])), 3))


def main():
    ids = [int(a) for a in sys.argv[1:]]
    out = {}
    for p in sorted(glob.glob(os.path.join(ROOT, 'measure3', 'KF*.json'))):
        fid = int(os.path.basename(p)[2:4])
        if ids and fid not in ids:
            continue
        info = json.load(open(p))
        img = os.path.join(ROOT, 'thumbs', info['file'])
        for t in info['texts']:
            if not t.get('must'):
                continue
            r = check(img, t['bbox']) or {}
            halo = (r.get('light') and r.get('band_med', 0) - r.get('ring_med', 0) > 0.04)
            ok = t['em_px'] >= 63 and t['safe'] and r.get('ratio', 0) >= 4.5 and not halo
            row = dict(kf=fid, text=t['name'], em=t['em_px'], safe=t['safe'], halo=bool(halo), ok=bool(ok), **r)
            out.setdefault(fid, []).append(row)
            print('KF%02d %-10s em %5.1f safe %-5s ratio %5.2f %s %s' % (fid, t['name'], t['em_px'], t['safe'],
                  r.get('ratio', 0), 'halo' if halo else '', 'OK' if ok else 'FAIL'))
    old = {}
    jp = os.path.join(ROOT, 'measure3', 'text3.json')
    if os.path.exists(jp):
        old = json.load(open(jp))
    old.update({str(k): v for k, v in out.items()})
    json.dump(old, open(jp, 'w'), indent=1)


main()
