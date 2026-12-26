"""Revision 4: every time is revision 3.1's minus 1.9 s (the v8 take; C9 ends 0.2 s sooner,
at 1:19.9, where C10 starts), the start y is
C6's end (232.4 m), and C6 hands over at 254.7 m rising 1.0 m/s.
C6 end to C9: the glide, the rise through the break, the climb and the drift east,
against the nearest surface in view (R4, R5, A7, A10). Run: python3 c7_c9.py"""
import numpy as np
from common import *

FACE, BASE, TOP = 1850.0, 600.0, 1400.0
BX, BY = (-200.0, 800.0), (-500.0, 500.0)
ROOF = 25.0
T62, T66, T692 = 60.5, 64.6, 67.3
XB = 700.0
xg = herm5(1880.0, 0, 0, XB, 0, 0, T692-T62)          # the glide west (C7 into C8)
z7 = herm5(254.7, 1.0, 0, 180.0, 0, 0, T66-T62)        # the settle (C6 hands over at 254.7 m, rising 1.0 m/s; c3_c6.py)
y7 = herm5(232.4, 0, 0, 32.4, 0, 0, T66-T62)           # 0.2 km south onto the river's line (C5-C6 end at y 232.4)

def rise_rate(t):
    """C8's log-rate of height before the climb is governed by the deck top"""
    if t < T66: return 0.0
    if t < 65.8: return 0.5*S((t-T66)/1.2)
    if t < 67.3: return 0.5
    if t < 67.9: return ease(t, 67.3, 67.9, 0.5, 0.35)
    return 0.35

def inbreak(x, y): return BX[0] <= x <= BX[1] and BY[0] <= y <= BY[1]

def pitch(t):
    if t < T62: return -11.5
    if t < 64.1: return ease(t, T62, 64.1, -11.5, -3.0)
    if t < 64.6: return -3.0
    if t < 73.1: return ease(t, 64.6, 73.1, -3.0, -25.0)
    return -25.0
def focal(t):
    if t < T66: return log_ease(t, T62, T66, 28, 38)
    if t < 70.1: return log_ease(t, T66, 70.1, 38, 24)
    return 24.0

def hit(o, d):
    best = []
    if d[2] < 0:
        s = o[2]/(-d[2]); p = o+s*d
        best.append(s)                                       # sea / meadows / ground
        if o[2] > ROOF:
            s = (o[2]-ROOF)/(-d[2]); p = o+s*d
            if -3000 <= p[0] <= FACE and not inbreak(p[0], p[1]): best.append(s)   # roofs
    for zp in (BASE, TOP):                                   # deck base (from below), top (from above)
        if d[2] != 0:
            s = (zp-o[2])/d[2]
            if s > 0:
                p = o+s*d
                if (-3000 <= p[0] <= FACE and p[1] <= 450 and not inbreak(p[0], p[1])) or \
                   (-6000 <= p[0] <= -1000 and 2500 <= p[1] <= 8000):
                    best.append(s)
    if o[0] > FACE and d[0] < 0:                             # cliff face
        s = (FACE-o[0])/d[0]; p = o+s*d
        if BASE <= p[2] <= TOP and p[1] <= 450: best.append(s)
    for xp in BX:                                            # break walls (x faces)
        if d[0] != 0:
            s = (xp-o[0])/d[0]
            if s > 0:
                p = o+s*d
                if BASE <= p[2] <= TOP and BY[0] <= p[1] <= BY[1]: best.append(s)
    for yp in BY:                                            # break walls (y faces); north one only to y 450
        if d[1] != 0:
            s = (yp-o[1])/d[1]
            if s > 0:
                p = o+s*d
                if BASE <= p[2] <= TOP and BX[0] <= p[0] <= BX[1] and yp <= 450: best.append(s)
    # the station's stacks (four, 180 m, at x -1.6 km on the river): a 40 m wide block
    if d[0] < 0:
        s = (-1580-o[0])/d[0]; p = o+s*d
        if 0 <= p[2] <= 180 and abs(p[1]) <= 60: best.append(s)
    best = [b for b in best if b > 1e-6]
    return min(best) if best else None

def dview(o, t, nv=25, nh=17):
    best = 1e18
    for d in frame_rays(pitch(t), 0, focal(t), nv, nh):
        s = hit(o, d)
        if s is not None: best = min(best, s)
    return best

# climb: governed at 0.66/s against the nearest surface in view, as the plan says;
# then tapered so it tops out at 45.7 km at 1:20.6, and turns into C10's descent.
CAP, TXE, TTURN = 0.66, 73.6, 78.5
xe = herm5(XB, 0, 0, 44300.0, -900.0, 0, 79.9-TXE)
def xv(t):
    if t < T692: return float(xg(t-T62)), float(xg(t-T62, 1))
    if t < TXE: return XB, 0.0
    return float(xe(t-TXE)), float(xe(t-TXE, 1))
def yv(t):
    if t < T66: return float(y7(t-T62))
    return 32.4
def simulate(taper, dt=1/120):
    t, z, out = T66, 180.0, []
    while t < TTURN:
        x, vx = xv(t); o = np.array([x, yv(t), z])
        if t < 70.1:
            vz = rise_rate(t)*z
        else:
            D = dview(o, t, 13, 9)
            vz = min(np.sqrt(max((CAP*D)**2-vx**2, 0)), z*(0.35+5.0*(t-70.1)))
        if t > taper: vz *= 1-S((t-taper)/(TTURN-taper))
        out.append((t, z, vz)); z += vz*dt; t += dt
    return np.array(out)
lo, hi = 72.0, 76.4
for _ in range(22):
    mid = (lo+hi)/2
    if simulate(mid)[-1, 1] > 45700: hi = mid
    else: lo = mid
TAPER = (lo+hi)/2
CL = simulate(TAPER)
zc10 = herm5(CL[-1, 1], CL[-1, 2], 0, 45000.0, -900.0, 0, 79.9-TTURN)
def cam(t):
    x, vx = xv(t); y = yv(t)
    if t < T66: z, vz = float(z7(t-T62)), float(z7(t-T62, 1))
    elif t < TTURN: z, vz = float(np.interp(t, CL[:, 0], CL[:, 1])), float(np.interp(t, CL[:, 0], CL[:, 2]))
    else: z, vz = float(zc10(t-TTURN)), float(zc10(t-TTURN, 1))
    vy = float(y7(t-T62, 1)) if t < T66 else 0.0
    return np.array([x, y, z]), np.array([vx, vy, vz])

if __name__ == '__main__':
    print(f'climb taper from {TAPER:.2f} s; top {CL[:,1].max():.0f} m')
    worst = (0, 0); vmin = (1e9, 0); seg = {}
    for k in range(int(T62*30), int(79.9*30)):
        t = k/30; o, v = cam(t); sp = np.linalg.norm(v); r = sp/dview(o, t)
        name = 'C7' if t < T66 else ('C8' if t < 74.1 else 'C9')
        if r > seg.get(name, (0, 0))[0]: seg[name] = (r, t)
        if sp < vmin[0]: vmin = (sp, t)
    for k, (r, t) in seg.items():
        print(f'{k}: peak speed / nearest surface in view {r:.3f}/s at {t:.2f} s')
    print(f'slowest speed {vmin[0]:.2f} m/s at {vmin[1]:.2f} s (never zero)')
    for t in [60.5, 62.1, 64.1, 64.6, 66.1, 67.3, 67.6, 68.1, 69.1, 70.0, 71.1, 73.1, 74.1, 75.1, 76.1, 77.1, 78.7, 79.6, 79.9]:
        o, v = cam(t); D = dview(o, t)
        print(f' t={t:5.1f} x={o[0]:8.0f} y={o[1]:5.0f} z={o[2]:8.0f} v=({v[0]:7.0f},{v[2]:7.0f}) nearest {D:8.0f} '
              f'rate {np.linalg.norm(v)/D:4.2f} pitch {pitch(t):6.1f} f {focal(t):4.1f}')
    for zz in (600, 1400, 2000, 5300, 10800):
        i = np.argmax(CL[:, 1] >= zz); print(f' height {zz} m at {CL[i,0]:.2f} s')
    pk = max(abs(xv(t)[1]) for t in np.arange(60.5, 67.3, 0.01)); tp = max(np.arange(60.5, 67.3, 0.01), key=lambda t: abs(xv(t)[1]))
    print(f'glide peak {pk:.0f} m/s at {tp:.2f}; at 64.1: x {xv(64.1)[0]:.0f}, z {cam(64.1)[0][2]:.0f}')
    pk = max(xv(t)[1] for t in np.arange(TXE, 79.9, 0.01)); tp = max(np.arange(TXE, 79.9, 0.01), key=lambda t: xv(t)[1])
    rev = min((t for t in np.arange(TXE+1, 79.9, 0.001) if xv(t)[1] < 0), default=None)
    print(f'east drift peak {pk/1000:.1f} km/s at {tp:.2f}; reverses at {rev:.2f}')
    # pitch, zoom peaks
    print(f'pitch C6 0->-11.5 (53.9-58.5) {QPEAK*11.5/4.6:.2f}; C7 -11.5->-3 (60.5-64.1) {QPEAK*8.5/3.6:.2f}; '
          f'C8 -3->-25 (64.6-73.1) {QPEAK*22/8.5:.2f} deg/s')
    zr7 = peak_log_rate(28, 38, 4.1); zr8 = peak_log_rate(38, 24, 5.5)
    print(f'zoom C7 28->38 peak {pct(zr7):.2f} %/s; C8 38->24 peak {zr8:.3f}/s')
    # C7's zoom against the glide's own rate (focal rule)
    w = max(np.log(38/28)*dS((t-T62)/4.1)/4.1 - max(np.linalg.norm(cam(t)[1])/dview(cam(t)[0], t, 13, 9), np.log(1.15))
            for t in np.arange(T62, T66, 0.05))
    print(f'C7 zoom minus allowed (max) {w:.4f} (<= 0 passes)')
    w = max(np.log(38/24)*dS((t-T66)/5.5)/5.5 - max(np.linalg.norm(cam(t)[1])/dview(cam(t)[0], t, 13, 9), np.log(1.15))
            for t in np.arange(T66, 70.1, 0.05))
    print(f'C8 zoom minus allowed (max) {w:.4f} (<= 0 passes)')
    # K7 (1:00.0) and K8 (1:06.0) and K9 (1:21.5)
    for z in (230, 250):
        e_break = np.degrees(np.arctan((BASE-z)/(1880+200)))
        print(f'K7 at {z} m: break west edge {e_break:.2f} deg up vs frame top {-11.5+halfv(28):.2f}; deck west edge '
              f'{np.degrees(np.arctan((BASE-z)/4880)):.2f} deg')
    o, _ = cam(64.1); dst = o[0]+1600
    print(f'K8: camera x {o[0]:.0f} z {o[2]:.0f}; station {dst:.0f} m; stacks {180*pxpm(dst, focal(64.1)):.0f} px at '
          f'{focal(64.1):.1f} mm; hall 100-130 m = {100*pxpm(dst, focal(64.1)):.0f}-{130*pxpm(dst, focal(64.1)):.0f} px; '
          f'nearest roofs in frame {(o[2]-ROOF)/np.sin(np.radians(-pitch(64.1)+halfv(focal(64.1)))):.0f} m')
    # sightline over the stack tops to the hills
    for hx in (-3000, -8000):
        d = o[0]-hx; line = o[2]-(o[2]-180)/dst*d+d*d/(2*6.371e6)
        print(f'  hills at x {hx}: crest must be below {line:.0f} m for the stack tops to stand on the afterglow')
    o, _ = cam(79.6)
    for name, x in (('coast (x 1.85 km)', 1850), ('river mouth', 1800)):
        a = np.degrees(np.arctan(o[2]/(o[0]-x))); print(f'K9 {name}: {a:.2f} deg down = {ypx(a-25, 24):.0f} px below centre')
    dip = np.degrees(np.arccos(6371/(6371+o[2]/1000)))
    print(f'K9 limb dip {dip:.2f} deg = {ypx(25-dip, 24):.0f} px above centre; frame bottom reaches ground '
          f'{o[2]/np.tan(np.radians(25+halfv(24)))/1000:.1f} km ahead (x {(o[0]-o[2]/np.tan(np.radians(25+halfv(24))))/1000:.1f} km); '
          f'camera x {o[0]/1000:.1f} km, z {o[2]/1000:.1f} km; horizon {np.sqrt(2*6371*o[2]/1000):.0f} km')
