"""Animatic v6 (shot plan revision 8.1, R81-1): the text-zone checks.

ring(img, box)   the reviewer's ring contrast (review-rules-v3/v5 method) of the text whose screen box (1920 x 1080
                 frame px) is `box`, on a 1536 x 960 preview / animatic drawing (the film frame at (128, 120), 2/3 scale).
patch(img, ref, box, em)
                 the visible-patch check for a text's clear zone: the frame drawn as the film has it (img) against the
                 same frame drawn with no zone darkening at all (ref). The zone's own field is log(img / ref) after both
                 are low-passed (Gaussian sigma = 0.5 em, the text and its ring masked out), so the cloud's texture,
                 rain and words cancel and only the darkening is left. Reported:
                   grad_max  the steepest change of that field, as a luminance ratio per em of screen distance
                             (0.02 = 2 % per em), anywhere on the underside in the frame;
                   step_max  the largest luminance step across any 1 em of screen distance (the same thing measured as
                             the ratio of the field's values 0.5 em either side of a point; Weber);
                   depth     how much darker the field is at the text than the frame's mean underside (Weber);
                   shape     whether the field has a closed contour inside the frame (a disc, ellipse or column): the
                             10 %-of-depth contour of the field touching both frame sides counts as a band, not a shape.
                 The just-noticeable threshold for a soft luminance edge is taken as 2 % per em (Weber's fraction for
                 a blurred edge at these luminances, about 1-2 %; for a 1 em blur the higher end). A zone passes if
                 step_max <= 0.02 and it is not a closed shape.
"""
import numpy as np
from scipy.ndimage import binary_dilation, gaussian_filter, distance_transform_edt

FX, FY, SC = 128, 120, 2.0/3.0


def lin(c):
    return np.where(c <= 0.04045, c/12.92, ((c+0.055)/1.055)**2.4)


def lum(img):
    c = lin(np.asarray(img.convert('RGB')).astype(np.float32)/255.0)
    return 0.2126*c[..., 0]+0.7152*c[..., 1]+0.0722*c[..., 2]


def _crop(box):
    x0, y0, x1, y1 = box
    X0, Y0 = max(0, int(x0*SC+FX)), max(0, int(y0*SC+FY))
    X1, Y1 = min(1536, int(x1*SC+FX)), min(960, int(y1*SC+FY))
    return X0, Y0, X1, Y1


def ring(img, box):
    """returns (ratio, ring p95 luminance, core luminance, glyph mask in the crop, crop)"""
    L = lum(img) if not isinstance(img, np.ndarray) else img
    X0, Y0, X1, Y1 = _crop(box)
    if X1-X0 < 6 or Y1-Y0 < 6:
        return None
    Lb = L[Y0:Y1, X0:X1]
    med = np.median(Lb)
    light = (np.quantile(Lb, 0.97)-med) > (med-np.quantile(Lb, 0.03))
    core = np.median(Lb[Lb >= np.quantile(Lb, 0.93)]) if light else np.median(Lb[Lb <= np.quantile(Lb, 0.07)])
    mid = 0.5*(core+med)
    glyph = binary_dilation(Lb > mid if light else Lb < mid, iterations=3)
    ringm = binary_dilation(glyph, iterations=6) & ~glyph
    if ringm.sum() < 10 or glyph.sum() < 10:
        return None
    rv = np.quantile(Lb[ringm], 0.95 if light else 0.05)
    ratio = (max(core, rv)+0.05)/(min(core, rv)+0.05)
    return float(ratio), float(rv), float(core), glyph, (X0, Y0, X1, Y1)


def patch(img, ref, box, em, under=None):
    """the zone field log(img/ref) low-passed; box and em in 1920-frame px; under = mask of the underside in the
    1536 x 960 drawing (default: pixels darker than 0.35 in ref above the text's lowest row + 3 em)"""
    A, B = lum(img), lum(ref)
    X0, Y0, X1, Y1 = _crop(box)
    e = em*SC                                       # one em in drawing px
    m = np.zeros(A.shape, bool)
    m[FY:FY+720, FX:FX+1280] = True                 # the film frame only
    txt = np.zeros(A.shape, bool)
    txt[max(0, Y0-int(e)):Y1+int(e), max(0, X0-int(e)):X1+int(e)] = True
    if under is None:
        under = (B < 0.35) & m
    use = under & ~txt
    w = gaussian_filter(use.astype(np.float32), 0.5*e)
    a = gaussian_filter(np.where(use, A, 0), 0.5*e)/np.maximum(w, 1e-4)
    b = gaussian_filter(np.where(use, B, 0), 0.5*e)/np.maximum(w, 1e-4)
    ok = (w > 0.5) & m
    # fill the text hole by nearest valid value so the field is continuous (it is masked out of the stats anyway)
    F = np.log(np.maximum(a, 1e-4)/np.maximum(b, 1e-4))
    F = np.where(ok, F, np.nan)
    gy, gx = np.gradient(np.nan_to_num(F, nan=0.0))
    g = np.hypot(gx, gy)*e                          # per em
    valid = ok & ~binary_dilation(~ok, iterations=2)
    gm = float(np.nanmax(np.where(valid, g, 0.0))) if valid.any() else 0.0
    # the step across 1 em: the field 0.5 em either side, along x and along y
    h = max(1, int(round(0.5*e)))
    sx = np.abs(np.roll(F, -h, 1)-np.roll(F, h, 1)); sy = np.abs(np.roll(F, -h, 0)-np.roll(F, h, 0))
    vv = valid & np.roll(valid, h, 1) & np.roll(valid, -h, 1) & np.roll(valid, h, 0) & np.roll(valid, -h, 0)
    st = float(np.nanmax(np.where(vv, np.fmax(sx, sy), 0.0))) if vv.any() else 0.0
    # depth at the text (the ring around the box) against the frame's mean underside
    ringz = binary_dilation(txt, iterations=int(e)) & ~txt & ok
    dz = float(np.nanmean(F[ringz])) if ringz.any() else 0.0
    dm = float(np.nanmean(F[ok]))
    # shape: the contour at 10 % of the darkening; a closed shape is a component of {F < 0.1*dz} that touches
    # neither the left nor the right edge of the film frame
    shape = False
    if dz < -0.01:
        from scipy.ndimage import label
        lab, n = label((F < 0.1*dz) & ok)
        for k in range(1, n+1):
            cc = lab == k
            xs = np.where(cc.any(0))[0]
            if xs.min() > FX+4 and xs.max() < FX+1280-4:
                shape = True
    return dict(grad_max=round(gm, 4), step_max=round(float(np.exp(st)-1), 4), depth=round(float(1-np.exp(dz)), 3),
                mean_field=round(float(1-np.exp(dm)), 3), shape=shape)


def patch_free(img, box, em, rain_check=True):
    """the visible-patch check without a reference frame (revision 8.1): is the underside round a text any different
    from the underside beside it at the same rows? Only underside pixels count (brown, luminance 0.05-0.24, more than
    0.3 em from any pixel brighter than 0.3: text, words, beads), so the city, sky and haze bands do not.
      mean_ratio  mean luminance of the underside 0.3-2 em out from the box over that 3-7 em out, both within the
                  box's rows +- 2 em (a darker zone reads below 0.97);
      tex_ratio   the same for the texture's strength (std of luminance minus its 1 em blur; a smoothed zone < 0.8);
      rain_ratio  bright-thread coverage (12 % or more above the 1 em blur) on the underside in the box's columns over
                  the same width of columns either side (a rain-free column < 0.7);
    (A row-mean band test was tried and dropped: the horizon's haze bands and the deck's far edge dominate it. The
    method drawn in 8.1 has no band, disc or column to find; the check guards against one coming back.)"""
    rgb = np.asarray(img.convert('RGB')).astype(np.float32)[FY:FY+720, FX:FX+1280]
    L = lum(img)[FY:FY+720, FX:FX+1280]
    e = em*SC
    x0, y0, x1, y1 = [v*SC for v in box]
    x0, x1, y0, y1 = x0-FX*0, x1, y0, y1
    H, W = L.shape
    yy, xx = np.mgrid[0:H, 0:W]
    bright = binary_dilation(L > 0.3, iterations=max(1, int(0.3*e)))
    U = (L > 0.05) & (L < 0.24) & (rgb[..., 0] > rgb[..., 1]) & (rgb[..., 1] > rgb[..., 2]) & ~bright
    dx = np.maximum(np.maximum(x0-xx, xx-x1), 0); dy = np.maximum(np.maximum(y0-yy, yy-y1), 0)
    dist = np.hypot(dx, dy)
    rows = (yy > y0-2*e) & (yy < y1+2*e)
    near = (dist > 0.3*e) & (dist < 2.0*e) & rows & U
    far = (dist > 3.0*e) & (dist < 7.0*e) & rows & U
    hp = L-gaussian_filter(L, e)
    out = dict(n_near=int(near.sum()), n_far=int(far.sum()))
    if near.sum() > 50 and far.sum() > 50:
        out['mean_ratio'] = round(float(L[near].mean()/L[far].mean()), 3)
        out['tex_ratio'] = round(float(hp[near].std()/max(hp[far].std(), 1e-6)), 3)
    loc = gaussian_filter(L, e)
    rain = (L > 1.12*loc) & (L < 0.6) & (loc < 0.24)
    Ur = (loc < 0.24) & (loc > 0.05) & ~((dist < 0.3*e))
    cw = x1-x0
    col = (xx >= x0) & (xx <= x1) & Ur
    side = (((xx >= x0-1.5*cw) & (xx < x0-0.5*cw)) | ((xx > x1+0.5*cw) & (xx <= x1+1.5*cw))) & Ur
    if col.sum() > 50 and side.sum() > 50:
        a, b = rain[col].mean(), rain[side].mean()
        out['rain_ratio'] = round(float(a/b), 3) if b > 0.004 else None
    if not rain_check:
        out.pop('rain_ratio', None)
    out['patch'] = bool(out.get('mean_ratio', 1) < 0.97 or out.get('tex_ratio', 1) < 0.8 or
                        (out.get('rain_ratio') is not None and out['rain_ratio'] < 0.7))
    return out
