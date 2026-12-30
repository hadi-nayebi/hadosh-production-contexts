"""Pure-numpy type measure (no bpy): the reviewers' glyph-ring contrast and halo check, shared by pkit and the
analysis scripts."""
import numpy as np


def lum(img_arr):
    c = img_arr.astype(np.float32) / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]


def type_measure(img_path, box, offset=(0, 0), th=None, tilt_deg=None, em_px=None):
    """the reviewers' text check (as dmeasure.py): glyph mask in the projected box, core = mask eroded 2 px (median L),
    ring 2-6 px out (95th percentile L), ratio (Lc+.05)/(Lr+.05); halo = ring median vs the 6-14 px band beyond.
    offset: where the image's (0,0) sits in the 1920x1080 frame (for border-cropped renders)."""
    from PIL import Image, ImageFilter
    im = Image.open(img_path).convert('RGB')
    a = np.asarray(im)
    ox, oy = offset
    x0, y0, x1, y1 = box[0] - ox, box[1] - oy, box[2] - ox, box[3] - oy
    pad = 20
    X0, Y0, X1, Y1 = max(0, x0 - pad), max(0, y0 - pad), min(im.width, x1 + pad), min(im.height, y1 + pad)
    Lf = lum(a)
    Lr = Lf[Y0:Y1, X0:X1]
    inner = np.zeros_like(Lr, bool)
    inner[max(0, y0 - Y0):y1 - Y0, max(0, x0 - X0):x1 - X0] = True
    if tilt_deg:
        # a tilted line (KF02): the glyphs fill a rotated rectangle inside the axis box; anything in the box's empty
        # corners (a lit window under the line's high end) is background, not a glyph
        t = np.radians(abs(tilt_deg)); w, h = x1 - x0, y1 - y0
        c, s_ = np.cos(t), np.sin(t)
        Hh = 1.36 * em_px if em_px else (h * c - w * s_) / (c * c - s_ * s_)      # ascender to descender (Lora)
        Ww = (w - Hh * s_) / c
        yy, xx = np.mgrid[0:Lr.shape[0], 0:Lr.shape[1]]
        cx, cy = (x0 + x1) / 2 - X0, (y0 + y1) / 2 - Y0
        sg = 1.0 if tilt_deg < 0 else -1.0          # tilt < 0: the line descends to the right on screen
        ux, uy = c, sg * s_
        du = (xx - cx) * ux + (yy - cy) * uy
        dv = -(xx - cx) * uy + (yy - cy) * ux
        inner &= (np.abs(du) <= Ww / 2 + 10) & (np.abs(dv) <= Hh / 2 + 2)
    if th is None:
        th = 0.55 * float(np.percentile(Lr[inner], 99.5))
    msk = ((Lr > th) & inner).astype(np.uint8) * 255
    M = Image.fromarray(msk)
    core = np.asarray(M.filter(ImageFilter.MinFilter(5))) > 0
    d2 = np.asarray(M.filter(ImageFilter.MaxFilter(5))) > 0
    d6 = np.asarray(M.filter(ImageFilter.MaxFilter(13))) > 0
    d14 = np.asarray(M.filter(ImageFilter.MaxFilter(29))) > 0
    ring = d6 & ~d2
    band = d14 & ~d6
    lc = float(np.median(Lr[core])) if core.any() else float('nan')
    lr = float(np.percentile(Lr[ring], 95))
    rm, bm = float(np.median(Lr[ring])), float(np.median(Lr[band]))
    ys, xs = np.where(msk > 0)
    ink = [int(xs.min() + X0 + ox), int(ys.min() + Y0 + oy), int(xs.max() + X0 + ox), int(ys.max() + Y0 + oy)]
    # v2 (review-proof-v1 G6): the quiet stage. Within 16 px of any glyph (outside its 2 px antialias ring) nothing
    # bright: a pixel counts as bright when its L is over 0.22 and over 2.5x the ring's median (a lit window, a
    # dormer, a thread, the horizon glow); the p99 ring ratio is reported as a warning
    d16 = np.asarray(M.filter(ImageFilter.MaxFilter(33))) > 0
    near = d16 & ~d2
    thr = max(0.22, 2.5 * rm)
    nb = int((Lr[near] > thr).sum())
    lr99 = float(np.percentile(Lr[ring], 99))
    out16 = dict(near16_bright_px=nb, near16_max_L=round(float(Lr[near].max()), 3), near16_thr=round(thr, 3),
                 ratio_p99=round((lc + 0.05) / (lr99 + 0.05), 2))
    return dict(core_L=round(lc, 3), ring_p95_L=round(lr, 3), ratio=round((lc + 0.05) / (lr + 0.05), 2), **out16,
                halo_ratio=round((rm + 0.02) / (bm + 0.02), 2), ink_box=ink,
                title_safe=bool(ink[0] >= 96 and ink[2] <= 1824 and ink[1] >= 54 and ink[3] <= 1026))
