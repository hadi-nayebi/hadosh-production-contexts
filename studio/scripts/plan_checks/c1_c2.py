"""C1 and C2 frame by frame (R1), the far decks against the frame (R2), the
wall in frame (A1). Run: python3 c1_c2.py"""
import numpy as np
from common import *

XW = 1651.0            # the hero window's facade line (word x)
FACE, BASE, TOP = 1850.0, 600.0, 1400.0
FPS = 30

# ---------- the hero line's height h(t) (§2.1 word law + R1) ----------
# 1.0-5.0 s: ln h is a degree-6 polynomial: at rest at 22 m at 1.0 s, 40 m at 3.0 s,
# 200 m at 5.0 s arriving at 0.73/s with zero log-acceleration.
def _row(t, d):
    return [(t**i if d == 0 else (i*t**(i-1) if (d == 1 and i >= 1) else
            (i*(i-1)*t**(i-2) if (d == 2 and i >= 2) else 0))) for i in range(7)]
_M = [_row(1.0, 0), _row(1.0, 1), _row(1.0, 2), _row(3.0, 0), _row(5.0, 0), _row(5.0, 1), _row(5.0, 2)]
_b = [np.log(22), 0, 0, np.log(40), np.log(200), 0.73, 0]
_c = np.linalg.solve(np.array(_M, float), np.array(_b, float))
def _L(t, d=0): return float(np.dot(_c, _row(t, d)))
T300 = 5.0 + np.log(1.5)/0.73                     # 300 m
_rest = herm5(300, 0.73*300, 0.73**2*300, BASE, 0, 0, 7.3-T300)
def h(t, d=0):
    if t < 1.0: return [22.0, 0, 0][d]
    if t <= 5.0:
        L, L1, L2 = _L(t), _L(t, 1), _L(t, 2); H = np.exp(L)
        return [H, H*L1, H*(L1*L1+L2)][d]
    if t <= T300:
        H = 200*np.exp(0.73*(t-5.0)); return [H, 0.73*H, 0.73**2*H][d]
    if t <= 7.3: return float(_rest(t-T300, d))
    return [BASE, 0, 0][d]

# ---------- camera ----------
_e = herm5(8/22, 0, 0, 0.43, 0.04, 0, 2.3)        # east offset / h, 5.0-7.3
def east(t, d=0):
    if t < 5.0: return [8/22, 0][d]
    return float(_e(t-5.0, d))
def drop(t, d=0):                                   # drop below the line / h
    u1, u2 = (t-1.0)/4.0, (t-5.0)/2.3
    return [0.05*S(u1)+0.23*S(u2), 0.05*dS(u1)/4.0+0.23*dS(u2)/2.3][d]
def law(t):
    H, H1 = h(t), h(t, 1)
    return (XW+east(t)*H, H*(1-drop(t)),
            east(t, 1)*H+east(t)*H1, H1*(1-drop(t))-H*drop(t, 1))
def _acc(t, e=1e-4):
    a, b = law(t-e), law(t+e); return (b[2]-a[2])/(2*e), (b[3]-a[3])/(2*e)
TB = 2.4
_xs, _zs, _vxs, _vzs = law(TB); _axs, _azs = _acc(TB)
_x7, _z7, _vx7, _vz7 = law(7.3)
V9 = np.array([800.0, 140.0]); V9 = 20*V9/np.linalg.norm(V9)    # along C2's first tangent
_hx = herm5(_x7, _vx7, 0, 1950, V9[0], 0, 1.7); _hz = herm5(_z7, _vz7, 0, 450, V9[1], 0, 1.7)
def cam1(t):
    if t < TB:
        w, w1 = S(t/TB), dS(t/TB)/TB
        xl, zl, vxl, vzl = law(t) if t >= 1.0 else (XW+8.0, 22.0, 0.0, 0.0)
        xa = XW+8.3-0.25*t
        return ((1-w)*xa+w*xl, 22+w*(zl-22),
                -(1-w)*0.25+w1*(xl-xa)+w*vxl, w1*(zl-22)+w*vzl)
    if t <= 7.3: return law(t)
    return float(_hx(t-7.3)), float(_hz(t-7.3)), float(_hx(t-7.3, 1)), float(_hz(t-7.3, 1))

def pitch(t):
    if t < 2.5: return 0.0
    if t <= 7.3: return ease(t, 2.5, 7.3, 0, 25)
    if t <= 7.6: return 25.0
    return ease(t, 7.6, 12.9, 25, 0)
def pitch_rate(t):
    if 2.5 <= t <= 7.3: return ease_rate(t, 2.5, 7.3, 0, 25)
    if t >= 7.6: return ease_rate(t, 7.6, 12.9, 25, 0)
    return 0.0
def focal(t):
    if t < 9.2: return log_ease(t, 4.85, 7.3, 35, 42)
    return log_ease(t, 9.2, 11.0, 42, 24)

# ---------- C2 path: quadratic Bezier, rate-governed ----------
P0, PC, P1 = np.array([1950., 450.]), np.array([2350., 520.]), np.array([2950., 1000.])
def bez(p): return (1-p)**2*P0+2*(1-p)*p*PC+p*p*P1, 2*(1-p)*(PC-P0)+2*p*(P1-PC)
def dnear2(P):
    x, z = P
    dx = max(x-FACE, 0); dz = 0 if BASE <= z <= TOP else (BASE-z if z < BASE else z-TOP)
    return min(np.hypot(dx, dz), z)
def run_c2(tout, tin=0.8, T0=9.0, T1=13.1, cap=0.7, dt=1/600):
    r0 = 20/dnear2(P0); p, t, out = 0.0, T0, []
    while t < T1-1e-9:
        if t < T0+tin: r = r0+(cap-r0)*S((t-T0)/tin)
        elif t < tout: r = cap
        else: r = cap*(1-S((t-tout)/(T1-tout)))
        P, dP = bez(p); sp = r*dnear2(P)
        out.append((t, P[0], P[1], sp, r)); p += sp/np.linalg.norm(dP)*dt; t += dt
    return p, np.array(out)
lo, hi = 10.0, 13.09
for _ in range(40):
    mid = (lo+hi)/2
    if run_c2(mid)[0] > 1: hi = mid
    else: lo = mid
TOUT = (lo+hi)/2
_, C2 = run_c2(TOUT)
def cam2(t): return np.interp(t, C2[:, 0], C2[:, 1]), np.interp(t, C2[:, 0], C2[:, 2])
def camx(t):
    if t < 9.0: return cam1(t)[0]
    if t <= 13.1: return cam2(t)[0]
    return 2950.0
def camz(t):
    if t < 9.0: return cam1(t)[1]
    if t <= 13.1: return cam2(t)[1]
    return 1000.0

# ---------- north drift and yaw (R2) ----------
DRIFT, TD0, TD1 = 8.0, 11.5, 13.1
_tt = np.linspace(TD0, TD1, 2001)
_yy = np.concatenate([[0], np.cumsum(DRIFT*S((_tt[1:]-TD0)/(TD1-TD0))*np.diff(_tt))])
def camy(t):
    if t < TD0: return 0.0
    if t <= TD1: return float(np.interp(t, _tt, _yy))
    return _yy[-1]+DRIFT*(t-TD1)
Y_DEG, Y0, Y1, YB0, YB1 = 6.5, 11.95, 13.5, 16.8, 20.0   # revision 4: the turn back runs with C3's push-in
def yaw(t):
    if t < YB0: return ease(t, Y0, Y1, 0, Y_DEG) if t >= Y0 else 0.0
    return ease(t, YB0, YB1, Y_DEG, 0)
def fcl(t):
    return focal(t) if t <= 11.0 else 24.0
END = (FACE, 450.0)          # Google's deck end corner (x, y)
FAR = (-1000.0, 2500.0)      # the far decks' nearest corner
def az(P, t):
    """horizontal angle (deg, + = right) and forward distance of a ground point"""
    rx, ry = P[0]-camx(t), P[1]-camy(t); ps = np.radians(yaw(t))
    fwd = -(rx*np.cos(ps)+ry*np.sin(ps)); rt = -rx*np.sin(ps)+ry*np.cos(ps)
    return np.degrees(np.arctan2(rt, fwd)), fwd

if __name__ == '__main__':
    print('== R1: C1 frame by frame ==')
    print(f'300 m at {T300:.3f} s; ln-rate 3-5 s avg {np.log(5)/2:.3f}/s')
    hv = [h(t, 1) for t in np.arange(1.0, 7.3, 0.001)]
    print(f'word velocity min {min(hv):.2f} m/s (monotone rise: {min(hv) >= -1e-9}); max {max(hv):.0f} m/s')
    worst = (0, 0); gmin = (1e9, 0); rows = []
    def word_px(t):
        H = h(t); L = H/48.9; xc, zc, _, _ = cam1(t) if t < 9.0 else (camx(t), camz(t), 0, 0)
        # before rest: the line's centre at h; at rest: the beads hang touching the base,
        # centre 0.5 bead (0.575 L) below it
        zc_w = H if t < 7.3 else BASE-0.575*L
        _, y, F = project((xc, 0, zc), pitch(t), 0, fcl(t), (XW, 0, zc_w))
        _, yt, _ = project((xc, 0, zc), pitch(t), 0, fcl(t), (XW, 0, zc_w+L/2))
        _, yb, _ = project((xc, 0, zc), pitch(t), 0, fcl(t), (XW, 0, zc_w-L/2))
        return y, yt-yb, F
    for k in range(int(3.0*FPS), int(9.5*FPS)+1):
        t = k/FPS; y, g, F = word_px(t)
        top = y+0.575*g          # bead (or line) top edge
        if abs(y)+0.575*g > worst[0]: worst = (abs(y)+0.575*g, t)
        if g < gmin[0]: gmin = (g, t)
    ymax = max(abs(word_px(k/FPS)[0]) for k in range(int(3.0*FPS), int(9.5*FPS)+1))
    print(f'0:03.0-0:09.5: line centre within {ymax:.0f} px of centre; outer edge of glyph/bead '
          f'{worst[0]:.0f} px at {worst[1]:.2f} s (title-safe 486, frame 540); '
          f'smallest glyph {gmin[0]:.1f} px at {gmin[1]:.2f} s')
    for t in [0, 1.0, 2.0, 3.0, 4.0, 5.0, 5.56, 6.0, 6.2, 6.6, 7.0, 7.3, 7.6, 8.0, 8.3, 8.4, 8.6, 9.0, 9.5]:
        y, g, F = word_px(t); xc, zc, vx, vz = cam1(t) if t < 9.0 else (camx(t), camz(t), 0, 0)
        print(f' t={t:4.2f} h={h(t):6.1f} cam=({xc:7.1f},{zc:6.1f}) pitch={pitch(t):5.2f} f={fcl(t):5.2f} '
              f'line y={y:5.0f}px glyph={g:5.1f}px bead={1.15*g:5.1f}px dist={F:6.1f} m')
    print(f'pitch peaks: 0->25 {QPEAK*25/4.8:.2f} deg/s; 25->0 {QPEAK*25/5.3:.2f} deg/s')
    zr = max(abs(np.log(42/35))*dS((t-4.85)/2.45)/2.45 for t in np.arange(4.85, 7.3, 0.001))
    print(f'C1 zoom 35->42 peak {pct(zr):.2f} %/s')
    # glyph growth during the tracking zoom (focal clause: <= 2 %)
    gs = [word_px(t)[1] for t in np.arange(4.85, 7.31, 1/FPS)]
    print(f'glyph during the zoom: start {gs[0]:.1f}, max {max(gs):.1f} (+{(max(gs)/gs[0]-1)*100:.2f} %), end {gs[-1]:.1f}')

    # nearest surface in view (the word excluded: it is the tracked subject)
    def dview(t):
        xc, zc, _, _ = cam1(t); th = pitch(t); f = fcl(t); best = 1e9
        for d in frame_rays(th, 0, f, 41, 3):
            dx, dz = d[0], d[2]; c = []
            if xc > 1650 and dx < 0:                       # the block's east face (to 26 m)
                s = (1650-xc)/dx; z = zc+s*dz
                if 0 <= z <= 26: c.append(s)
            if dz < 0:
                s = (zc-26)/(-dz) if zc > 26 else 1e9; x = xc+s*dx
                if x <= 1650: c.append(s)                  # roofs west of the face
                s = zc/(-dz); x = xc+s*dx
                if x > 1650: c.append(s)                   # street, quay, sea
            if dz > 0 and zc < BASE:
                s = (BASE-zc)/dz; x = xc+s*dx
                if x < FACE: c.append(s)                   # the deck base
            if xc > FACE and dx < 0:
                s = (FACE-xc)/dx; z = zc+s*dz
                if BASE <= z <= TOP: c.append(s)           # the cliff face
            if c: best = min(best, min(c))
        return best
    pk = (0, 0); vmin = 1e9
    for k in range(0, 9*FPS):
        t = k/FPS; xc, zc, vx, vz = cam1(t); sp = np.hypot(vx, vz)
        r = sp/dview(t); vmin = min(vmin, sp)
        if r > pk[0]: pk = (r, t)
    print(f'C1 peak speed / nearest surface in view (word excluded): {pk[0]:.3f}/s at {pk[1]:.2f} s '
          f'(tracking cap 1.4); min speed {vmin:.2f} m/s')

    print('\n== C2 ==')
    print(f'0.7/s held from {9.0+0.8:.1f} to {TOUT:.2f} s')
    for tt in [9.0, 9.5, 11.0, 12.0, 13.1]:
        print(f' t={tt}: x={camx(tt):7.1f} z={camz(tt):6.1f}')
    zr = max(abs(np.log(24/42))*dS((t-9.2)/1.8)/1.8 - max(np.interp(t, C2[:, 0], C2[:, 4]), np.log(1.15))
             for t in np.arange(9.2, 11.0, 1/240))
    print(f'C2 zoom 42->24 peak {QPEAK*np.log(42/24)/1.8:.3f}/s; worst (zoom - allowed) = {zr:.4f} (<= 0 passes)')

    print('\n== R2: Google\'s end and the far decks ==')
    comp = []; far_in = []; end_in = []
    for k in range(int(9.0*FPS), int(17.0*FPS)+1):
        t = k/FPS; hw = halfh(fcl(t))
        g, _ = az(END, t); f, _ = az(FAR, t)
        gi, fi = g < hw-0.5, f < hw
        if gi: end_in.append(t)
        if fi: far_in.append(t)
        if gi and fi: comp.append(t)
    print(f'line 4 composition (end, gap and far decks all in frame): {min(comp):.2f}-{max(comp):.2f} s ({len(comp)/FPS:.2f} s)')
    print(f'far decks last in frame {max(far_in):.2f} s; Google\'s end first in frame {min(end_in):.2f} s')
    fmin, gmax = 99, -99
    for k in range(int(12.97*FPS)+1, int(16.8*FPS)+1):
        t = k/FPS; fmin = min(fmin, az(FAR, t)[0]); gmax = max(gmax, az(END, t)[0])
    print(f'hold 0:13.0-0:16.8: far decks nearest point >= {fmin:.2f} deg (half-width {halfh(24):.2f}); '
          f'Google\'s end <= {gmax:.2f} deg')
    print(f'yaw peaks: out {QPEAK*Y_DEG/(Y1-Y0):.2f} deg/s, back {QPEAK*Y_DEG/(YB1-YB0):.2f} deg/s')
    # the wall: base and top across the frame during the hold, 13.1-17.0
    worst_top = 0; outside = []
    for k in range(int(12.9*FPS), int(16.8*FPS)+1):     # revision 4: the shrink starts at 0:12.95
        t = k/FPS
        for y in np.linspace(-3000, 450, 300):
            a, fwd = az((FACE, y), t)
            if abs(a) > halfh(24): continue
            e = np.degrees(np.arctan(400/fwd))
            worst_top = max(worst_top, e)
            if e > tsv(24): outside.append((t, a, xpx(a, 24), e))
    print(f'0:12.9-0:16.8: wall top/base elevation max {worst_top:.2f} deg (frame {halfv(24):.2f}, title-safe {tsv(24):.2f})')
    if outside:
        xs = [o[2] for o in outside]
        print(f' outside title-safe only right of {min(xs):.0f} px (deck end side), max elevation '
              f'{max(o[3] for o in outside):.2f} deg = {ypx(max(o[3] for o in outside), 24):.0f} px vs 486')
        print(f' middle 80% of width = within {0.8*960:.0f} px of centre')
    for t in [12.0, 13.1, 15.5, 17.0, 20.5, 35.6]:
        g, fw = az(END, t); f, _ = az(FAR, t)
        print(f' t={t}: y={camy(t):6.1f} yaw={yaw(t):4.2f} end {g:5.2f} deg = {xpx(g, fcl(t)):4.0f} px; '
              f'far {f:5.2f} deg = {xpx(f, fcl(t)):5.0f} px (frame edge 960)')
    print(f'line 7 drift on screen at 600 m, 24 mm: {DRIFT*pxpm(600, 24):.1f} px/s')
