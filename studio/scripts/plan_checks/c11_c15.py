"""C11 to C15 (revision 4, on the recorded v8 take). Run: python3 c11_c15.py

C11: the rise off the page, the tilt, the glide and the keyed drift along the board
(the drift and the board items were rev31/drift.py; revision 4 folds them in here).
C12-C13: one pull-back out of the north east window, back east along the north bank
and up to 450 m over the new town, keeping the 2017 window in frame, checked against
the nearest surface in view (board notes, problem 6, and the director's notes on
L33b-L35, where the 2017 building and the seed cloud were out of frame). C14-C15.
"""
import numpy as np
from scipy.integrate import quad
from common import *

# =================== C11 ===================
DESK, FLOOR = 7.75, 7.0
d0, h0 = 0.48, 0.48/np.sqrt(2)
h1 = 1.00
d1 = np.hypot(h0, h1)
RISE = (91.7, 94.7)                 # rise off the page (revision 3.1: 93.9-96.9; title read 90.33-91.83)
P0, P1, PT = 91.7, 96.4, 0.5        # pitch -45 -> -4 with 0.5 s quintic ramps
G0, G1, gd0, gd1 = 94.2, 96.8, 7.7, 5.5
LET = 0.127
T11 = np.array([96.2, 96.8, 98.1, 100.6, 103.6, 106.1, 109.7, 111.0, 112.7])
X11 = np.array([1.00, 1.01, 1.06, 1.55, 2.60, 3.32, 3.72, 3.88, 4.00])
V11 = np.array([0.00, 0.03, 0.06, 0.30, 0.40, 0.20, 0.12, 0.12, 0.00])
A11 = np.gradient(V11, T11); A11[0] = 0; A11[-1] = 0
segs11 = [herm5(X11[i], V11[i], A11[i], X11[i+1], V11[i+1], A11[i+1], T11[i+1]-T11[i]) for i in range(len(T11)-1)]
def p11(t, d=0):
    if t < T11[0]: return X11[0] if d == 0 else 0.0
    if t > T11[-1]: return X11[-1] if d == 0 else 0.0
    i = min(max(np.searchsorted(T11, t, side='right')-1, 0), len(segs11)-1); return float(segs11[i](t-T11[i], d))
def dist11(t): return ease(t, G0, G1, gd0, gd1)
def pitch11(t):
    ts = np.linspace(P0, min(max(t, P0), P1), 400)
    cruise = (45-4)/(P1-P0-PT)
    rate = np.array([cruise*min(1, S((x-P0)/PT), S((P1-x)/PT)) for x in ts])
    return -45+np.trapezoid(rate, ts)
ITEMS = [('English (must-read)', 95.7, 97.5, 0.30, 1.37), ('German/French (recognition)', 95.7, 96.8, 0.45, 1.85),
         ('next-word sentence and "cup"', 98.1, 100.6, 0.45, 1.96), ('diagram (line 31)', 102.5, 105.5, 2.15, 2.90),
         ('callout sentence, arcs, "cup" (line 32)', 106.1, 110.8, 3.15, 4.66)]

# =================== C12-C13 ===================
XF, YW, ZW = -700.0, 83.0, 8.65     # the north east window's centre at the outer face
C12_T0 = 112.7                       # starts backing toward the window (C11's drift has stopped)
INSIDE = 2.5                         # camera to the window's inner face at C12's start (5.5 m from the board; the inner face is 8.0 m from it)
T_OUT = 115.5                        # at the outer face (crossing the 0.3 m reveal at <= 0.3 m/s, 114.5-115.5)
T_ARR = 127.0                        # over x +1.70 km at 450 m, retreat speed eased to about 3 %
RMAX, DSW = 1.1, 15.0                # pull-back log-rate while the window is near; ease from 15 m out
XEND = 1700.0
KAPPA = 0.42                         # the seed's height above the window = KAPPA x the camera's distance
def roof(x, y):
    if -50 <= y <= 30: return None                       # the river band
    if -1200 <= x <= XF or XF+60 <= x <= -300: return 12.0
    if -300 < x <= 600: return None if (-200 <= x <= 800 and -500 <= y <= 500) else 18.0
    if 600 < x <= 1700: return 25.0
    return None
def path12(d):
    x = XF+d; zr = ZW+d*np.tan(np.radians(25))*S(min(d/80, 1.0))
    z = zr if zr < 430 else 430+20*(1-np.exp(-(zr-430)/20))
    return np.array([x, YW, z])
def pitch12(t):
    if t < 119.5: return -4.0
    if t < 122.0: return ease(t, 119.5, 122.0, -4.0, -13.0)
    if t < 122.5: return -13.0
    return ease(t, 122.5, 127.0, -13.0, -8.0)
def focal12(t): return log_ease(t, 115.5, 118.5, 65, 28)
def near12(o, pitch, f, nv=17, nh=13):
    best = 1e18
    for d in frame_rays(pitch, 0, f, nv, nh):
        c = []
        if d[0] < 0 and o[0] > XF:
            s = (XF-o[0])/d[0]; p = o+s*d
            if 0 <= p[2] <= 12 and abs(p[1]-YW) <= 8 and not (7.9 <= p[2] <= 9.2 and abs(p[1]-YW) <= 0.5): c.append(s)
        if d[2] < 0:
            c.append(o[2]/(-d[2]))
            for zr in (12.0, 18.0, 25.0):
                if o[2] > zr:
                    s = (o[2]-zr)/(-d[2]); p = o+s*d
                    if roof(p[0], p[1]) == zr: c.append(s)
        if c: best = min(best, min(c))
    return best
def sim12(dt=1/120):
    DEND = XEND-XF; t, d, out, H, tsw = T_OUT, 0.3, [], None, None
    while t < T_ARR:
        o = path12(d); f = focal12(t); pit = pitch12(t)
        dn = near12(o, pit, f); e = 0.01; vdir = np.linalg.norm(path12(d+e)-o)/e
        if H is None and d < DSW: r = RMAX*S((t-T_OUT)/0.6)
        else:
            if H is None: tsw = t; H = herm5(np.log(d), RMAX, 0, np.log(DEND), 0.03, 0, T_ARR-t)
            r = float(H(t-tsw, 1))
        out.append((t, d, o[0], o[2], pit, f, r, r*d*vdir/dn, r*d*vdir))
        d = d*np.exp(r*dt) if H is None else float(np.exp(H(t+dt-tsw))); t += dt
    return np.array(out), tsw

# =================== C14-C15 ===================
C14 = (126.5, 134.3)                 # the descent 450 -> 22 m, arriving 17 m east of the face (line 38 at 134.40)
C14_PUSH = (136.5, 138.7)            # 17 -> 8 m during line 39
C14_PITCH = (126.5, 133.2)
C14_ZOOM = (127.2, 130.2)
LIFT = 139.66                        # "river" lifts on "turn"
END = 145.4                          # the fade lands with the last chord (last word ends 142.39)

if __name__ == '__main__':
    print('== C11 inside the 2017 office ==')
    rise_e = np.log(d1/d0); zoom_e = np.log(135/65)
    print(f' rise {h0:.2f} -> {h1:.2f} m above the desk over {RISE}: {d0} -> {d1:.2f} m from the page, peak {QPEAK*rise_e/(RISE[1]-RISE[0]):.3f}/s; '
          f'zoom 135 -> 65 mm peak {QPEAK*zoom_e/(RISE[1]-RISE[0]):.3f}/s ({zoom_e/rise_e:.2f} of the rise)')
    print(f' pitch -45 -> -4 over {P0}-{P1}: cruise {(45-4)/(P1-P0-PT):.2f} deg/s; glide {gd0} -> {gd1} m over {G0}-{G1}: '
          f'peak {QPEAK*(gd0-gd1)/(G1-G0):.2f} m/s')
    for t in np.arange(94.5, 96.6, 0.1):
        p = pitch11(t); dd = dist11(t)
        top = np.degrees(np.arctan((1.55-1.75)/dd)); bot = np.degrees(np.arctan((1.42-1.75)/dd))
        if top-p <= tsv(65) and p-bot <= tsv(65) and LET*pxpm(dd, 65) >= 70:
            print(f' the English is inside title-safe and at 70 px or more from {t:.1f} s (pitch {p:.1f}, {dd:.2f} m, {LET*pxpm(dd,65):.0f} px)'); break
    tt = np.arange(T11[0], T11[-1], 0.001); vv = np.array([p11(t, 1) for t in tt])
    print(f' drift: peak {vv.max():.3f} m/s at {tt[vv.argmax()]:.2f}; never negative: {vv.min() >= -1e-9}')
    PXM = lambda t: pxpm(dist11(t), 65)
    for name, a, b, x0, x1 in ITEMS:
        ts = np.arange(a, b+1e-9, 0.01)
        worst = max(max(abs(x0-p11(t)), abs(x1-p11(t)))-0.9*18/65*dist11(t) for t in ts)
        sp = max(abs(p11(t, 1))*PXM(t) for t in ts)
        print(f'  {name:40s} {a}-{b}: camera {p11(a):.2f}->{p11(b):.2f} m; worst edge past title-safe {worst*100:+.1f} cm (<= 0 passes); drift <= {sp:.0f} px/s')
    for t in (98.1, 100.6, 103.6, 106.1, 109.7, 110.4, 112.7):
        print(f'   t={t}: camera {p11(t):.2f} m from the south wall, {p11(t,1):.3f} m/s = {p11(t,1)*PXM(t):.0f} px/s; '
              f'frame {p11(t)-dist11(t)*18/65:.2f}-{p11(t)+dist11(t)*18/65:.2f} m')

    print('\n== C12-C13: the pull-back from the north east window ==')
    print(f' inside: {INSIDE} m to the inner face from {C12_T0}; through the 0.3 m reveal 114.5-115.5 at <= 0.3 m/s '
          f'(0.45 m head clearance: 0.3/0.45 = {0.3/0.45:.2f}/s, cap 0.7)')
    print(f' inside, backing {INSIDE} m over 112.7-114.5 (average {INSIDE/1.8:.2f} m/s, peak about 2.4 m/s) with the north wall 3.7 m away in frame: {2.4/3.7:.2f}/s (cap 0.7)')
    o, tsw = sim12()
    p_ = o[:, 4]; dp = np.gradient(p_, o[:, 0])
    print(f' outside from {T_OUT}: ease from {tsw:.2f}; peak rate against the nearest surface in view {o[:,7].max():.3f}/s at '
          f'{o[o[:,7].argmax(),0]:.2f} s (tracking cap 1.4: the window is the centred subject); peak speed {o[:,8].max():.0f} m/s; '
          f'pitch rate peak {abs(dp).max():.2f} deg/s')
    zr12 = max(np.log(65/28)*dS((t-115.5)/3.0)/3.0 - max(np.interp(t, o[:, 0], o[:, 6]), np.log(1.15)) for t in np.arange(115.5, 118.5, 0.01))
    print(f' zoom 65 -> 28 (115.5-118.5): peak {peak_log_rate(65, 28, 3.0):.3f}/s; zoom minus the pull-back rate (max) {zr12:.3f} (<= 0 passes)')
    worst_win, worst_seed = -99, -99
    for row in o:
        t, d, x, z, pit, f = row[:6]
        dep = np.degrees(np.arctan2(z-ZW, d)); win = -dep-pit             # window angle from centre (+ up)
        zs = min(ZW+KAPPA*d, 600.0); seed = np.degrees(np.arctan2(zs-z, d))-pit
        worst_win = max(worst_win, abs(win)-tsv(f))
        if t >= 120.41 and zs < 600: worst_seed = max(worst_seed, seed-tsv(f))
    print(f' the window: worst past title-safe {worst_win:+.2f} deg; the seed (from line 35, 2:00.41, until it reaches 600 m): '
          f'worst past title-safe {worst_seed:+.2f} deg (<= 0 passes)')
    tin = next(row[0] for row in o if row[0] > 118 and np.degrees(np.arctan2(min(ZW+KAPPA*row[1], 600)-row[3], row[1]))-row[4] < halfv(row[5])-3)
    print(f' the seed cloud is first wholly in frame (its top 3 deg inside the frame top) at {tin:.2f} s')
    dseed = (600-ZW)/KAPPA; tseed = o[np.argmax(o[:, 1] >= dseed), 0]
    print(f' the seed reaches the deck height (600 m) when the camera is {dseed:.0f} m out, at {tseed:.2f} s')
    for tt in (114.07, 116.27, 116.84, 118.0, 119.56, 120.41, 121.0, 122.0, 123.0, 123.92, 124.56, 125.5, 126.1, 127.0):
        i = np.argmin(abs(o[:, 0]-tt))
        if tt < T_OUT: print(f'   t={tt}: inside the office / in the reveal'); continue
        t, d, x, z, pit, f, r, rn, sp = o[i]
        dep = np.degrees(np.arctan2(z-ZW, d)); zs = min(ZW+KAPPA*d, 600.0)
        print(f'   t={tt:6.2f}: {d:7.1f} m from the window (x {x:7.1f}, z {z:5.1f}), pitch {pit:6.1f}, {f:4.1f} mm, window '
              f'{ypx(-dep-pit, f):5.0f} px, seed (z {zs:5.0f}) {ypx(np.degrees(np.arctan2(zs-z, d))-pit, f):5.0f} px from centre; {sp:6.0f} m/s')

    print('\n== C14-C15 ==')
    val, _ = quad(lambda z: 1/(0.7*np.hypot(17, z-24)) if z > 24 else 1/(0.7*17), 22, 450)
    print(f' C14 descent 450 -> 22 m with the face 17 m away: {val:.2f} s before eases; planned {C14[1]-C14[0]:.1f} s ({C14})')
    print(f' C14 pitch -8 -> 0 {C14_PITCH}: {QPEAK*8/(C14_PITCH[1]-C14_PITCH[0]):.2f} deg/s; zoom 28 -> 35 {C14_ZOOM}: '
          f'{pct(peak_log_rate(28, 35, C14_ZOOM[1]-C14_ZOOM[0])):.2f} %/s; push 17 -> 8 m {C14_PUSH}: peak {peak_log_rate(17, 8, C14_PUSH[1]-C14_PUSH[0]):.2f}/s')
    u12 = np.log(17/12)/np.log(17/8)
    from scipy.optimize import brentq
    t12 = C14_PUSH[0]+brentq(lambda u: S(u)-u12, 0, 1)*(C14_PUSH[1]-C14_PUSH[0])
    print(f' line 39 text: 70 px from 12 m, reached at {t12:.2f}; 105 px at 8 m; read {t12:.2f}-{LIFT} ({LIFT-t12:.2f} s for 7 words)')
    print(f' C15 22 -> 300 m with the word from {LIFT}: {np.log(300/22):.2f} e-folds in 3.0 s = {np.log(300/22)/3:.2f}/s average; '
          f'300 m at {LIFT+3.0:.2f} (line 40 ends 142.39); fade {END-1.0:.1f}-{END}')
    print(f' line 38 at 17 m and 35 mm: frame {17*36/35:.2f} m wide, {pxpm(17, 35):.1f} px/m; seated figures (seat to head about 0.9 m) '
          f'{0.9*pxpm(17,35):.0f} px, standing 1.7 m {1.7*pxpm(17,35):.0f} px')
