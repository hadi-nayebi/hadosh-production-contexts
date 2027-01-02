"""Cloud v3 form (pass 3, review-lookdev-v2 section 2): the silhouette designed by overlay on concept KF07.

v2 read as 'a lumpy toad shape': a crown standing up as a separate ear, the body bulging sideways, a crowd of equal
bumps in front and warts (scallops) on the tops. v3 keeps the one cloud's place (CC), base (420 m) and locked top
(about 1,460 m) and rebuilds the form from KF07:

1. TRACE: KF07's cloud outline, traced by hand as 34 points on the 1920 x 1080 painting (TRACE below); it is one
   stepped dome, width : height 1.81 : 1, one top at 0.50 of the width, rows of heads overlapping forward, each row
   lower and wider, scallops only as a soft frill on the outer rim, a flat soft base.
2. LAYOUT in the film cameras' view plane (u along camera-right, d toward the camera, w up): a base lens, a front
   row of 5 heads, a middle row of 4, an upper row of 3, one crown; behind them 4 back masses give depth for the
   other views. Every head has a written place (ROWS); no hash is used for placement.
3. OVERLAY FIT: the heads' silhouette, projected through a KF07 camera (bearing 125 deg from the cloud, the side the
   film cameras stand on), is scored against the trace (mean outline distance, px) and 9 row parameters (row
   heights, widths, radii, crown place) move by a fixed coordinate search until it sits on the trace.
4. FIELD: the fitted heads as a smooth union on lookdev's grid, the flat base (smooth max with 420 m), 10 mid heads
   on upward faces only (none on the camera face), scallops only where n_z < 0.5 on the rim band, 0.7x v2's size;
   4 detached wisps off the trailing (south-west) edge, marked for 30-60 % alpha. Light and strokes are baked by
   env_cloud.bake (the v2 light rule with the cavity clamped to one ramp step and blurred 40 m; interior strokes as
   broad up-left diagonal dabs at 2x size, silhouette-following strokes only in each head's outer 25 % band).
Run: python3.13 env_cloud3.py [fit]  then env_cloud_obj.py (writes blend/cloud_v2.blend, object cloud_v2 as before)."""
import json
import math
import os
import sys
import time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import env_cloud as EC  # noqa: E402
LC = EC.LC
CBASE = EC.CBASE
ENV = os.path.dirname(HERE)
FITJ = os.path.join(ENV, 'bake', 'cloud_v3_fit.json')

# KF07 cloud outline (px on the 1920 x 1080 painting), clockwise from the left tip along the top
TRACE = [(235, 565), (252, 505), (298, 458), (350, 418), (420, 392), (470, 352), (486, 292), (528, 252), (590, 236),
         (612, 196), (650, 124), (720, 86), (800, 74), (862, 60), (950, 66), (1020, 100), (1054, 150), (1060, 192),
         (1110, 198), (1150, 238), (1168, 300), (1205, 343), (1282, 340), (1334, 378), (1355, 432), (1395, 480),
         (1428, 522), (1452, 566), (1452, 606), (1424, 642), (1380, 664), (1330, 690), (1200, 716), (1050, 734),
         (900, 736), (700, 722), (550, 702), (420, 668), (320, 642), (262, 612)]

VIEW_B = 125.0                   # bearing from the cloud to the film cameras
W0 = 1880.0                      # design width (m) along u
TOP = 1460.0                     # the locked crown height


def cam_setup(dist=2300.0, height=30.0, lens=28.0, pitch_px=405.0):
    """KF07-like camera: from the sea at bearing VIEW_B, pitched so the horizon sits at row 945 as in KF07"""
    b = math.radians(VIEW_B)
    pos = np.array([dist * math.sin(b), dist * math.cos(b), height])
    fpx = lens / 36.0 * 1920.0
    pitch = math.atan(pitch_px / fpx)
    yaw = math.radians(VIEW_B + 180.0)
    # the cloud's centre sits 115 px left of the frame centre in KF07
    yaw += math.atan(115.0 / fpx) * 1.0
    fwd = np.array([math.sin(yaw) * math.cos(pitch), math.cos(yaw) * math.cos(pitch), math.sin(pitch)])
    right = np.cross(fwd, [0, 0, 1.0]); right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    return dict(pos=pos, fwd=fwd, right=right, up=up, fpx=fpx)


def axes():
    """u (camera right, horizontal), d (toward the camera, horizontal), w up, in the cloud's local frame"""
    b = math.radians(VIEW_B)
    d = np.array([math.sin(b), math.cos(b), 0.0])
    u = np.cross(d, [0, 0, 1.0]) * -1.0
    u /= np.linalg.norm(u)
    return u, d, np.array([0, 0, 1.0])


DEFAULT = dict(row_w=[0.92, 0.72, 0.46], row_z=[0.30, 0.52, 0.72], row_r=[0.130, 0.128, 0.122], crown_u=0.02,
               crown_z=0.845, crown_r=0.128, base_w=0.96, base_r=0.20, lift=0.0,
               cam_dist=2300.0, pitch_px=405.0)   # the KF07 framing: distance and pitch are fitted too


def heads_from(p):
    """the layout: (u, d, w) in metres -> local xyz, radius, generation"""
    u_ax, d_ax, w_ax = axes()
    H = TOP - CBASE
    out = []

    def put(u, d, w, r, g, sq=0.92):
        c = u * u_ax + d * d_ax + np.array([0, 0, CBASE + w])
        out.append((c[0], c[1], c[2], r, g, sq))
    # base lens: 6 wide squashed masses along u (the flat soft skirt)
    for i in range(6):
        t = (i + 0.5) / 6 - 0.5
        put(t * p['base_w'] * W0, 0.0, p['base_r'] * H * 0.9, p['base_r'] * W0 * (1.0 - 0.5 * abs(t) ** 2), 0, 0.50)
    # rows: front (5 heads, d forward), middle (4), upper (3); each row's heads evenly across the row width with
    # the outer ones 0.85x (the dome's shoulders), and alternate heads 0.04 H higher (the stepped skyline of KF07)
    counts = [5, 4, 3]
    dps = [0.16, 0.02, -0.08]
    for k in range(3):
        n = counts[k]
        for i in range(n):
            t = (i + 0.5) / n - 0.5
            edge = abs(t) * 2
            r = p['row_r'][k] * W0 * (1.0 - 0.15 * edge ** 2)
            w = (p['row_z'][k] + 0.04 * (i % 2) - 0.08 * edge ** 2) * H + p['lift'] * H
            put(t * p['row_w'][k] * W0 + 0.02 * W0, dps[k] * W0, w, r, 1)
    put(p['crown_u'] * W0, -0.12 * W0, p['crown_z'] * H, p['crown_r'] * W0, 1)
    # back masses (depth for the other views): 4 big heads behind the rows
    for (u, w, r) in ((-0.28, 0.34, 0.15), (0.0, 0.45, 0.17), (0.26, 0.36, 0.15), (0.10, 0.62, 0.13)):
        put(u * W0, -0.32 * W0, w * H, r * W0, 0)
    return out


def project(cam, P):
    rel = P - cam['pos']
    z = rel @ cam['fwd']
    x = 960 + cam['fpx'] * (rel @ cam['right']) / z
    y = 540 - cam['fpx'] * (rel @ cam['up']) / z
    return x, y, z


def sil_mask(heads, cam, scale=0.25):
    """union of the heads' projected discs, cut at the projected base line (the flat base), at 480 x 270"""
    Wm, Hm = int(1920 * scale), int(1080 * scale)
    yy, xx = np.mgrid[0:Hm, 0:Wm].astype(np.float32) / scale
    m = np.zeros((Hm, Wm), bool)
    for (x, y, z, r, g, sq) in heads:
        px, py, pz = project(cam, np.array([x, y, z]))
        rp = cam['fpx'] * r / pz
        m |= ((xx - px) ** 2 + ((yy - py) / sq) ** 2) < rp * rp
    # base line at the cloud centre's depth
    _, yb, _ = project(cam, np.array([0.0, 0.0, CBASE]))
    m &= yy < yb
    return m


def trace_mask(scale=0.25):
    from skimage.draw import polygon
    Wm, Hm = int(1920 * scale), int(1080 * scale)
    P = np.array(TRACE, float) * scale
    rr, cc = polygon(P[:, 1], P[:, 0], shape=(Hm, Wm))
    m = np.zeros((Hm, Wm), bool)
    m[rr, cc] = True
    return m


def outline_dist(a, b):
    from scipy.ndimage import binary_erosion, distance_transform_edt
    ea, eb = a & ~binary_erosion(a), b & ~binary_erosion(b)
    da, db = distance_transform_edt(~ea), distance_transform_edt(~eb)
    return 0.5 * (db[ea].mean() + da[eb].mean())


def camp(p):
    return cam_setup(dist=p.get('cam_dist', 2300.0), pitch_px=p.get('pitch_px', 405.0))


def fit(rounds=7):
    tm = trace_mask()
    p = json.loads(json.dumps(DEFAULT))
    best = outline_dist(sil_mask(heads_from(p), camp(p)), tm)
    s0 = best
    keys = [('row_w', 0), ('row_w', 1), ('row_w', 2), ('row_z', 0), ('row_z', 1), ('row_z', 2), ('row_r', 0),
            ('row_r', 1), ('row_r', 2), ('crown_u', None), ('crown_z', None), ('crown_r', None), ('base_w', None),
            ('base_r', None), ('lift', None), ('cam_dist', None), ('pitch_px', None)]
    step = 0.04
    for r in range(rounds):
        for (k, i) in keys:
            for sgn in (1, -1):
                q = json.loads(json.dumps(p))
                sc = 0.35 if k in ('row_r', 'crown_r', 'base_r') else (2500.0 if k == 'cam_dist' else (1000.0 if k == 'pitch_px' else 1.0))
                if i is None:
                    q[k] += sgn * step * sc
                else:
                    q[k][i] += sgn * step * sc
                s = outline_dist(sil_mask(heads_from(q), camp(q)), tm)
                if s < best - 1e-3:
                    best, p = s, q
                    break
        step *= 0.6
        print('cloud fit round %d: %.2f px (start %.2f) at 1920 px' % (r, best * 4, s0 * 4), flush=True)
    return p, s0 * 4, best * 4


def overlay_png(p, path, title):
    from PIL import Image, ImageDraw, ImageFont
    from scipy.ndimage import binary_erosion, binary_dilation
    cam = camp(p)
    src = Image.open('/home/claude/q4/wt/studio/04-style/concepts/concept-KF07.png').convert('RGB').resize((960, 540))
    a = np.array(src).astype(np.float32) * 0.55
    sm = sil_mask(heads_from(p), cam, scale=0.5)
    e = sm & ~binary_erosion(sm); e = binary_dilation(e)
    a[e] = (40, 200, 200)
    im = Image.fromarray(a.astype(np.uint8))
    dr = ImageDraw.Draw(im)
    dr.line([(x / 2, y / 2) for (x, y) in TRACE + TRACE[:1]], fill=(240, 90, 110), width=2)
    try:
        fnt = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 18)
    except Exception:
        fnt = None
    dr.text((10, 10), title, fill=(255, 255, 255), font=fnt)
    im.save(path)


def build3():
    """replaces env_cloud.build: returns xs, ys, zs, F, heads"""
    t0 = time.time()
    p = json.load(open(FITJ))['p'] if os.path.exists(FITJ) else DEFAULT
    xs, ys, zs = LC.grid()
    F = np.full((len(xs), len(ys), len(zs)), 150.0, np.float32)
    heads = []
    for (x, y, z, r, g, sq) in sorted(heads_from(p), key=lambda hd: -hd[3]):
        EC.add_sphere(F, xs, ys, zs, x, y, z, r, 0.24 if g else 0.30, sq)
        heads.append((x, y, z, r, 1 if g else 0))
    print('v3 rows %.1f s' % (time.time() - t0), flush=True)
    # 10 mid heads on upward faces only (n_z > 0.45), never on faces turned to the cameras (|n.d| > 0.6)
    u_ax, d_ax, _ = axes()
    V, Nm = EC.surface_points(F, xs, ys, zs)
    sel = (Nm[:, 2] > 0.45) & (np.abs(Nm @ d_ax) < 0.6) & (V[:, 2] > CBASE + 260.0)
    C, Nc = V[sel], Nm[sel]
    idx = np.arange(len(C))
    r_mid = 55.0 + 30.0 * np.array([EC.h(i, 1.7) for i in idx])
    pri = (C[:, 2] - CBASE) / 1000.0 + 0.3 * np.array([EC.h(i, 2.9) for i in idx])
    ch = EC.greedy(C, r_mid, pri, 0.9, max_n=10)
    for i in ch:
        r = r_mid[i]
        c = C[i] - Nc[i] * 0.45 * r
        EC.add_sphere(F, xs, ys, zs, c[0], c[1], c[2], r, 0.25, 0.94)
        heads.append((c[0], c[1], c[2], r, 2))
    # scallops: the outer rim band only (|n.d| < 0.35: the silhouette as the cameras see it), n_z in [-0.1, 0.5]
    # (no warts on tops, review 2.1), 0.7x v2's size (13-25 m), 70 of them
    V, Nm = EC.surface_points(F, xs, ys, zs)
    sel = (np.abs(Nm @ d_ax) < 0.35) & (Nm[:, 2] > -0.10) & (Nm[:, 2] < 0.5) & (V[:, 2] > CBASE + 60.0)
    C, Nc = V[sel], Nm[sel]
    idx = np.arange(len(C))
    r_sc = 13.0 + 12.0 * np.array([EC.h(i, 4.3) for i in idx])
    pri = np.array([EC.h(i, 5.1) for i in idx])
    ch = EC.greedy(C, r_sc, pri, 0.7, max_n=70)
    for i in ch:
        r = r_sc[i]
        c = C[i] - Nc[i] * 0.45 * r
        EC.add_sphere(F, xs, ys, zs, c[0], c[1], c[2], r, 0.45, 1.0)
        heads.append((c[0], c[1], c[2], r, 3))
    # wisps: 4 detached flattened blobs off the trailing south-west (-u) end, low, stepping away and shrinking
    for k, (du, dw, r) in enumerate(((-0.56, 0.10, 46.0), (-0.62, 0.06, 34.0), (-0.67, 0.13, 26.0), (-0.71, 0.08, 20.0))):
        c = du * W0 * u_ax + np.array([0, 0, CBASE + dw * (TOP - CBASE)])
        EC.add_sphere(F, xs, ys, zs, c[0], c[1], c[2], r, 0.2, 0.45)
        heads.append((c[0], c[1], c[2], r, 4))
    plane = (CBASE - zs)[None, None, :].astype(np.float32)
    kf = 30.0
    hh = np.clip(kf - np.abs(F - plane), 0, None) / kf
    F = np.maximum(F, plane) + hh * hh * kf * 0.25
    n2 = LC.lattice_noise(None, 45.0, 2.0, xs, ys, zs)
    n3 = LC.lattice_noise(None, 26.0, 3.0, xs, ys, zs)
    F = F + 4.0 * (0.35 - np.abs(n2)) + 2.5 * n3
    print('v3 field %.1f s' % (time.time() - t0), flush=True)
    return xs, ys, zs, np.clip(F, -150, 150).astype(np.float32), heads


if __name__ == '__main__':
    os.makedirs(os.path.dirname(FITJ), exist_ok=True)
    if 'fit' in sys.argv:
        overlay_png(DEFAULT, os.path.join(ENV, 'bake', 'cloud_v3_overlay_before.png'), 'v3 layout before the fit, over KF07 (rose: trace)')
        p, s0, s1 = fit()
        json.dump(dict(p=p, start_px=round(s0, 2), end_px=round(s1, 2)), open(FITJ, 'w'), indent=1)
        overlay_png(p, os.path.join(ENV, 'bake', 'cloud_v3_overlay_after.png'),
                    'v3 fitted heads over KF07: outline error %.1f -> %.1f px' % (s0, s1))
    else:
        EC.build = build3
        EC.bake()
