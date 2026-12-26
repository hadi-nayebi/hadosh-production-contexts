"""Revision 5: C4 down to HER window (line 14 answers the film's own search), C5's truck
along the opening block's top floor (four rooms on a 4.5 m pitch), C6's rise from 22 m,
and the yaw toward the power station that begins in line 21.
Run: python3 r5_c4c6.py

Geometry (shot plan §3, revision 5):
- the opening block is 6 storeys; its top-floor windows (2.8 m double casements) are
  centred at 22 m on a 4.5 m pitch along its east face (x 1,650.7); room 1 is the hero
  window (y 0), rooms 2-4 are at y +4.5, +9.0, +13.5; the flat at y -4.5 is the young man's
  (line 38). Roof 25.5 m, with a skylight over each top-floor room. Block y -9 to +18.
- the dormer row is gone. New-town roofs 25 m (x 0.6-1.635 km).
- the deck has no visible end (no north edge in the ray cast); C3 ends 1,150 m out (x 3.00 km).
- word line height = height / 45 (revision 5): at 22 m, 0.489 m = em 0.382 m.
"""
import numpy as np
from scipy.optimize import brentq
from common import *
from text import lora, hand

FACE, BASE, TOP = 1850.0, 600.0, 1400.0
XF, ZROOF, YB = 1650.7, 25.5, (-9.0, 18.0)
PITCH_R = 4.5
D5 = 13.5                       # camera distance from the face in C5
XC = XF+D5
ZW = 22.0                       # window centres
LAW = 45.0
LH22 = ZW/LAW                   # 0.489 m line height at the windows
F5 = 45.0                       # C5's lens (revision 5: 45 mm, so two rooms on a 4.5 m pitch fit with room to read)
PXPM5 = pxpm(D5, F5)            # 177.8 px/m
EM_PX = LH22/1.28*PXPM5

# ---------- C4 ----------
C4_T0, C4_T1, C4_EIN, C4_EOUT = 35.4, 43.4, 1.6, 1.0
C4_FOCAL = (36.0, 41.6)
VC = 1.4
def hit4(o, d):
    b = []
    if o[0] > FACE and d[0] < 0:
        s = (FACE-o[0])/d[0]; p = o+s*d
        if BASE <= p[2] <= TOP: b.append(s)
    if d[2] > 0 and o[2] < BASE:
        s = (BASE-o[2])/d[2]; p = o+s*d
        if p[0] < FACE: b.append(s)
    if d[2] < 0:
        b.append(o[2]/(-d[2]))
        if o[2] > 25:
            s = (o[2]-25)/(-d[2]); p = o+s*d
            if 600 <= p[0] <= 1635: b.append(s)
        if o[2] > ZROOF:
            s = (o[2]-ZROOF)/(-d[2]); p = o+s*d
            if 1635 <= p[0] <= XF and YB[0] <= p[1] <= YB[1]: b.append(s)
    if o[0] > XF and d[0] < 0:
        s = (XF-o[0])/d[0]; p = o+s*d
        if 0 <= p[2] <= ZROOF and YB[0] <= p[1] <= YB[1]: b.append(s)
    b = [v for v in b if v > 1e-6]
    return min(b) if b else None

A4, B4, C4P = np.array([3000., 1000.]), np.array([2020., 450.]), np.array([XC, ZW])
pts = [A4+(B4-A4)*u for u in np.linspace(0, 0.85, 200)]
for u in np.linspace(0, 1, 120):
    P0, P2 = A4+(B4-A4)*0.85, B4+(C4P-B4)*0.15
    pts.append((1-u)**2*P0+2*(1-u)*u*B4+u*u*P2)
pts += [B4+(C4P-B4)*u for u in np.linspace(0.15, 1, 300)]
pts = np.array(pts); seg = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
def at(s): return np.array([np.interp(s, seg, pts[:, 0]), np.interp(s, seg, pts[:, 1])])
C4_TB = 39.1
def pitch4(t):
    if t < C4_TB: return ease(t, C4_T0, C4_TB, 0, 14)
    return ease(t, C4_TB, 43.1, 14, 0)
def focal4(t): return log_ease(t, C4_FOCAL[0], C4_FOCAL[1], 24, F5)
y4 = herm5(0.0, 0.0, 0.0, 1.0, 0.85, 0.0, C4_T1-C4_T0)   # lands 1.0 m north of the hero window, trucking north 0.85 m/s
def near4(o, t, nv=17, nh=11):
    best = 1e18
    for d in frame_rays(pitch4(t), 0, focal4(t), nv, nh):
        s = hit4(o, d)
        if s is not None: best = min(best, s)
    return best
def run4(tout, dt=1/120):
    s, t, out = 0.0, C4_T0, []
    while t < C4_T1+3:
        xz = at(s); xz2 = at(min(s+0.5, seg[-1])); dzds = abs(xz2[1]-xz[1])/0.5+1e-9
        o = np.array([xz[0], float(y4(min(t-C4_T0, 8.0))), xz[1]]); dn = near4(o, t)
        cap = 0.7+0.7*S((510-xz[1])/120)
        v = min(cap*dn, VC*max(xz[1]-ZROOF, 13.5)/dzds if xz[1] < 450 else 1e9)*S((t-C4_T0)/C4_EIN)
        if t > tout: v *= 1-0.95*S((t-tout)/C4_EOUT)
        out.append((t, s, xz[0], xz[1], v, v/dn, cap)); s += v*dt; t += dt
        if s >= seg[-1]:
            out.append((t, seg[-1], C4P[0], C4P[1], v, v/dn, cap)); break
    return np.array(out)

# ---------- C5: frame centre in metres north of the hero window's centre ----------
T5 = np.array([43.4, 44.5, 45.7, 47.0, 48.4, 49.95, 51.2, 52.5])
X5 = np.array([1.0, 2.0, 3.6, 5.6, 7.9, 10.2, 11.6, 12.6])
V5 = np.array([0.85, 1.0, 1.5, 1.6, 1.62, 1.3, 1.0, 0.75])
A5 = np.gradient(V5, T5); A5[0], A5[-1] = 0.0, 0.0
segs5 = [herm5(X5[i], V5[i], A5[i], X5[i+1], V5[i+1], A5[i+1], T5[i+1]-T5[i]) for i in range(len(T5)-1)]
def c5(t, d=0):
    i = min(max(np.searchsorted(T5, t, side='right')-1, 0), len(segs5)-1); return float(segs5[i](t-T5[i], d))
def w(s, face=lora): return face.width(s, LH22*PXPM5)/PXPM5      # width in metres at the windows
ANSWER1 = ('Quay Diner', '400 m')     # her search's answer (a made-up diner; texture names no real business)
READS = [(44.2, 45.7, 0.0, max(w(x) for x in ANSWER1)/2, True, 'room 1 (hero) "Quay Diner / 400 m"'),
         (47.0, 48.2, 1*PITCH_R, w('Running late.')/2, True, 'room 2 "Running late."'),
         (48.45, 49.95, 2*PITCH_R, max(w('12-month lease'), w("60 days' notice"))/2, True, 'room 3 "12-month lease / 60 days\' notice"'),
         (49.95, 50.75, 3*PITCH_R, w('Llego el martes.', hand)/2, False, 'room 4 "Llego el martes." (recognition text)'),
         (52.25, 53.45, 3*PITCH_R, max(w('I arrive'), w('on Tuesday.'))/2, True, 'room 4 "I arrive / on Tuesday." (C6 lifting from 52.5)')]

# ---------- C6 ----------
C6_T0, T6_END, R_CRUISE, FRAC6 = 52.5, 61.0, 0.62, 0.9
X6 = (55.4, 59.8); XE6 = 1880.0
P6, F6 = (53.9, 58.5), (53.9, 59.2)
YAW = (58.7, 63.0, 18.0)        # toward the power station (south), held to 66.0 in C7
def yaw_at(t):
    if t < YAW[0]: return 0.0
    return ease(t, YAW[0], YAW[1], 0.0, YAW[2])
def x6(t): return XC+(XE6-XC)*S((t-X6[0])/(X6[1]-X6[0]))
def vx6(t): return (XE6-XC)*dS((t-X6[0])/(X6[1]-X6[0]))/(X6[1]-X6[0])
def pitch6(t): return ease(t, P6[0], P6[1], 0, -11.5)
def focal6(t): return log_ease(t, F6[0], F6[1], F5, 28)
Y6END = None
def hit6(o, d):
    b = []
    if d[2] < 0:
        b.append(o[2]/(-d[2]))
        if o[2] > 25:
            s = (o[2]-25)/(-d[2]); p = o+s*d
            if 600 <= p[0] <= 1635: b.append(s)
        if o[2] > ZROOF:
            s = (o[2]-ZROOF)/(-d[2]); p = o+s*d
            if 1635 <= p[0] <= XF and YB[0] <= p[1] <= YB[1]: b.append(s)
    if d[0] < 0 and o[0] > XF:
        s = (XF-o[0])/d[0]; p = o+s*d
        if 0 <= p[2] <= ZROOF and YB[0] <= p[1] <= YB[1]: b.append(s)
    if d[2] > 0 and o[2] < BASE:
        s = (BASE-o[2])/d[2]; p = o+s*d
        brk = -200 <= p[0] <= 800 and -500 <= p[1] <= 500
        if p[0] <= FACE and not brk: b.append(s)
    b = [v for v in b if v > 1e-6]
    return min(b) if b else None
def near6(o, t, nv=17, nh=13):
    best = 1e18
    for d in frame_rays(pitch6(t), yaw_at(t), focal6(t), nv, nh):
        s_ = hit6(o, d)
        if s_ is not None: best = min(best, s_)
    return best
def y6(t):
    """C5's last speed carried north and eased to rest by 54.0"""
    u = min(max((t-C6_T0)/1.5, 0), 1)
    return X5[-1]+V5[-1]*1.5*(u-u**3+u**4/2) if True else 0
def sim6(taper, dt=1/120):
    t, z, out = C6_T0, ZW, []
    while t < T6_END:
        o = np.array([x6(t), y6(t), z]); dn = near6(o, t); vx = vx6(t)
        if t < 53.45: vz = 1.45*S((t-C6_T0)/0.6)
        else:
            w_ = S((t-53.45)/0.8); want = R_CRUISE*z*w_+1.45*(1-w_)
            vz = min(want, np.sqrt(max((FRAC6*0.7*dn)**2-vx**2, 0)))
        if t > taper: vz *= 1-S((t-taper)/(T6_END-taper))
        out.append((t, z, vz, np.hypot(vx, vz)/dn)); z += vz*dt; t += dt
    return np.array(out)
def solve_c6():
    lo, hi = 53.5, 60.9
    for _ in range(16):
        mid = (lo+hi)/2
        if sim6(mid)[-1, 1] > 255: hi = mid
        else: lo = mid
    return (lo+hi)/2, sim6((lo+hi)/2)

if __name__ == '__main__':
    print(f'== word size at the windows: line height {LH22:.3f} m = {LH22*PXPM5:.1f} px; em {EM_PX:.1f} px (>= 63) ==')
    for s in ANSWER1+('Running late.', '12-month lease', "60 days' notice", 'I arrive', 'on Tuesday.'):
        print(f'  {s!r:20s} {w(s)*PXPM5:5.0f} px wide (opening 2.8 m = {2.8*PXPM5:.0f} px)')
    print(f'  {"Llego el martes."!r:20s} {w("Llego el martes.", hand)*PXPM5:5.0f} px (handwriting face, recognition)')
    print('\n== C4: down beside the first rain to her window ==')
    tout = brentq(lambda x: run4(x)[-1, 0]-C4_T1, 40.0, 43.3, xtol=0.005); R = run4(tout)
    print(f'ease-out from {tout:.2f}; arrives {R[-1,0]:.2f}; peak rate vs nearest {R[:,5].max():.3f}/s at {R[R[:,5].argmax(),0]:.2f} '
          f'(cap {R[R[:,5].argmax(),6]:.2f}); peak speed {R[:,4].max():.0f} m/s')
    for zz in (900, 600, 450, 300, 150, 70, 40, 30, 25):
        i = np.argmax(R[:, 3] <= zz); print(f'  {zz:4d} m at {R[i,0]:.2f}  (x {R[i,2]:.0f})')
    tb = R[np.argmax(R[:, 3] <= 450), 0]
    print(f'  leg 1 ends (450 m) at {tb:.2f} (the plan keys the pitch peak at {C4_TB})')
    zr = lambda t: np.log(F5/24)*dS((t-C4_FOCAL[0])/(C4_FOCAL[1]-C4_FOCAL[0]))/(C4_FOCAL[1]-C4_FOCAL[0])
    worst = max(zr(t)-np.interp(t, R[:, 0], R[:, 5]) for t in np.arange(C4_FOCAL[0], C4_FOCAL[1], 0.01))
    print(f'  zoom 24 -> {F5:.0f} mm over {C4_FOCAL}: worst (zoom rate - camera rate) {worst:.3f} (<= 0 passes)')
    i = np.argmin(abs(R[:, 0]-41.3)); print(f'  K5 (0:41.3): x {R[i,2]:.0f}, z {R[i,3]:.0f} m, pitch {pitch4(41.3):.1f}, focal {focal4(41.3):.1f} mm')
    print('\n== C5: along the top floor, two rooms in frame ==')
    vmax = max(abs(c5(t, 1)) for t in np.arange(43.4, 52.5, 0.01)); vmin = min(c5(t, 1) for t in np.arange(43.4, 52.5, 0.01))
    print(f'  speed {vmin:.2f}-{vmax:.2f} m/s (text cap 300 px/s = {300/PXPM5:.2f} m/s)')
    ok = True
    for a, b, yc, hw, must, name in READS:
        sp, edge = 0, 0
        for t in np.arange(a, b, 0.01):
            c = c5(t) if t <= 52.5 else y6(t)
            v = abs(c5(t, 1)) if t <= 52.5 else 0.0
            sp = max(sp, v*PXPM5); edge = max(edge, (abs(yc-c)+hw)*PXPM5)
        res = sp <= 300 and edge <= 864
        ok &= res
        print(f'  {name:50s} {a:5.1f}-{b:5.1f}: drift <= {sp:3.0f} px/s, worst edge {edge:4.0f} px (864) {"pass" if res else "FAIL"}')
    print(f'  all reads pass: {ok}; frame at 0:45.25 (K6): hero centre {(0-c5(45.25))*PXPM5:+.0f} px, room 2 {(4.5-c5(45.25))*PXPM5:+.0f} px')
    print('\n== C6: the rise from her floor ==')
    taper, R6 = solve_c6()
    print(f'  taper from {taper:.2f}; 255 m at {T6_END}; peak rate vs nearest {R6[:,3].max():.3f}/s at {R6[R6[:,3].argmax(),0]:.2f} (cap 0.7)')
    for tt in (53.45, 53.66, 54.5, 55.71, 56.37, 57.5, 58.7, 59.44, 60.0, 60.8):
        i = np.argmin(abs(R6[:, 0]-tt)); print(f'   t={tt:5.2f} z {R6[i,1]:6.1f} m, rising {R6[i,2]:5.1f} m/s, rate {R6[i,3]:.3f}/s')
    print(f'  carries C5 north to rest at y {y6(54.0):.2f} m by 54.0; retreat east {XE6-XC:.1f} m over {X6}')
    print(f'  yaw 0 -> {YAW[2]} deg south over {YAW[:2]}: peak {QPEAK*YAW[2]/(YAW[1]-YAW[0]):.2f} deg/s (cap 8)')
