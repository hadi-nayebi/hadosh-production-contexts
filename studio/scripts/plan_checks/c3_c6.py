"""C3 to C6: push-in and pull-back, C4's two legs (governed against the nearest
surface in view), C5's keyed truck as a C2 curve, C6's rise. Run: python3 c3_c6.py"""
import numpy as np
from scipy.optimize import brentq
from common import *

FACE, BASE, TOP = 1850.0, 600.0, 1400.0

print('== C3 ==')
L = np.hypot(500, 350)
def peak_axial(t0, t1, d0, d1):
    T = t1-t0; return max(L*dS(u)/T/(d0+(d1-d0)*S(u)) for u in np.linspace(0, 1, 4001))
print(f'push-in 17.0-20.5 (1,100 m out, 1,000 up -> 600, 650): peak {peak_axial(17.0, 20.5, 1100, 600):.3f}/s')
print(f'pull-back 23.3-25.4: peak {peak_axial(23.3, 25.4, 600, 1100):.3f}/s; '
      f'shortest full quintic at 0.7: {brentq(lambda T: peak_axial(0, T, 600, 1100)-0.7, 0.5, 5):.2f} s')
print(f'ribbon ink 61 m: {61*pxpm(600, 24):.0f} px at 600 m, {61*pxpm(1100, 24):.0f} px at 1,100 m; row 75 m = {75*pxpm(1100, 24):.0f} px')

print('\n== C4 (governed against the nearest surface in view) ==')
def pitch4(t):
    if t < 39.9: return ease(t, 36.0, 39.9, 0, 14)
    return ease(t, 39.9, 42.6, 14, 0)
def focal4(t): return log_ease(t, 37.5, 42.8, 24, 50)
def hit4(o, d):
    b = []
    if o[0] > FACE and d[0] < 0:
        s = (FACE-o[0])/d[0]; p = o+s*d
        if BASE <= p[2] <= TOP and p[1] <= 450: b.append(s)
    if d[2] > 0 and o[2] < BASE:
        s = (BASE-o[2])/d[2]; p = o+s*d
        if p[0] < FACE and p[1] <= 450: b.append(s)
    if d[2] < 0:
        s = o[2]/(-d[2]); p = o+s*d
        if p[0] > 1720: b.append(s)
        for (zr, x0, x1) in ((21.0, 1700, 1720), (25.0, -3000, 1700)):
            if o[2] > zr:
                s = (o[2]-zr)/(-d[2]); p = o+s*d
                if x0 <= p[0] <= x1: b.append(s)
    if o[0] > 1720 and d[0] < 0:
        s = (1720-o[0])/d[0]; p = o+s*d
        if 0 <= p[2] <= 21: b.append(s)
    b = [v for v in b if v > 1e-6]
    return min(b) if b else None
def near4(o, t):
    best = 1e18
    for d in frame_rays(pitch4(t), 0, focal4(t), 21, 13):
        s = hit4(o, d)
        if s is not None: best = min(best, s)
    return best
# path in (x, z): leg 1 straight to (2000, 450), leg 2 to (1733.5, 18), the corner rounded
A, B, C = np.array([2950., 1000.]), np.array([2000., 450.]), np.array([1733.5, 18.])
pts = [A+(B-A)*u for u in np.linspace(0, 0.85, 200)]
for u in np.linspace(0, 1, 120):                     # quadratic blend around B
    P0, P2 = A+(B-A)*0.85, B+(C-B)*0.15
    pts.append((1-u)**2*P0+2*(1-u)*u*B+u*u*P2)
pts += [B+(C-B)*u for u in np.linspace(0.15, 1, 300)]
pts = np.array(pts); seg = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
def at(s): return np.array([np.interp(s, seg, pts[:, 0]), np.interp(s, seg, pts[:, 1])])
def leg(s): return 1 if np.interp(s, seg, pts[:, 1]) > 450 else 2
def run4(t_out, ein=1.6, eout=1.0, dt=1/240):
    s, t, out = 0.0, 36.0, []
    while s < seg[-1] and t < 50:
        xz = at(s); o = np.array([xz[0], 200.0, xz[1]]); dn = near4(o, t)
        cap = 0.7 if leg(s) == 1 else 1.4
        r = cap*S((t-36.0)/ein)
        if t > t_out: r *= 1-S((t-t_out)/eout)*0.95
        v = r*dn
        out.append((t, s, xz[0], xz[1], v, r)); s += v*dt; t += dt
    return np.array(out)
best = None
for t_out in np.arange(41.0, 44.0, 0.05):
    o4 = run4(t_out)
    if o4[-1, 0] <= 43.2+1e-9 and o4[-1, 1] >= seg[-1]-0.5:
        best = (t_out, o4); break
o4 = run4(42.2)
print(f'path length {seg[-1]:.0f} m')
for t_out in (42.2, 42.6, 43.0):
    o4 = run4(t_out)
    print(f' ease-out from {t_out}: arrives at {o4[-1,0]:.2f} s (planned 43.2); leg 1 ends at '
          f'{o4[np.argmax(o4[:,3] <= 450), 0]:.2f} s (planned 39.9); peak rate {o4[:,5].max():.2f}/s')
o4 = run4(42.6)
zr = lambda t: np.log(50/24)*dS((t-37.5)/5.3)/5.3
w = max(zr(t)-max(np.interp(t, o4[:, 0], o4[:, 5]), np.log(1.15)) for t in np.arange(37.5, min(42.8, o4[-1, 0]), 0.01))
print(f' C4 zoom 24->50 (37.5-42.8): peak {peak_log_rate(24, 50, 5.3):.3f}/s; zoom minus camera rate (max) {w:.3f} (<= 0 passes)')
print(f' pitch peaks: 0->14 {QPEAK*14/3.9:.2f}, 14->0 {QPEAK*14/2.7:.2f} deg/s; '
      f'focal at 39.9 {focal4(39.9):.1f} mm, frame top at +14: {14+halfv(focal4(39.9)):.1f} deg; '
      f'first rain source {np.degrees(np.arctan(150/1000)):.1f}-{np.degrees(np.arctan(150/400)):.1f} deg up')

print('\n== C5 (keys as a quintic Hermite: C2-continuous) ==')
T = np.array([43.2, 46.6, 47.7, 48.9, 50.6, 51.8, 53.4]); X = np.array([0.5, 3.4, 5.3, 6.8, 8.9, 10.1, 11.5])
V = np.array([0.85, 1.45, 1.45, 1.25, 1.05, 0.95, 0.85])
Acc = np.gradient(V, T)                       # accelerations at the keys from the keyed velocities
Acc[0], Acc[-1] = 0.0, 0.0                     # C4 and C6 hand over with no jerk in speed
segs = [herm5(X[i], V[i], Acc[i], X[i+1], V[i+1], Acc[i+1], T[i+1]-T[i]) for i in range(len(T)-1)]
def c5(t, d=0):
    i = min(np.searchsorted(T, t, side='right')-1, len(segs)-1); return float(segs[i](t-T[i], d))
tt = np.arange(43.2, 53.4, 0.001); vv = np.array([c5(t, 1) for t in tt])
print(f' peak {vv.max():.3f} m/s at {tt[vv.argmax()]:.2f} s ({vv.max()/13.5:.3f}/s against the 13.5 m face; lateral cap 0.5); '
      f'min {vv.min():.3f} m/s')
PXM = pxpm(13.5, 50)
for (a, b, room, half) in ((45.1, 46.6, 0, 343/2), (47.7, 48.9, 4, 359/2), (49.1, 50.6, 8, 409/2), (50.6, 51.8, 12, 402/2)):
    m = (tt >= a) & (tt <= b)
    edge = max(abs(room-c5(t))*PXM+half for t in np.arange(a, b+1e-9, 0.01))
    print(f' read {a}-{b} (room at {room} m): speed <= {vv[m].max():.3f} m/s = {vv[m].max()*PXM:.0f} px/s; '
          f'worst text edge {edge:.0f} px (title-safe 864)')

print('\n== C6 ==')
print(f' pitch 0 -> -11.5 (55.2-59.8): {QPEAK*11.5/4.6:.2f} deg/s; zoom 50 -> 28 (55.2-60.5): peak {peak_log_rate(50, 28, 5.3):.3f}/s')
# rise: under 1.5 m/s to 55.1, then exponential to 250 m by 60.5 (ln(250/25) over the cruise)
