"""C3 to C6 (revision 4, on the recorded v8 take): the push-in and pull-back, the
sentence column, C4 keyed and checked against the nearest surface in view, C5's
keyed truck as a C2 curve, C6's rise with explicit height keys, and the deck's
break kept out of frame. Run: python3 -I c3_c6.py

Revision 4 replaces revision 3.1's C4 model (board notes, problem 12): the old
script ran C4 at the caps and arrived at 0:40.53 whatever ease-out it was given,
so it never simulated the planned C4. Now C4 runs at one fixed fraction k of each
leg's cap (1.6 s ease-in, 1.0 s ease-out), and k is solved so the camera arrives
when the plan says. The leg-1 end and K5 follow from it.
"""
import numpy as np
from scipy.optimize import brentq
from common import *

FACE, BASE, TOP = 1850.0, 600.0, 1400.0
YEND = 450.0                               # Google's deck (and the city) end 0.45 km north of the river mouth
BX, BY = (-200.0, 800.0), (-500.0, 500.0)  # the natural break, open from 0:47.0 (revision 4)
T_BREAK = 47.0

# ---------- C3 ----------
C3_PUSH = (16.8, 20.0)       # descending push-in: 1,100 m out / 1,000 up -> 600 m out / 650 up
C3_PULL = (22.7, 24.8)       # rising pull-back to the wide
L3 = np.hypot(500, 350)
def peak_axial(t0, t1, d0, d1):
    T = t1-t0; return max(L3*dS(u)/T/(d0+(d1-d0)*S(u)) for u in np.linspace(0, 1, 4001))
def ycam3(t):                # the north drift (c1_c2.py: 0 -> 8 m/s over 0:11.5-0:13.1)
    return 6.4+8.0*(t-13.1)
YS = 60.0                    # the sentence column's centre, m north of the river's line

# ---------- C4 ----------
# Leg 1 runs at the axial cap (0.7) against the nearest surface in view; around the
# corner at 450 m the cap blends to the tracking cap (1.4, the first rain shaft and its
# roofs centred); in leg 2 the vertical speed is also held to 1.4 x the height above
# the roofs (or the 13.5 m to the dormer facade, whichever is more), a common-sense
# limit so the descent never reads as a dive; a 1.0 s ease-out (to 5 %) lands it.
C4_T0, C4_T1 = 35.4, 43.4
C4_EIN, C4_EOUT = 1.6, 1.0
C4_TB = 39.12                 # leg 1 ends (450 m): an output of run4, written back here
C4_PITCH_DOWN_END = 43.1
C4_FOCAL = (37.0, 42.6)
DRIFT_EASE = (36.0, 43.4)     # the north drift eases 8 -> 0.85 m/s (C5's truck speed)
VC = 1.4                      # leg 2 vertical limit against the height above the roofs

def drift_y(t):
    a, b = DRIFT_EASE
    if t <= a: return ycam3(t)
    u = np.linspace(a, min(t, b), 400)
    v = 0.85+7.15*(1-S((u-a)/(b-a)))
    y = ycam3(a)+np.trapezoid(v, u)
    if t > b: y += 0.85*(t-b)
    return float(y)

def hit4(o, d):
    b = []
    if o[0] > FACE and d[0] < 0:
        s = (FACE-o[0])/d[0]; p = o+s*d
        if BASE <= p[2] <= TOP and p[1] <= YEND: b.append(s)
    if d[2] > 0 and o[2] < BASE:
        s = (BASE-o[2])/d[2]; p = o+s*d
        if p[0] < FACE and p[1] <= YEND: b.append(s)
    if d[2] < 0:
        s = o[2]/(-d[2]); b.append(s)                            # ground, quay, sea
        for (zr, x0, x1) in ((22.5, 1700, 1720), (25.0, 600, 1700)):
            if o[2] > zr:
                s = (o[2]-zr)/(-d[2]); p = o+s*d
                if x0 <= p[0] <= x1 and p[1] <= YEND: b.append(s)
    if o[0] > 1720 and d[0] < 0:
        s = (1720-o[0])/d[0]; p = o+s*d
        if 0 <= p[2] <= 22.5 and p[1] <= YEND: b.append(s)
    b = [v for v in b if v > 1e-6]
    return min(b) if b else None

A4, B4, C4P = np.array([2950., 1000.]), np.array([2000., 450.]), np.array([1733.5, 18.])
pts = [A4+(B4-A4)*u for u in np.linspace(0, 0.85, 200)]
for u in np.linspace(0, 1, 120):
    P0, P2 = A4+(B4-A4)*0.85, B4+(C4P-B4)*0.15
    pts.append((1-u)**2*P0+2*(1-u)*u*B4+u*u*P2)
pts += [B4+(C4P-B4)*u for u in np.linspace(0.15, 1, 300)]
pts = np.array(pts); seg = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
def at(s): return np.array([np.interp(s, seg, pts[:, 0]), np.interp(s, seg, pts[:, 1])])

def pitch4(t):
    if t < C4_TB: return ease(t, C4_T0, C4_TB, 0, 14)
    return ease(t, C4_TB, C4_PITCH_DOWN_END, 14, 0)
def focal4(t): return log_ease(t, C4_FOCAL[0], C4_FOCAL[1], 24, 50)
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
        o = np.array([xz[0], drift_y(t), xz[1]]); dn = near4(o, t)
        cap = 0.7+0.7*S((510-xz[1])/120)
        v = min(cap*dn, VC*max(xz[1]-25, 13.5)/dzds if xz[1] < 450 else 1e9)*S((t-C4_T0)/C4_EIN)
        if t > tout: v *= 1-0.95*S((t-tout)/C4_EOUT)
        out.append((t, s, xz[0], xz[1], v, v/dn, cap)); s += v*dt; t += dt
        if s >= seg[-1]:
            out.append((t, seg[-1], C4P[0], C4P[1], v, v/dn, cap)); break
    return np.array(out)

def solve_c4():
    tout = brentq(lambda x: run4(x)[-1, 0]-C4_T1, 40.5, 43.3, xtol=0.005)
    return tout, run4(tout)

# ---------- C5 (keys: time, metres north of room 1's centre, m/s; rooms on a 3.5 m pitch) ----------
PITCH5 = 3.5
T5 = np.array([43.4, 46.8, 48.2, 50.0, 51.0, 52.5])
X5 = np.array([0.5, 3.3, 4.9, 7.4, 8.7, 10.0])
V5 = np.array([0.85, 1.20, 1.30, 1.35, 1.05, 0.85])
A5 = np.gradient(V5, T5); A5[0], A5[-1] = 0.0, 0.0
segs5 = [herm5(X5[i], V5[i], A5[i], X5[i+1], V5[i+1], A5[i+1], T5[i+1]-T5[i]) for i in range(len(T5)-1)]
def c5(t, d=0):
    i = min(max(np.searchsorted(T5, t, side='right')-1, 0), len(segs5)-1); return float(segs5[i](t-T5[i], d))
READS = [(45.3, 46.8, 0*PITCH5, 343/2, True, 'room 1 "384,400 km / to the Moon."'),
         (47.0, 48.2, 1*PITCH5, 359/2, True, 'room 2 "Running late."'),
         (48.5, 50.0, 2*PITCH5, 409/2, True, 'room 3 "12-month lease / 60 days\' notice"'),
         (50.0, 51.2, 3*PITCH5, 402/2, False, 'room 4 "Llego el martes." (recognition text, in frame to its exit)'),
         (52.7, 53.9, 3*PITCH5, 321/2, True, 'room 4 "I arrive / on Tuesday." (C6 lifting)')]

# ---------- C6: governed rise with explicit resulting heights (board notes, problem 8) ----------
# The rise holds under 1.45 m/s while room 4's English is read (to 53.6), then wants
# 0.62/s in log height but is held to 0.9 x the 0.7 cap against the nearest surface in
# view (the dormer facade and ridge first); it tapers from TAPER6 so it reaches 255 m at
# 1:01.0. It also carries C5's 0.85 m/s north and eases it to zero by 0:54.0.
C6_T0, T6_END, R_CRUISE, FRAC6 = 52.5, 61.0, 0.62, 0.9
X6 = (55.4, 59.8)            # the retreat east 146.5 m over the quay, once clear of the ridge
P6 = (53.9, 58.5)
F6 = (53.9, 59.2)
ROOM1_Y = 221.8               # room 1's centre (where C3-C4's drift lands, printed by C4's report)
Y6 = ROOM1_Y+10.0+0.85*1.5*0.5  # room 1 + C5's last key + the eased-out north carry
def x6(t): return 1733.5+146.5*S((t-X6[0])/(X6[1]-X6[0]))
def vx6(t): return 146.5*dS((t-X6[0])/(X6[1]-X6[0]))/(X6[1]-X6[0])
def pitch6(t): return ease(t, P6[0], P6[1], 0, -11.5)
def focal6(t): return log_ease(t, F6[0], F6[1], 50, 28)
def hit6(o, d, t):
    b = []
    if d[2] < 0:
        s = o[2]/(-d[2]); b.append(s)
        if o[2] > 25:
            s = (o[2]-25)/(-d[2]); p = o+s*d
            if 600 <= p[0] <= 1700 and p[1] <= YEND: b.append(s)
        if o[2] > 22.5:
            s = (o[2]-22.5)/(-d[2]); p = o+s*d
            if 1700 <= p[0] <= 1720 and 200 <= p[1] <= 260: b.append(s)
    if d[0] < 0 and o[0] > 1720:
        s = (1720-o[0])/d[0]; p = o+s*d
        if 0 <= p[2] <= 22.5 and 200 <= p[1] <= 260: b.append(s)
    if d[2] > 0 and o[2] < BASE:
        s = (BASE-o[2])/d[2]; p = o+s*d
        brk = t >= T_BREAK and BX[0] <= p[0] <= BX[1] and BY[0] <= p[1] <= BY[1]
        if p[0] <= FACE and p[1] <= YEND and not brk: b.append(s)
    b = [v for v in b if v > 1e-6]
    return min(b) if b else None

def break_in_frame(o, pitch, f, yaw=0.0):
    for d in frame_rays(pitch, yaw, f, 25, 25):
        if d[2] > 0 and o[2] < BASE:
            s = (BASE-o[2])/d[2]; p = o+s*d
            if BX[0] <= p[0] <= BX[1] and BY[0] <= p[1] <= BY[1]: return True
    return False


def near6(o, t, nv=17, nh=13):
    best = 1e18
    for d in frame_rays(pitch6(t), 0, focal6(t), nv, nh):
        s_ = hit6(o, d, t)
        if s_ is not None: best = min(best, s_)
    return best
def sim6(taper, dt=1/120):
    t, z, out = C6_T0, 18.0, []
    while t < T6_END:
        o = np.array([x6(t), Y6, z]); dn = near6(o, t); vx = vx6(t)
        if t < 53.6: vz = 1.45*S((t-C6_T0)/0.6)
        else:
            w = S((t-53.6)/0.8); want = R_CRUISE*z*w+1.45*(1-w)
            vz = min(want, np.sqrt(max((FRAC6*0.7*dn)**2-vx**2, 0)))
        if t > taper: vz *= 1-S((t-taper)/(T6_END-taper))
        out.append((t, z, vz, np.hypot(vx, vz)/dn)); z += vz*dt; t += dt
    return np.array(out)
def solve_c6():
    lo, hi = 54.5, 60.9
    for _ in range(16):
        mid = (lo+hi)/2
        if sim6(mid)[-1, 1] > 255: hi = mid
        else: lo = mid
    return (lo+hi)/2, sim6((lo+hi)/2)
if __name__ == '__main__':
    from text import lora
    print('== C3 ==')
    print(f'push-in {C3_PUSH} (1,100 m out, 1,000 up -> 600, 650): peak {peak_axial(*C3_PUSH, 1100, 600):.3f}/s')
    print(f'pull-back {C3_PULL}: peak {peak_axial(*C3_PULL, 600, 1100):.3f}/s; '
          f'shortest full quintic at 0.7: {brentq(lambda T: peak_axial(0, T, 600, 1100)-0.7, 0.5, 5):.2f} s')
    print(f'yaw 6.5 -> 0 over {C3_PUSH}: peak {QPEAK*6.5/(C3_PUSH[1]-C3_PUSH[0]):.2f} deg/s')
    print(f'ribbon ink 61 m: {61*pxpm(600, 24):.0f} px at 600 m, {61*pxpm(1100, 24):.0f} px at 1,100 m')
    s = 'Chapter One. It rained.'
    for (t, d) in ((20.0, 600), (22.7, 600), (24.8, 1100), (30.0, 1100), (35.7, 1100)):
        k = pxpm(d, 24); w = lora.width(s, 61*k)
        xc = (YS-ycam3(t))*k; end = (YEND-ycam3(t))*k
        print(f' t={t}: camera y {ycam3(t):6.1f}, {d} m out: column {xc-w/2:5.0f} to {xc+w/2:5.0f} px '
              f'(ink {61*k:.0f} px, title-safe +-864); deck end {end:5.0f} px; gap {end-(xc+w/2):5.0f} px')

    print('\n== C4 (leg 1 at the axial cap, leg 2 at the tracking cap and the vertical limit; problem 12) ==')
    tout, o4 = solve_c4()
    tB = o4[np.argmax(o4[:, 3] <= 450), 0]
    print(f'path length {seg[-1]:.0f} m; ease-out from {tout:.2f}; arrives {o4[-1,0]:.2f} s at {o4[-1,4]:.2f} m/s; '
          f'leg 1 ends (450 m) at {tB:.2f} s (C4_TB = {C4_TB})')
    print(f' peak rate against the nearest surface in view: {o4[o4[:,3] > 510, 5].max():.3f}/s in leg 1 (cap 0.7), '
          f'{o4[:, 5].max():.3f}/s overall (cap 1.4 after the corner); peak speed {o4[:,4].max():.0f} m/s')
    for zz in (900, 600, 450, 300, 150, 70, 52, 40, 25, 19):
        i = np.argmax(o4[:, 3] <= zz); print(f'   {zz:5.0f} m at {o4[i,0]:.2f} s (x {o4[i,2]:.0f} m, y {drift_y(o4[i,0]):.0f} m)')
    tK5 = 41.3; zK5 = np.interp(tK5, o4[:, 0], o4[:, 3])
    print(f' K5 (0:41.3): {zK5:.0f} m up, x {np.interp(tK5, o4[:,0], o4[:,2]):.0f}, pitch {pitch4(tK5):.1f} deg, focal {focal4(tK5):.1f} mm')
    # the camera's own rate for the focal rule: the larger of its rate against the nearest
    # surface in view and, in leg 2, its descent rate against the height above the roofs
    vz4 = -np.gradient(o4[:, 3], o4[:, 0]); own = np.maximum(o4[:, 5], np.where(o4[:, 3] < 450, vz4/np.maximum(o4[:, 3]-25, 13.5), 0))
    rates = np.interp(np.arange(C4_FOCAL[0], C4_FOCAL[1], 0.01), o4[:, 0], own)
    zr = lambda t: np.log(50/24)*dS((t-C4_FOCAL[0])/(C4_FOCAL[1]-C4_FOCAL[0]))/(C4_FOCAL[1]-C4_FOCAL[0])
    w = max(zr(t)-max(r, np.log(1.15)) for t, r in zip(np.arange(C4_FOCAL[0], C4_FOCAL[1], 0.01), rates))
    print(f' zoom 24->50 {C4_FOCAL}: peak {peak_log_rate(24, 50, C4_FOCAL[1]-C4_FOCAL[0]):.3f}/s; zoom minus camera rate (max) {w:.3f} (<= 0 passes)')
    print(f' pitch peaks: 0->14 {QPEAK*14/(C4_TB-C4_T0):.2f}, 14->0 {QPEAK*14/(C4_PITCH_DOWN_END-C4_TB):.2f} deg/s; '
          f'focal at the leg-1 end {focal4(C4_TB):.1f} mm, frame top {14+halfv(focal4(C4_TB)):.1f} deg up; '
          f'first rain source {np.degrees(np.arctan(150/1000)):.1f}-{np.degrees(np.arctan(150/400)):.1f} deg up')
    def col_px(t):
        s_ = np.interp(t, o4[:, 0], o4[:, 1]); xz = at(s_); cam = (xz[0], drift_y(t), xz[1]); best = None
        for zr_ in np.arange(600+37.5, 1400, 75):
            x, y, F = project(cam, pitch4(t), 0, focal4(t), (FACE, YS, zr_))
            if F > 0 and abs(x) < 960 and abs(y) < 540 and (best is None or abs(y) < abs(best[1])): best = (x, y)
        return best
    tt = np.arange(C4_T0, 39.5, 1/30); fast = None
    for a_, b_ in zip(tt[:-1], tt[1:]):
        p_, q_ = col_px(a_), col_px(b_)
        if p_ and q_ and np.hypot(q_[0]-p_[0], q_[1]-p_[1])*30 > 300: fast = a_; break
    print(f' the sentence column moves under 300 px/s on screen until {fast:.2f} s' if fast else ' column under 300 px/s throughout')
    print(f' drift: camera y at {C4_T1} = {drift_y(C4_T1):.1f} m, so room 1\'s centre is at y {drift_y(C4_T1)-0.5:.1f} m')

    print('\n== C5 (keys as a quintic Hermite: C2-continuous; rooms on a 3.5 m pitch) ==')
    tt = np.arange(T5[0], T5[-1], 0.001); vv = np.array([c5(t, 1) for t in tt])
    print(f' peak {vv.max():.3f} m/s at {tt[vv.argmax()]:.2f} s ({vv.max()/13.5:.3f}/s against the 13.5 m face; lateral cap 0.5); '
          f'min {vv.min():.3f} m/s')
    PXM = pxpm(13.5, 50)
    for (a_, b_, room, half, must, name) in READS:
        if a_ >= T5[-1]:
            print(f' {name} {a_}-{b_}: room 4 at {(room-c5(T5[-1]))*PXM:.0f} px at C6\'s start (edge {(room-c5(T5[-1]))*PXM+half:.0f}); C6 rises under 1.5 m/s'); continue
        bb = min(b_, T5[-1]); m = (tt >= a_) & (tt <= bb)
        edge = max(abs(room-c5(t))*PXM+half for t in np.arange(a_, bb+1e-9, 0.01))
        print(f' {name} {a_}-{b_}: speed <= {vv[m].max():.3f} m/s = {vv[m].max()*PXM:.0f} px/s; worst text edge {edge:.0f} px (title-safe 864)')
    for tk in (45.3, 45.8, 46.8):
        print(f' t={tk}: frame centre {c5(tk):.2f} m north of room 1; room 1 at {-c5(tk)*PXM:.0f} px, room 2 at {(PITCH5-c5(tk))*PXM:.0f} px')
    print(f' opening 2.4 m = {2.4*PXM:.0f} px; the widest text 409 px')

    print('\n== C6 (governed rise) ==')
    taper, o6 = solve_c6()
    zf = lambda t: float(np.interp(t, o6[:, 0], o6[:, 1]))
    print(f' taper from {taper:.2f} s; peak speed / nearest surface in view {o6[:,3].max():.3f}/s at {o6[o6[:,3].argmax(),0]:.2f} s (cap 0.7)')
    for t in (52.5, 53.6, 53.66, 54.4, 55.0, 55.71, 56.37, 57.0, 58.0, 58.7, 59.44, 60.0, 60.82, 61.0):
        print(f'   t={t:5.2f}: z {zf(t):6.1f} m ({np.interp(t, o6[:,0], o6[:,2]):5.1f} m/s up), x {x6(t):6.1f}, pitch {pitch6(t):6.2f}, f {focal6(t):4.1f}')
    print(f' pitch 0 -> -11.5 {P6}: {QPEAK*11.5/(P6[1]-P6[0]):.2f} deg/s; zoom 50 -> 28 {F6}: peak {peak_log_rate(50, 28, F6[1]-F6[0]):.3f}/s')
    lograte = lambda t: np.interp(t, o6[:, 0], o6[:, 2]/o6[:, 1])
    w = max(np.log(50/28)*dS((t-F6[0])/(F6[1]-F6[0]))/(F6[1]-F6[0]) - max(lograte(t), np.log(1.15)) for t in np.arange(F6[0], F6[1], 0.01))
    print(f' zoom minus the rise\'s own log-rate (max) {w:.3f} (<= 0 passes)')
    seen = []
    for kf in range(int(47.0*30), int(52.5*30)):
        t = kf/30; o = np.array([1733.5, ROOM1_Y+c5(t), 18.0])
        if break_in_frame(o, 0.0, 50): seen.append(t)
    for kf in range(int(52.5*30), int(61.0*30)):
        t = kf/30; o = np.array([x6(t), Y6, zf(t)])
        if break_in_frame(o, pitch6(t), focal6(t)): seen.append(t)
    print(f' the break in frame during C5-C6 (0:47.0-1:01.0): {"never" if not seen else (min(seen), max(seen))}')
    print(f' K7 (0:58.7): z {zf(58.7):.0f} m, pitch {pitch6(58.7):.1f}, focal {focal6(58.7):.1f} mm; frame top {pitch6(58.7)+halfv(focal6(58.7)):.1f} deg up')
