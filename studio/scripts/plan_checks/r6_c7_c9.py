"""Revision 6 (copy of r5_c7_c9.py with revision 6's changes; the revision 5 text follows).
Revision 6: the power station stands at (x -0.50 km, y -1.10 km) with 220 m stacks, so it is out of
frame in lines 19-21 (C6 held at 45 mm, yaw 0 until 1:00.0) and in C3; the yaw turns 0 -> 19 deg over
1:00.0-1:04.5 (held to 1:06.6, back to 0 by 1:11.2); C7 glides west-south-west to (x +0.70, y -0.06)
by 1:07.3 with its zoom 45 -> 50 mm, so the station stays in frame through "the token stream" and
the blocks warming (to 1:06.4); C9 tops out sooner and hands over to C10 at 1:18.3 (25.0 km, x +24.3 km, on C10's 45-degree line; revision 5: 45 km), so
C10 can slow down for the rewind (r6_c10.py).
Revision 5: C7-C9 with the power station moved off the river to the city's south side
(x +0.30 km, y -0.75 km), the yaw toward it (0 -> 18 deg south over 0:58.7-1:03.0, held to
1:06.0, back to 0 over 1:06.0-1:10.4), the deck with no visible end (no north edge, no far
decks; its west edge 25 km inland), C8's pitch reaching -25 deg by 1:09.6 so the frame looks
down through the break at the old town under the base, and C9 handing over to C10 at 1:19.2
(0.7 s sooner, so time can run back only after "power" ends at 1:23.61).
Start: C6's end over the quay (x 1,880, y 13.2 m, 255 m). Run: python3 r5_c7_c9.py"""
import numpy as np
from common import *

FACE, BASE, TOP = 1850.0, 600.0, 1400.0
BX, BY = (-200.0, 800.0), (-500.0, 500.0)
ROOF = 25.0
T62, T66, T692 = 60.5, 64.6, 67.3
Y7END = -60.0
XB = 700.0
xg = herm5(1880.0, 0, 0, XB, 0, 0, T692-T62)          # the glide west (C7 into C8)
z7 = herm5(254.7, 1.0, 0, 180.0, 0, 0, T66-T62)        # the settle (C6 hands over at 254.7 m, rising 1.0 m/s; c3_c6.py)
y7 = herm5(13.2, 0, 0, Y7END, 0, 0, T692-T62)          # revision 6: west-south-west to y -60 m (inside the break, 440 m from its south wall)

def rise_rate(t):
    """C8's log-rate of height before the climb is governed by the deck top"""
    if t < T66: return 0.0
    if t < 65.8: return 0.5*S((t-T66)/1.2)
    if t < 67.3: return 0.5
    if t < 67.9: return ease(t, 67.3, 67.9, 0.5, 0.35)
    return 0.35

def inbreak(x, y): return BX[0] <= x <= BX[1] and BY[0] <= y <= BY[1]

PLANT = (-500.0, -1100.0)                                # the power station (revision 6)
STACK = 220.0
def yaw(t):
    if t < 60.0: return 0.0
    if t < 64.5: return ease(t, 60.0, 64.5, 0.0, 19.0)
    if t < 66.6: return 19.0
    if t < 71.2: return ease(t, 66.6, 71.2, 19.0, 0.0)
    return 0.0
def pitch(t):
    if t < T62: return -11.5
    if t < 64.1: return ease(t, T62, 64.1, -11.5, -3.0)
    if t < 64.6: return -3.0
    if t < 69.6: return ease(t, 64.6, 69.6, -3.0, -25.0)
    return -25.0
def focal(t):
    if t < T66: return log_ease(t, T62, T66, 45, 50)
    if t < 71.6: return log_ease(t, T66, 71.6, 50, 24)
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
                if -25000 <= p[0] <= FACE and not inbreak(p[0], p[1]):
                    best.append(s)
    if o[0] > FACE and d[0] < 0:                             # cliff face
        s = (FACE-o[0])/d[0]; p = o+s*d
        if BASE <= p[2] <= TOP: best.append(s)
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
                if BASE <= p[2] <= TOP and BX[0] <= p[0] <= BX[1]: best.append(s)
    # the station (turbine hall and four 220 m stacks): a 130 x 60 m block at PLANT
    if d[0] < 0:
        s = (PLANT[0]+30-o[0])/d[0]; p = o+s*d
        if 0 <= p[2] <= STACK and abs(p[1]-PLANT[1]) <= 65: best.append(s)
    best = [b for b in best if b > 1e-6]
    return min(best) if best else None

def dview(o, t, nv=25, nh=17):
    best = 1e18
    for d in frame_rays(pitch(t), yaw(t), focal(t), nv, nh):
        s = hit(o, d)
        if s is not None: best = min(best, s)
    return best

# climb: governed at 0.66/s against the nearest surface in view, as the plan says;
# then tapered so it tops out at 45.7 km at 1:20.6, and turns into C10's descent.
T10 = 78.3                                              # C10 starts (revision 6)
CAP, TXE, TTURN = 0.66, 74.0, 77.3
xe = herm5(XB, 0, 0, 24300.0, -900.0, 0, T10-TXE)
def xv(t):
    if t < T692: return float(xg(t-T62)), float(xg(t-T62, 1))
    if t < TXE: return XB, 0.0
    return float(xe(t-TXE)), float(xe(t-TXE, 1))
def yv(t):
    if t < T692: return float(y7(t-T62))
    return Y7END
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
    if simulate(mid)[-1, 1] > 25300: hi = mid
    else: lo = mid
TAPER = (lo+hi)/2
CL = simulate(TAPER)
zc10 = herm5(CL[-1, 1], CL[-1, 2], 0, 25000.0, -900.0, 0, T10-TTURN)
def cam(t):
    x, vx = xv(t); y = yv(t)
    if t < T66: z, vz = float(z7(t-T62)), float(z7(t-T62, 1))
    elif t < TTURN: z, vz = float(np.interp(t, CL[:, 0], CL[:, 1])), float(np.interp(t, CL[:, 0], CL[:, 2]))
    else: z, vz = float(zc10(t-TTURN)), float(zc10(t-TTURN, 1))
    vy = float(y7(t-T62, 1)) if t < T692 else 0.0
    return np.array([x, y, z]), np.array([vx, vy, vz])

if __name__ == '__main__':
    print(f'climb taper from {TAPER:.2f} s; top {CL[:,1].max():.0f} m')
    worst = (0, 0); vmin = (1e9, 0); seg = {}
    for k in range(int(T62*30), int(T10*30)):
        t = k/30; o, v = cam(t); sp = np.linalg.norm(v); r = sp/dview(o, t)
        name = 'C7' if t < T66 else ('C8' if t < 74.1 else 'C9')
        if r > seg.get(name, (0, 0))[0]: seg[name] = (r, t)
        if sp < vmin[0]: vmin = (sp, t)
    for k, (r, t) in seg.items():
        print(f'{k}: peak speed / nearest surface in view {r:.3f}/s at {t:.2f} s')
    print(f'slowest speed {vmin[0]:.2f} m/s at {vmin[1]:.2f} s (never zero)')
    for t in [60.5, 61.64, 62.1, 63.0, 64.1, 64.6, 66.1, 67.3, 67.6, 68.1, 69.1, 70.0, 71.1, 73.1, 74.1, 75.1, 76.1, 77.1, 77.6, 78.0, 78.3]:
        o, v = cam(t); D = dview(o, t)
        print(f' t={t:5.1f} x={o[0]:8.0f} y={o[1]:5.0f} z={o[2]:8.0f} v=({v[0]:7.0f},{v[2]:7.0f}) nearest {D:8.0f} '
              f'rate {np.linalg.norm(v)/D:4.2f} pitch {pitch(t):6.1f} f {focal(t):4.1f}')
    for zz in (600, 1400, 2000, 5300, 10800):
        i = np.argmax(CL[:, 1] >= zz); print(f' height {zz} m at {CL[i,0]:.2f} s')
    pk = max(abs(xv(t)[1]) for t in np.arange(60.5, 67.3, 0.01)); tp = max(np.arange(60.5, 67.3, 0.01), key=lambda t: abs(xv(t)[1]))
    print(f'glide peak (x) {pk:.0f} m/s at {tp:.2f}; at 64.1: x {xv(64.1)[0]:.0f}, z {cam(64.1)[0][2]:.0f}')
    pk = max(xv(t)[1] for t in np.arange(TXE, T10, 0.01)); tp = max(np.arange(TXE, T10, 0.01), key=lambda t: xv(t)[1])
    rev = min((t for t in np.arange(TXE+1, T10, 0.001) if xv(t)[1] < 0), default=None)
    print(f'east drift peak {pk/1000:.1f} km/s at {tp:.2f}; reverses at {rev:.2f}')
    # pitch, zoom peaks
    print(f'pitch C7 -11.5->-3 (60.5-64.1) {QPEAK*8.5/3.6:.2f}; '
          f'C8 -3->-25 (64.6-69.6) {QPEAK*22/5.0:.2f} deg/s; yaw 0->19 (60.0-64.5) {QPEAK*19/4.5:.2f} and 19->0 (66.6-71.2) {QPEAK*19/4.6:.2f} deg/s')
    zr7 = peak_log_rate(45, 50, 4.1); zr8 = peak_log_rate(50, 24, 7.0)
    print(f'zoom C7 45->50 peak {pct(zr7):.2f} %/s; C8 50->24 peak {zr8:.3f}/s')
    # C7's zoom against the glide's own rate (focal rule)
    w = max(np.log(50/45)*dS((t-T62)/4.1)/4.1 - max(np.linalg.norm(cam(t)[1])/dview(cam(t)[0], t, 13, 9), np.log(1.15))
            for t in np.arange(T62, T66, 0.05))
    print(f'C7 zoom minus allowed (max) {w:.4f} (<= 0 passes)')
    w = max(np.log(50/24)*dS((t-T66)/7.0)/7.0 - max(np.linalg.norm(cam(t)[1])/dview(cam(t)[0], t, 13, 9), np.log(1.15))
            for t in np.arange(T66, 71.6, 0.05))
    print(f'C8 zoom minus allowed (max) {w:.4f} (<= 0 passes)')
    # the power station in frame (line 20-22) and K8
    def plant_px(t):
        o, _ = cam(t); f = focal(t)
        base = project(o, pitch(t), yaw(t), f, [PLANT[0], PLANT[1], 0.0])
        top = project(o, pitch(t), yaw(t), f, [PLANT[0], PLANT[1], STACK])
        return base[0], base[1], top[1], base[2]
    print('the power station on screen (x px from centre, negative = left; stack base and top y px):')
    for t in (56.37, 58.7, 60.0, 60.82, 61.38, 61.64, 62.5, 63.5, 64.1, 64.67, 65.27, 66.0, 66.4, 67.0, 67.6):
        x, yb, yt, F = plant_px(t)
        print(f'  t={t:5.2f}: x {x:6.0f} px, stacks {yb:5.0f} to {yt:5.0f} px ({yt-yb:4.0f} px tall), {F:5.0f} m ahead, '
              f'yaw {yaw(t):4.1f}, {focal(t):4.1f} mm (title-safe x 864, y 486)')
    o, _ = cam(64.1)
    print(f'K8 (1:04.1): camera x {o[0]:.0f} y {o[1]:.0f} z {o[2]:.0f}; deck base {ypx(np.degrees(np.arctan((BASE-o[2])/1500))-pitch(64.1), focal(64.1)):.0f} px above centre at 1.5 km ahead')
    o, _ = cam(77.6)
    dip = np.degrees(np.arccos(6371/(6371+o[2]/1000)))
    print(f'K9 (1:17.6): camera x {o[0]/1000:.1f} km, z {o[2]/1000:.1f} km; limb dip {dip:.2f} deg = {ypx(25-dip, 24):.0f} px above centre; '
          f'coast {ypx(np.degrees(np.arctan(o[2]/(o[0]-1850)))-25, 24):.0f} px below centre; horizon {np.sqrt(2*6371*o[2]/1000):.0f} km')
    print(f'the break walls in frame while rising through them (1:07.6-1:10.05): pitch {pitch(67.6):.1f} to {pitch(70.05):.1f} deg; '
          f'rays steeper than {np.degrees(np.arctan(400/900)):.0f} deg pass under the west wall into the old town under the base')
