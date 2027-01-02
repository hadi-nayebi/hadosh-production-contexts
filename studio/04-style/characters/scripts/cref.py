"""Pass 3: head design from drawings (review-lookdev-v2 1.1 'design from drawings, not from parameters').

1. REFERENCE DRAWINGS first: a front and a side orthographic drawing per head type (adult female, adult male,
   child), written as control points in head units (chin z = 0, crown z = 1 without hair, face toward -y) and drawn
   as Catmull-Rom outlines with the feature marks (eye, brow, nose tip, lips, ear, blush oval, neck). The numbers
   are measured off KF01 (her), KF12 (the neighbour), KF26 (the writer) and the review's rules:
   adults 1:5 (child 1:4.2); neck 0.25 head heights visible and 20 % wider than v3, tapering into the trapezius;
   cheek mass +15 % below the eyes; a nose TIP (small, upturned for the women, fuller for the men) with a warm
   shadow under it; upper and lower lip shapes; mouth 0.32 of face width when smiling; eyes big (0.17 h tall for
   the women) with two catchlights; blush #E79A8F at 35 %, an oval 0.18 of face width at the outer eye corner.
2. OVERLAY FIT: the head SDF (chead.head_sdf) is projected to front and side silhouettes and its parameters are
   moved by a fixed coordinate search (no random numbers) until the silhouettes sit on the drawings: the score is the
   mean distance in millimetres of head height between the two outlines, both ways, the face profile counted twice.
3. Output: fitted parameters (bake/heads_fit.json, read by cdesigns) and overlay plates for the sheet.
Run: python3.13 cref.py [fit]"""
import json
import math
import os
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.dirname(HERE)
FIT = os.path.join(ROOT, 'bake', 'heads_fit.json')

# ------------------------------------------------------------------ the drawings (head units)
# front: right half outline (x >= 0) from the crown to the chin; side: the profile from the crown over the face
# to under the chin, then the back of the skull; neck drawn separately (front, back lines) down to z = -0.25
DRAW = {
    'female': dict(
        front=[(0.0, 1.0), (0.20, 0.975), (0.33, 0.905), (0.400, 0.80), (0.418, 0.67), (0.408, 0.56), (0.392, 0.47),
               (0.380, 0.385), (0.362, 0.30), (0.325, 0.205), (0.260, 0.115), (0.170, 0.045), (0.075, 0.006), (0.0, 0.0)],
        front_neck=[(0.195, 0.10), (0.190, -0.05), (0.205, -0.17), (0.27, -0.25)],
        side_face=[(0.02, 1.0), (-0.19, 0.955), (-0.325, 0.845), (-0.392, 0.690), (-0.410, 0.565), (-0.398, 0.495),
                   (-0.428, 0.425), (-0.468, 0.355), (-0.497, 0.318), (-0.478, 0.288), (-0.435, 0.272), (-0.447, 0.226),
                   (-0.432, 0.186), (-0.442, 0.150), (-0.408, 0.108), (-0.402, 0.062), (-0.350, 0.012), (-0.255, -0.004),
                   (-0.130, 0.035), (-0.02, 0.10)],
        side_back=[(0.02, 1.0), (0.22, 0.962), (0.38, 0.860), (0.465, 0.700), (0.478, 0.545), (0.430, 0.395),
                   (0.330, 0.285), (0.245, 0.215)],
        side_neck_front=[(-0.02, 0.10), (-0.085, -0.02), (-0.10, -0.15), (-0.13, -0.25)],
        side_neck_back=[(0.245, 0.215), (0.225, 0.05), (0.235, -0.12), (0.30, -0.25)],
        eye=(0.165, 0.475, 0.088), mouth=(0.190, 0.200), nose_tip=(-0.497, 0.318), blush=(0.255, 0.355, 0.13, 0.085)),
    'male': dict(
        front=[(0.0, 1.0), (0.21, 0.972), (0.34, 0.90), (0.405, 0.79), (0.420, 0.66), (0.412, 0.55), (0.398, 0.46),
               (0.388, 0.37), (0.372, 0.27), (0.345, 0.175), (0.290, 0.090), (0.190, 0.030), (0.090, 0.004), (0.0, 0.0)],
        front_neck=[(0.225, 0.10), (0.222, -0.05), (0.240, -0.17), (0.31, -0.25)],
        side_face=[(0.02, 1.0), (-0.19, 0.955), (-0.33, 0.845), (-0.398, 0.690), (-0.418, 0.575), (-0.402, 0.500),
                   (-0.435, 0.430), (-0.478, 0.360), (-0.507, 0.330), (-0.490, 0.292), (-0.440, 0.272), (-0.450, 0.225),
                   (-0.436, 0.188), (-0.444, 0.150), (-0.412, 0.108), (-0.408, 0.060), (-0.362, 0.010), (-0.262, -0.006),
                   (-0.120, 0.040), (0.00, 0.11)],
        side_back=[(0.02, 1.0), (0.23, 0.960), (0.39, 0.855), (0.470, 0.695), (0.482, 0.540), (0.438, 0.390),
                   (0.340, 0.280), (0.255, 0.210)],
        side_neck_front=[(0.00, 0.11), (-0.075, -0.02), (-0.095, -0.15), (-0.13, -0.25)],
        side_neck_back=[(0.255, 0.210), (0.240, 0.05), (0.250, -0.12), (0.32, -0.25)],
        eye=(0.170, 0.470, 0.078), mouth=(0.195, 0.205), nose_tip=(-0.507, 0.330), blush=(0.265, 0.345, 0.13, 0.085)),
}


def catmull(P, n=12, closed=False):
    P = np.asarray(P, float)
    if len(P) < 3:
        return P
    Q = np.vstack([P[0] * 2 - P[1], P, P[-1] * 2 - P[-2]])
    out = []
    for i in range(1, len(Q) - 2):
        p0, p1, p2, p3 = Q[i - 1], Q[i], Q[i + 1], Q[i + 2]
        for t in np.linspace(0, 1, n, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(P[-1])
    return np.array(out)


def drawing_polys(kind):
    """lists of polygons per view (head, neck); the drawing is their union"""
    d = DRAW[kind]
    fr = catmull(d['front'])
    head_f = np.vstack([fr, (fr * [-1, 1])[::-1]])
    fn = catmull(d['front_neck'])
    neck_f = np.vstack([fn, (fn * [-1, 1])[::-1]])
    sf = catmull(d['side_face'])
    sb = catmull(d['side_back'])
    head_s = np.vstack([sf, sb[::-1]])
    snf = catmull(d['side_neck_front'])
    snb = catmull(d['side_neck_back'])
    neck_s = np.vstack([snf, snb[::-1]])
    return [head_f, neck_f], [head_s, neck_s]


# ------------------------------------------------------------------ rasters
GX = (-0.62, 0.62)
GY = (-0.66, 0.62)
GZ = (-0.25, 1.06)


def poly_mask(polys, xr, zr, res):
    from skimage.draw import polygon as skpoly
    nx = int(round((xr[1] - xr[0]) / res)); nz = int(round((zr[1] - zr[0]) / res))
    m = np.zeros((nz, nx), bool)
    for poly in polys:
        P = np.asarray(poly)
        rr, cc = skpoly((P[:, 1] - zr[0]) / res - 0.5, (P[:, 0] - xr[0]) / res - 0.5, shape=(nz, nx))
        m[rr, cc] = True
    return m


def sdf_masks(hp, res, ny=56):
    import chead
    f = chead.head_sdf(hp, sockets=False)
    nx = int(round((GX[1] - GX[0]) / res)); nz = int(round((GZ[1] - GZ[0]) / res)); nyy = int(round((GY[1] - GY[0]) / res))
    xs = GX[0] + (np.arange(nx) + 0.5) * res
    ys = GY[0] + (np.arange(nyy) + 0.5) * res
    zs = GZ[0] + (np.arange(nz) + 0.5) * res
    yd = np.linspace(GY[0], GY[1], ny)
    xd = np.linspace(0.0, GX[1], ny // 2)
    # front: min over depth y
    X, Z, Y = np.meshgrid(xs, zs, yd, indexing='ij')
    d = f(np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)).reshape(nx, nz, ny).min(2)
    front = (d < 0).T
    Yg, Zg, Xd = np.meshgrid(ys, zs, xd, indexing='ij')
    d = f(np.stack([Xd.ravel(), Yg.ravel(), Zg.ravel()], 1)).reshape(nyy, nz, len(xd)).min(2)
    side = (d < 0).T
    return front, side


def edge(m):
    from scipy.ndimage import binary_erosion
    return m & ~binary_erosion(m)


def outline_dist(a, b, weight=None):
    """mean distance (grid px) from a's outline to b's outline, both ways"""
    from scipy.ndimage import distance_transform_edt
    ea, eb = edge(a), edge(b)
    if not ea.any() or not eb.any():
        return 1e3
    da = distance_transform_edt(~ea)
    db = distance_transform_edt(~eb)
    if weight is None:
        weight = np.ones_like(da)
    w1 = weight[ea]; w2 = weight[eb]
    return 0.5 * ((db[ea] * w1).sum() / w1.sum() + (da[eb] * w2).sum() / w2.sum())


PARAMS = [('cran', 0), ('cran', 1), ('cran', 2), ('cran', 3), ('cran', 4), ('face', 0), ('face', 1), ('face', 2),
          ('face', 3), ('face', 4), ('chin', 0), ('chin', 1), ('chin', 2), ('chin', 3), ('chin', 4), ('cheek', 0),
          ('cheek', 1), ('cheek', 2), ('cheek', 3), ('neck', 0), ('nose', 0), ('nose', 1), ('nose', 2), ('nose', 3),
          ('nose', 4)]


def score(hp, tf, ts, res, wside):
    fm, sm = sdf_masks(hp, res)
    return outline_dist(fm, tf) + outline_dist(sm, ts, wside)


def fit(kind, hp0, res=0.018, rounds=5):
    """coordinate search: each parameter tried at +-step, the better kept; steps halve each round"""
    fpoly, spoly = drawing_polys(kind)
    tf = poly_mask(fpoly, GX, GZ, res)
    ts = poly_mask(spoly, GY, GZ, res)
    # the face profile (y < -0.3, the nose, lips and chin) counts twice
    ys = GY[0] + (np.arange(ts.shape[1]) + 0.5) * res
    wside = np.where(ys[None, :] < -0.30, 2.0, 1.0) * np.ones_like(ts, float)
    hp = json.loads(json.dumps(hp0))
    for k in ('cran', 'face', 'chin', 'cheek', 'neck', 'nose'):
        hp[k] = list(hp[k])
    best = score(hp, tf, ts, res, wside)
    s0 = best
    step = 0.02
    for r in range(rounds):
        for (k, i) in PARAMS:
            for sgn in (1, -1):
                trial = json.loads(json.dumps(hp))
                trial[k][i] = trial[k][i] + sgn * step * (0.5 if k == 'nose' else 1.0)
                if k in ('cran', 'face', 'chin', 'nose') and i in (0, 1, 2) and trial[k][i] < 0.02:
                    continue
                if k == 'cheek' and i == 3 and trial[k][i] < 0.05:
                    continue
                sc_ = score(trial, tf, ts, res, wside)
                if sc_ < best - 1e-4:
                    best, hp = sc_, trial
                    break
        step *= 0.6
        print('fit', kind, 'round', r, 'score %.3f px (start %.3f)' % (best, s0), flush=True)
    return hp, s0 * res * 1000, best * res * 1000


def overlay(kind, hp, path, res=0.004, title=''):
    """the drawing (cream fill, rose outline, feature marks) with the SDF silhouette outline (teal) on top"""
    from PIL import Image, ImageDraw, ImageFont
    fpoly, spoly = drawing_polys(kind)
    fm, sm = sdf_masks(hp, res, ny=120)
    tf = poly_mask(fpoly, GX, GZ, res)
    ts = poly_mask(spoly, GY, GZ, res)

    def plate(tm, sm_, xr, marks):
        H_, W_ = tm.shape
        img = np.full((H_, W_, 3), 34, np.uint8)
        img[tm] = (236, 222, 206)
        img[edge(tm)] = (200, 80, 90)
        e2 = edge(sm_)
        from scipy.ndimage import binary_dilation
        e2 = binary_dilation(e2)
        img[e2] = (40, 170, 170)
        im = Image.fromarray(img[::-1])
        dr = ImageDraw.Draw(im)
        for (kind_, pts) in marks:
            if kind_ == 'ell':
                (cx, cz, rx, rz) = pts[0]
                dr.ellipse([(cx - rx - xr[0]) / res, (GZ[1] - cz - rz) / res, (cx + rx - xr[0]) / res, (GZ[1] - cz + rz) / res],
                           outline=(120, 60, 60), width=2)
            elif kind_ == 'blush':
                (cx, cz, rx, rz) = pts[0]
                dr.ellipse([(cx - rx - xr[0]) / res, (GZ[1] - cz - rz) / res, (cx + rx - xr[0]) / res, (GZ[1] - cz + rz) / res],
                           outline=(231, 154, 143), width=3)
            else:
                P = [((x - xr[0]) / res, (GZ[1] - z) / res) for (x, z) in pts]
                dr.line(P, fill=(120, 60, 60), width=2)
        return im
    d = DRAW[kind]
    ex, ez, er = d['eye']
    mz, mw = d['mouth']
    fmarks = [('ell', [(ex, ez, er * 0.95, er * 1.05)]), ('ell', [(-ex, ez, er * 0.95, er * 1.05)]),
              ('line', [(-mw / 2, mz), (0, mz - 0.008), (mw / 2, mz)]),
              ('line', [(-0.035, 0.30), (0.0, 0.29), (0.035, 0.30)]),
              ('blush', [d['blush']]), ('blush', [(-d['blush'][0], d['blush'][1], d['blush'][2], d['blush'][3])])]
    nt = d['nose_tip']
    smarks = [('ell', [(-0.36, ez, er * 0.45, er * 1.0)]), ('line', [(nt[0] + 0.02, nt[1] - 0.045), (nt[0] + 0.045, nt[1] - 0.05)]),
              ('ell', [(0.02, 0.44, 0.05, 0.10)])]
    a = plate(tf, fm, GX, fmarks)
    b = plate(ts, sm, GY, smarks)
    W_ = a.width + b.width + 30
    out = Image.new('RGB', (W_, a.height + 60), (28, 26, 34))
    out.paste(a, (0, 60)); out.paste(b, (a.width + 30, 60))
    try:
        fnt = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 22)
    except Exception:
        fnt = None
    ImageDraw.Draw(out).text((10, 18), title, fill=(230, 226, 236), font=fnt)
    out.save(path)
    return path


if __name__ == '__main__':
    import cdesigns as CD
    os.makedirs(os.path.dirname(FIT), exist_ok=True)
    plates = os.path.join(ROOT, 'bake', 'heads')
    os.makedirs(plates, exist_ok=True)
    res = {}
    for kind, base in (('female', CD.HEAD_F_V3), ('male', CD.HEAD_M_V3)):
        overlay(kind, base, os.path.join(plates, kind + '_before.png'), title=kind + ': v3 head over the drawing (before)')
        if 'fit' in sys.argv:
            hp, s0, s1 = fit(kind, base)
            res[kind] = dict(hp={k: hp[k] for k in ('cran', 'face', 'chin', 'cheek', 'neck', 'nose')},
                             start_mm=round(s0, 2), end_mm=round(s1, 2))
            overlay(kind, hp, os.path.join(plates, kind + '_after.png'),
                    title='%s: fitted head over the drawing (outline error %.1f -> %.1f mm per head height 1 m)' % (kind, s0, s1))
    if res:
        json.dump(res, open(FIT, 'w'), indent=1)
        print('saved', FIT, flush=True)
