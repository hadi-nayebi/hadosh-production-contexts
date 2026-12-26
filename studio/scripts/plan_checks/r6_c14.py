"""Revision 6 copy of r5_act4.py for C14 only (read the C14 section of its output): the descent lands 11 m east of
her facade (revision 5: 15 m), between her window and the family's, and the zoom runs 24 -> 42 mm (revision 5: 35 mm).
The C12-C13 sections it also prints are revision 5's; revision 6's Act 4 changes are in r6_act4.py and r6_plant.py.

Revision 5, lines 33-40: C12-C13 pull back from the 2017 window all the way out over the
sea to line 5's vantage, so the newborn cloud's swell is seen side-on (rules fault F07,
story fix D), the power station off the seed's line (F22), C14's descent to her block and
the continuous push to her window (lines 37-39), and "river" (line 40).
Run: python3 r5_act4.py

Times: C11's drift ends 1:51.5; C12 backs 2.5 m to the north east window's inner face by
1:53.5, crosses the 0.3 m reveal 1:53.5-1:54.5 at <= 0.3 m/s, and is 3 m out at 1:56.84
(line 34's start), so the window, its open leaves and the brick round it are in frame:
no flat honey block. The pull-back then rises and runs east to (x +3.00 km, 1,000 m),
1,150 m off the cliff line, arriving as the swell starts.
"""
import numpy as np
import c11_c15 as P
import r5_c4c6 as Q
from common import *
from text import lora

XW, YW, ZW = P.XF, P.YW, P.ZW          # the north east window's outer face centre
PLANT = (300.0, -750.0)
T_OUT = 114.5
T_ARR = 126.0
XV, ZV = 3000.0, 1000.0               # line 5's vantage (C3's end)
KAPPA = 0.42
def path(d):
    x = XW+d
    zr = ZW+d*np.tan(np.radians(25))*S(min(d/80, 1.0))
    z = zr if zr < 950 else 950+50*(1-np.exp(-(zr-950)/50))
    return np.array([x, YW, z])
P.path12 = path
P.T_OUT, P.T_ARR, P.XEND = T_OUT, T_ARR, XV
def pitch12(t):
    if t < 119.0: return -4.0
    if t < 121.5: return ease(t, 119.0, 121.5, -4.0, -13.0)
    if t < 122.0: return -13.0
    return ease(t, 122.0, 125.5, -13.0, 0.0)          # level at the vantage: the wall side-on
P.pitch12 = pitch12
def focal12(t):
    if t < 117.5: return log_ease(t, 114.5, 117.5, 65, 28)
    return log_ease(t, 121.0, 124.0, 28, 24)
P.focal12 = focal12
SEED600 = 122.83                        # the seed reaches 600 m (printed below) and spreads east as the film
FILM_COAST = 125.2                      # its east edge reaches the cliff line
SWELL = (125.3, 127.6)                  # line 5's curve, 2.5 s, seen side-on from the vantage
def film_edge(t):
    if t < SEED600: return None
    return XW+(1850-XW)*S((t-SEED600)/(FILM_COAST-SEED600))
_near = P.near12
def near13(o, pitch, f, nv=17, nh=13):
    best = _near(o, pitch, f, nv, nh)
    e = film_edge(P_T[0])
    if e is not None:
        for d in frame_rays(pitch, 0, f, 13, 9):
            if d[2] != 0:
                s_ = (600-o[2])/d[2]
                if s_ > 0 and (o+s_*d)[0] <= e: best = min(best, s_)
    return best
P_T = [0.0]

def sim(dt=1/120):
    DEND = XV-XW; t, d, out, H, tsw = T_OUT, 0.3, [], None, None
    while t < T_ARR:
        P_T[0] = t
        o = path(d); f = focal12(t); pit = pitch12(t)
        dn = near13(o, pit, f); e = 0.01; vdir = np.linalg.norm(path(d+e)-o)/e
        if H is None and d < 15.0: r = P.RMAX*S((t-T_OUT)/0.6)
        else:
            if H is None: tsw = t; H = herm5(np.log(d), P.RMAX, 0, np.log(DEND), 0.03, 0, T_ARR-t)
            r = float(H(t-tsw, 1))
        out.append((t, d, o[0], o[2], pit, f, r, r*d*vdir/dn, r*d*vdir))
        d = d*np.exp(r*dt) if H is None else float(np.exp(H(t+dt-tsw))); t += dt
    return np.array(out), tsw

def seed_xyz(dcam):
    return np.array([XW, YW, ZW+min(KAPPA*dcam, 600-ZW)])

if __name__ == '__main__':
    print('== C12 inside and through the reveal ==')
    print(' backs 2.5 m to the inner face over 111.5-113.5 (peak about 2.3 m/s; the north wall 3.7 m away in frame: '
          f'{2.3/3.7:.2f}/s, cap 1.4); the reveal 113.5-114.5 at <= 0.3 m/s')
    o, tsw = sim()
    print(f'\n== C12-C13 outside, from {T_OUT}: ease from {tsw:.2f}; peak rate vs nearest {o[:,7].max():.3f}/s at {o[o[:,7].argmax(),0]:.2f} '
          f'(tracking cap 1.4 while the window is centred, to about 125); peak speed {o[:,8].max():.0f} m/s')
    zr = max(np.log(65/28)*dS((t-114.5)/3.0)/3.0-max(np.interp(t, o[:, 0], o[:, 6]), np.log(1.15)) for t in np.arange(114.5, 117.5, 0.01))
    print(f' zoom 65 -> 28 (114.5-117.5) minus the pull-back rate (max) {zr:.3f} (<= 0 passes); 28 -> 24 over 121.0-124.0 rides it too')
    pr = np.gradient(o[:, 4], o[:, 0]); print(f' pitch rate peak {abs(pr).max():.2f} deg/s (cap 10)')
    seed600 = None
    print(' t        dist     x        z     pitch  f    window px  seed px   plant px (x, stack top y)')
    for tt in (116.84, 117.5, 118.0, 119.0, 119.56, 120.41, 121.0, 122.0, 123.0, 123.92, 124.56, 125.0, 125.5, 125.99):
        i = np.argmin(abs(o[:, 0]-tt)); t, d, x, z, pit, f = o[i, :6]
        cam = np.array([x, YW, z])
        wy = project(cam, pit, 0, f, [XW, YW, ZW])[1]
        sx, sy, sF = project(cam, pit, 0, f, seed_xyz(d))
        px_, py_, pF = project(cam, pit, 0, f, [PLANT[0], PLANT[1], 180.0])
        pl = f'{px_:7.0f}, {py_:5.0f}' if pF > 0 and abs(px_) < 960 else ' out of frame'
        print(f' {t:7.2f} {d:8.1f} {x:8.1f} {z:7.1f} {pit:6.1f} {f:5.1f} {wy:8.0f} {sy:8.0f}   {pl}')
    # the seed and the plant never share a part of the frame
    worst = 1e9; when = None
    for row in o:
        t, d, x, z, pit, f = row[:6]
        cam = np.array([x, YW, z])
        px_, py_, pF = project(cam, pit, 0, f, [PLANT[0], PLANT[1], 180.0])
        sx, sy, sF = project(cam, pit, 0, f, seed_xyz(d))
        if pF > 0 and abs(px_) < 960 and abs(py_) < 540:
            sep = np.hypot(px_-sx, py_-sy)
            if sep < worst: worst, when = sep, t
        if seed600 is None and seed_xyz(d)[2] >= 599.9: seed600 = (t, d)
    print(f' the power station is in frame from {min((r[0] for r in o if (lambda c: (lambda p: p[2] > 0 and abs(p[0]) < 960)(project(c, r[4], 0, r[5], [PLANT[0], PLANT[1], 180.0])))(np.array([r[2], YW, r[3]]))), default=None)}; '
          f'least screen distance between its stack tops and the seed {worst:.0f} px at {when} (the seed is a film from 600 m on)')
    print(f' the seed reaches the deck height (600 m) at {seed600[0]:.2f}, camera {seed600[1]:.0f} m out')
    i = np.argmin(abs(o[:, 0]-125.5)); x, z = o[i, 2], o[i, 3]
    D = 1850-x
    print(f'\n== the swell seen side-on from line 5\'s vantage ==\n camera at 125.5: x {x:.0f}, z {z:.0f} m ({x-1850:.0f} m off the cliff line), pitch 0, 24 mm; '
          f'the wall top at full height {np.degrees(np.arctan((1400-z)/(x-1850))):.1f} deg, base {np.degrees(np.arctan((z-600)/(x-1850))):.1f} deg '
          f'(title-safe {tsv(24):.1f}): the swell 125.3-127.6 is wholly in frame while the top stays under 1,000 m + 0.38 x the distance (checked after C14)')
    # ---- C14 ----
    print('\n== C14: down to her block, then the push to her window ==')
    XL = Q.XF+11.0
    Q.A4, Q.B4, Q.C4P = np.array([XV, ZV]), np.array([2020., 450.]), np.array([XL, 22.0])
    pts = [Q.A4+(Q.B4-Q.A4)*u for u in np.linspace(0, 0.85, 200)]
    for u in np.linspace(0, 1, 120):
        P0, P2 = Q.A4+(Q.B4-Q.A4)*0.85, Q.B4+(Q.C4P-Q.B4)*0.15
        pts.append((1-u)**2*P0+2*(1-u)*u*Q.B4+u*u*P2)
    pts += [Q.B4+(Q.C4P-Q.B4)*u for u in np.linspace(0.15, 1, 300)]
    Q.pts = np.array(pts); Q.seg = np.r_[0, np.cumsum(np.hypot(*np.diff(Q.pts, axis=0).T))]
    Q.C4_T0, Q.C4_T1, Q.C4_EIN = 127.0, 134.4, 1.6
    Q.y4 = herm5(YW, 0.0, 0.0, 0.0, 0.0, 0.0, 7.4)
    Q.pitch4 = lambda t: 0.0 if t < 127.6 else (ease(t, 127.6, 130.5, 0, -5) if t < 130.5 else ease(t, 130.5, 133.5, -5, 0))
    Q.C4_FOCAL = (128.5, 133.5)
    Q.focal4 = lambda t: log_ease(t, 128.5, 133.5, 24, 42)
    from scipy.optimize import brentq
    tout = brentq(lambda x: Q.run4(x)[-1, 0]-134.4, 128.5, 134.3, xtol=0.01); R = Q.run4(tout)
    print(f' C14 127.0-{R[-1,0]:.2f}: peak rate vs nearest {R[:,5].max():.3f}/s (cap {R[R[:,5].argmax(),6]:.2f}); ease-out from {tout:.2f}')
    for zz in (900, 600, 450, 300, 150, 60, 30):
        i = np.argmax(R[:, 3] <= zz); print(f'   {zz:4d} m at {R[i,0]:.2f} (x {R[i,2]:.0f})')
    zr = max(np.log(42/24)*dS((t-128.5)/5.0)/5.0-np.interp(t, R[:, 0], R[:, 5]) for t in np.arange(128.5, 133.5, 0.01))
    print(f' zoom 24 -> 42 mm over 128.5-133.5 minus the camera rate (max) {zr:.3f} (<= 0 passes)')
    ASAFE = np.degrees(np.arctan(0.93*10.125/24)); worst = -99
    for tt in np.arange(SWELL[0], SWELL[1]+0.01, 0.05):
        if tt < 127.0:
            i = np.argmin(abs(o[:, 0]-min(tt, o[-1, 0]))); x, z, pit = o[i, 2], o[i, 3], 0.0
        else:
            i = np.argmin(abs(R[:, 0]-tt)); x, z, pit = R[i, 2], R[i, 3], Q.pitch4(tt)
        top = 600+800*S((tt-SWELL[0])/(SWELL[1]-SWELL[0]))
        a_top = np.degrees(np.arctan((top-z)/(x-1850)))-pit; a_base = np.degrees(np.arctan((z-600)/(x-1850)))+pit
        worst = max(worst, a_top-ASAFE, a_base-ASAFE)
    print(f' the swell {SWELL}: the wall top and base inside action-safe (93 %: {ASAFE:.2f} deg) throughout: worst {worst:+.2f} deg (<= 0 passes)')
    # the push: 15 m at 134.3 -> 13.2 m at 136.26 -> 8 m at 138.6, C2-continuous
    v_land = 0.5
    p1 = herm5(15.0, -v_land, 0, 13.2, -1.2, 0, 136.26-134.4)
    p2 = herm5(13.2, -1.2, 0, 8.0, 0.0, 0, 138.6-136.26)
    def dpush(t): return float(p1(t-134.4)) if t < 136.26 else float(p2(t-136.26))
    def vpush(t): return float(p1(t-134.4, 1)) if t < 136.26 else float(p2(t-136.26, 1))
    pk = max(abs(vpush(t))/dpush(t) for t in np.arange(134.4, 138.6, 0.01))
    print(f' push 15 -> 13.2 m (134.4-136.26) -> 8 m (138.6): peak {pk:.3f}/s (axial cap 0.7); never stops before 138.6')
    LH8 = 22/45.0*pxpm(8, 35)
    tread = next(t for t in np.arange(136.0, 138.6, 0.005) if 22/45.0*pxpm(dpush(t), 35)/1.28 >= 63)
    print(f' line 39 "Meet me by the river / at six.": line height {LH8:.0f} px at 8 m (em {LH8/1.28:.0f}); em >= 63 from {tread:.2f}; '
          f'read {tread:.2f}-139.66 ({139.66-tread:.2f} s for 7 words: 2.10 needed); first line {lora.width("Meet me by the river", LH8):.0f} px wide at 8 m')
    for t in (134.4, 135.3, 136.26):
        d = dpush(t); W = d*36/35
        print(f' line 38 at {t}: {d:.1f} m, frame {W:.2f} m wide (title-safe {0.9*W:.2f}; the three windows span 11.8 m); '
              f'seated figure {0.9*pxpm(d, 35):.0f} px, standing {1.7*pxpm(d, 35):.0f} px; push {abs(vpush(t))/d*960:.0f} px/s at the frame edge')
    print(f' line 40 "river": line height {22/45*pxpm(8, 35):.0f} px at 22 m and 8 m; the camera keeps it at that size as it rises (em {22/45*pxpm(8,35)/1.28:.0f})')
