"""Shot plan revision 8.2 (R82-5): C15's closing rise as one eased curve, checked on the plan camera.

Run: python3.13 r82_c15.py [--a A --b B --zend Z]   (python3.13: gpdraw needs bpy; writes out_rev82/r82_c15.txt)

The projected image speed per drawing (10 a second) of the plan camera (campath.cam_at): a 64 x 36 grid of screen
samples is ray-cast into the scene (every building within 4 km as its box, the ground, the deck's underside; sky samples
dropped), and the world point each sees is projected again 0.1 s later; the median screen displacement is the image speed (a stand-in for G8's median over tracked features; the river word,
which the camera follows, is not a world point). Also the 90th percentile (the fastest surfaces, e.g. the near roof).
Pass: from 2:20.0 to the fade (2:24.4) no median under 45 px/s, no 90th percentile over 1,000 px/s, and the camera's climb
rate never falls before the fade (one eased rise: no swoop, settle and rise again).
"""
import os, sys, math, argparse
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..', 'boards')]
import campath as CP
import world as Wd
from gpdraw import Cam


def scene_boxes():
    B = []
    for b in Wd.CITY:
        if math.hypot(float(b.c[0])-CP.XW_, float(b.c[1])) > 4000.0:
            continue
        B.append((b.x0, b.y0, 0.0, b.x1, b.y1, float(b.h)))
    return np.array(B, float)


def raycast(cam, boxes, nx=64, ny=36):
    """the world point each screen sample sees: the nearest of the buildings (boxes), the ground (z 0) and the deck's
    underside (z = BASE, west of the face); sky samples are dropped"""
    xs = (np.arange(nx)+0.5)/nx*1920; ys = (np.arange(ny)+0.5)/ny*1080
    X, Y = np.meshgrid(xs, ys)
    d = (cam.right[None, :]*((X.ravel()-960)/cam.fpx)[:, None]+cam.up[None, :]*((540-Y.ravel())/cam.fpx)[:, None]
         + cam.fwd[None, :])
    o = cam.pos
    tbest = np.full(len(d), np.inf)
    with np.errstate(divide='ignore', invalid='ignore'):
        tg = np.where(d[:, 2] < -1e-9, -o[2]/d[:, 2], np.inf)
        tu = np.where(d[:, 2] > 1e-9, (Wd.BASE-o[2])/d[:, 2], np.inf)
        xu = o[0]+tu*d[:, 0]
        tu = np.where(xu < 1850.0, tu, np.inf)
        tbest = np.minimum(tg, tu)
        inv = 1.0/np.where(np.abs(d) < 1e-12, 1e-12, d)
        for k in range(0, len(boxes), 400):
            bx = boxes[k:k+400]
            t1 = (bx[None, :, :3]-o[None, None, :])*inv[:, None, :]
            t2 = (bx[None, :, 3:]-o[None, None, :])*inv[:, None, :]
            tn = np.minimum(t1, t2).max(axis=2); tf = np.maximum(t1, t2).min(axis=2)
            hit = (tf >= tn) & (tf > 0.05)
            th = np.where(hit, np.maximum(tn, 0.05), np.inf).min(axis=1)
            tbest = np.minimum(tbest, th)
    ok = np.isfinite(tbest)
    return o[None, :]+d[ok]*tbest[ok, None]


def speeds(boxes, t, dt=0.1):
    def cam(tt):
        p, pi, ya, f = CP.cam_at(tt)
        return Cam(p, pi, ya, f)
    a, b = cam(t), cam(t+dt)
    P = raycast(a, boxes)
    if len(P) < 10:
        return 0.0, 0.0, len(P)
    xa, ya_, za = a.px(P); xb, yb, zb = b.px(P)
    d = np.hypot(xb-xa, yb-ya_)/dt
    return float(np.median(d)), float(np.percentile(d, 90)), int(len(P))


def run(P, ts):
    return [(t,)+speeds(P, t) for t in ts]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--a', type=float, default=None); ap.add_argument('--b', type=float, default=None)
    ap.add_argument('--zend', type=float, default=None)
    ap.add_argument('--back', default=None, help='k,a,b,c,d')
    ap.add_argument('--quiet', action='store_true')
    o = ap.parse_args()
    tuned = o.a is not None or o.b is not None or o.zend is not None or o.back is not None
    if o.back:
        CP.C15_BACK = tuple(float(v) for v in o.back.split(','))
    if tuned:
        CP.c15_shape(o.a, o.b)
        if o.zend is not None:
            CP.C15_ZEND = o.zend
    P = scene_boxes()
    ts = np.round(np.arange(139.0, 145.31, 0.1), 2)
    new = run(P, ts)
    L = [f'C15 on the plan camera (a {CP.C15_A}, b {CP.C15_B}, camera end {CP.C15_ZEND} m, pass-back {CP.C15_BACK}): image speed px/s at 1080p',
         '   t    word h  cam z   median    p90']
    for (t, m, p9, n) in new:
        L.append(f'{t:6.1f} {CP.river_word_h(t):7.1f} {CP.cam_at(t)[0][2]:6.1f} {m:8.0f} {p9:6.0f}')
    seg = [(t, m, p9) for (t, m, p9, n) in new if 140.0 <= t < 144.4]
    mins = min(m for _, m, _ in seg); mx90 = max(p for _, _, p in seg)
    peak, worst = 0.0, 9.0
    for _, m, _ in seg:
        peak = max(peak, m)
        if peak > 0:
            worst = min(worst, m/peak)
    zs = [CP.cam_at(t)[0][2] for t in np.arange(139.66, 144.41, 0.05)]
    vz = np.diff(zs)/0.05
    mono = bool(np.all(np.diff(vz) > -1e-3))
    ok = mins >= 45.0 and mx90 <= 1000.0 and mono
    L.append(f'2:20.0-2:24.4: slowest median {mins:.0f} px/s (pass 45 or more; G8 floor 10, v6 13), fastest p90 {mx90:.0f} px/s '
             f'(pass 1,000 or less; v6 about 1,800 on the near roof), camera climb rate never falling before the fade: {mono} '
             f'(lowest median / running peak {worst:.2f}: the drop from the facade pass to the far view is perspective, the camera '
             f'itself only accelerates): {"PASS" if ok else "FAIL"}')
    txt = '\n'.join(L)
    if not o.quiet:
        print(txt)
    else:
        print(L[-1])
    if not tuned:
        os.makedirs(os.path.join(HERE, 'out_rev82'), exist_ok=True)
        open(os.path.join(HERE, 'out_rev82', 'r82_c15.txt'), 'w').write(txt+'\n')


if __name__ == '__main__':
    main()
