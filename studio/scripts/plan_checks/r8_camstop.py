"""Revision 8: the camera-stop rule checked on the plan's own camera, before anything is drawn (shot plan §2.5, §2.6 G8).

Run: python3 r8_camstop.py            (output: out_rev8/r8_camstop.txt)

The rule (revision 8): the camera's on-screen image speed never falls under 10 px/s (at 1080p) for 0.3 s or more
anywhere but the final fade, and every start is eased (no step in image speed of more than 30 px/s in one 1/30 s
frame from under 10 px/s). The plan designs to a margin: 15 px/s or more at every frame.

The image speed is estimated the way G8 measures it on an animatic or a render: the median screen motion of the
surfaces in view. A 17 x 11 grid of rays over the frame is cast at time t into proxy geometry for that part of the
world (the opening block's facade and roof, the deck's base, face and top, the sea and ground, the 2017 office's
walls, board and desk); each hit point is projected with the camera at t - dt and t + dt; the median of the screen
displacements of the points that stay in frame, divided by 2 dt, is the image speed. Sky (no hit) is left out, as
G8's feature tracker finds nothing in it.

Part 1 checks the estimator on revision 7's camera (scripts/boards/campath.py, which animatic v4 was drawn from)
against the stops G8 measured on animatic v4 (out_rev8/camera_stop_animatic.txt): it must find a dip at each.
Part 2 gives revision 8's re-keyed camera at each of those places and its image speed:
  R8-C1  the opening: the push already moving at frame 0, so the turn from the push into the crane never halts;
  R8-C3a line 5: a truck north along the coast from 0:12.2 (36 m/s by 0:13.2), through the sink, the held film and the
         swell, into C3's truck (0:16.9); the truck turns at 1,050 m north (was 950), now at 0:23.9, and the strip's row
         starts 170 m further north, so the strip's kinds in frame match revision 7's count;
  R8-C3b line 8: the truck turns south at 0:23.9, while the rise and tilt still carry the image; the truck south
         is moving 15 m/s by 0:25.1 and joins revision 7's curve at 0:30.0 (later positions unchanged);
  R8-C7  the yaw toward the plant begins at 0:59.7 (was 1:00.0), carrying the C6-C7 handover;
  R8-C9  the pitch never holds over the night land: -25 deg at 1:13.3 -> -31 deg at 1:17.6 (still turning,
         -0.9 deg/s) -> -42 deg at 1:22.6, one C2 curve, so the top of the climb (1:17.6-1:18.6) is carried;
  R8-C12 the back-out from the board: the drift north eases out while the back-out east eases in (1:50.6-1:51.5),
         0.55 m/s to the window, 0.45 m/s through the reveal, then the pull-back outside accelerates into revision 7's
         curve at 1:56.84; no part comes to rest;
  R8-C13 the vantage: a truck north at 36 m/s through Act 4's swell (2:05.0-2:07.0), handed to C14's descent, which
         turns it south; line 5's rhyme (R8-C3a) is the same truck;
  R8-C14 the closing rooms: the push never stops (11 -> 9.5 m by 2:16.26, 8.0 m at 2:18.6, 7.55 m at 2:19.66), the truck
         south rides inside it, and C15's pre-lift rise is eased in from 2:18.0.
"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'boards'))
from common import S, dS, herm5, ease
import campath as CP
import r6_cams as C6R
from r6_act1 import thick

OUT = os.path.join(HERE, 'out_rev8', 'r8_camstop.txt')
LOG = []
def say(s=''):
    print(s); LOG.append(s)
def mmss(t): m = int(t//60); return f'{m}:{t-60*m:05.2f}'

# ---------------------------------------------------------------- projection
def basis(pitch, yaw):
    p, y = np.radians(pitch), np.radians(yaw)
    fwd = np.array([-np.cos(p)*np.cos(y), -np.cos(p)*np.sin(y), np.sin(p)])
    right = np.array([-np.sin(y), np.cos(y), 0.0])
    up = np.cross(right, fwd)
    return fwd, right, up

def project(cam, P):
    o, pitch, yaw, f = cam
    fwd, right, up = basis(pitch, yaw)
    r = P - o
    F = r @ fwd
    return (r @ right)/F*f/18.0*960, (r @ up)/F*f/10.125*540, F

def rays(cam, nx=17, ny=11):
    o, pitch, yaw, f = cam
    fwd, right, up = basis(pitch, yaw)
    D = []
    for a in np.linspace(-0.95, 0.95, ny):
        for b in np.linspace(-0.95, 0.95, nx):
            d = fwd + a*10.125/f*up + b*18.0/f*right
            D.append(d/np.linalg.norm(d))
    return np.array(D)

# ---------------------------------------------------------------- proxy geometry: axis-aligned rectangles
# (axis, value, (lo1, hi1), (lo2, hi2)) where the other two axes are taken in order (x, y, z) without `axis`
INF = 1e7
def scene(t):
    R = [(2, 0.0, (-INF, INF), (-INF, INF))]                       # ground and sea
    deck = t < 83.61 or t > 122.8
    if deck:
        if t < 20: top = 600.0 + float(thick(t))
        elif t < 83.61: top = 1400.0
        elif t < 125.3: top = 602.4
        elif t < 127.6: top = 600.0 + float(thick(t - (125.3 - 14.21)))
        else: top = 1400.0
        R += [(2, 600.0, (-25000, 1850.0), (-INF, INF)),            # the underside
              (0, 1850.0, (-INF, INF), (600.0, top)),               # the face
              (2, top, (-25000, 1850.0), (-INF, INF))]              # the top
    R += [(0, 1650.7, (-9.0, 18.0), (0.0, 25.5)),                   # the opening block's east face
          (2, 25.5, (1630.0, 1650.7), (-9.0, 18.0)),                # its roof
          (2, 20.0, (-1200.0, 1630.0), (-INF, INF))]                # the city's roofs (a proxy plane)
    # the 2017 office (interior) and its east face with its neighbours along the lane
    R += [(0, -708.3, (79.0, 84.0), (7.0, 10.4)),                   # the board wall (west)
          (1, 79.0, (-708.3, -700.3), (7.0, 10.4)),                 # south wall
          (1, 84.0, (-708.3, -700.3), (7.0, 10.4)),                 # north wall
          (2, 7.75, (-701.5, -700.4), (79.2, 83.8)),                # the desk by the windows
          (2, 7.75, (-707.3, -701.5), (79.6, 80.6)),                # the reading table
          (2, 10.4, (-708.3, -700.3), (79.0, 84.0)),                # ceiling
          (2, 7.0, (-708.3, -700.3), (79.0, 84.0))]                 # floor
    R += [(0, -700.0, (0.0, 79.0), (0.0, 12.0)), (0, -700.0, (84.0, 160.0), (0.0, 12.0)),   # the lane's west facades
          (0, -700.0, (79.0, 84.0), (0.0, 7.9)), (0, -700.0, (79.0, 84.0), (9.2, 12.0)),     # the office's east face
          (0, -700.0, (80.5, 82.5), (7.9, 9.2)), (0, -700.0, (83.5, 84.0), (7.9, 9.2)), (0, -700.0, (79.0, 79.5), (7.9, 9.2)),
          (1, 82.5, (-700.3, -700.0), (7.9, 9.2)), (1, 83.5, (-700.3, -700.0), (7.9, 9.2)),  # the north window's reveal
          (2, 12.0, (-760.0, -700.0), (0.0, 160.0))]
    return R

def hit(o, d, R):
    best = np.full(len(d), np.inf)
    for ax, v, r1, r2 in R:
        oth = [k for k in range(3) if k != ax]
        with np.errstate(divide='ignore', invalid='ignore'):
            s = (v - o[ax])/d[:, ax]
        P = o + s[:, None]*d
        ok = (s > 0.05) & (P[:, oth[0]] >= r1[0]) & (P[:, oth[0]] <= r1[1]) & (P[:, oth[1]] >= r2[0]) & (P[:, oth[1]] <= r2[1])
        best = np.where(ok & (s < best), s, best)
    good = np.isfinite(best)
    return o + best[good, None]*d[good]

def image_speed(camf, t, dt=1/60):
    c = camf(t)
    P = hit(np.asarray(c[0], float), rays(c), scene(t))
    if len(P) < 8:
        return np.nan
    a = project(camf(t-dt), P); b = project(camf(t+dt), P)
    ok = (a[2] > 0) & (b[2] > 0) & (np.abs(a[0]) < 960) & (np.abs(a[1]) < 540) & (np.abs(b[0]) < 960) & (np.abs(b[1]) < 540)
    if ok.sum() < 8:
        return np.nan
    return float(np.median(np.hypot(b[0][ok]-a[0][ok], b[1][ok]-a[1][ok])))/(2*dt)

def profile(camf, t0, t1, step=1/30):
    ts = np.arange(t0, t1+1e-9, step)
    return ts, np.array([image_speed(camf, t) for t in ts])

def stops(ts, v, thr=10.0, length=0.3):
    out, k = [], 0
    while k < len(v):
        if v[k] < thr:
            j = k
            while j < len(v) and v[j] < thr:
                j += 1
            if ts[min(j, len(ts)-1)] - ts[k] >= length - 1e-9:
                out.append((ts[k], ts[min(j, len(ts)-1)], float(np.nanmin(v[k:j]))))
            k = j
        else:
            k += 1
    return out

def report(name, camf, t0, t1):
    ts, v = profile(camf, t0, t1)
    st = stops(ts, v)
    k = int(np.nanargmin(v))
    jumps = np.abs(np.diff(v))
    fromstill = [(ts[i+1], v[i], v[i+1]) for i in range(len(v)-1) if v[i] < 10 and v[i+1] - v[i] > 30]
    say(f'  {name:46s} {mmss(t0)}-{mmss(t1)}: slowest {v[k]:6.1f} px/s at {mmss(ts[k])}; '
        f'stops {"none" if not st else ", ".join(f"{mmss(a)}-{mmss(b)} (min {m:.1f})" for a, b, m in st)}; '
        f'largest one-frame change {np.nanmax(jumps):.0f} px/s{"; unease starts " + str(len(fromstill)) if fromstill else ""}')
    return ts, v, st

# ---------------------------------------------------------------- revision 8 camera re-keys
rev7 = CP.cam_at7          # (revision 8.1: campath.cam_at is now revision 8.1's camera; revision 7's is cam_at7)

# R8-C1: the push already moving at frame 0. Revision 7's push (0.27 m/s) reverses into the crane's eastward follow
# at about 0:01.3. Revision 8 starts the camera 0.30 m further east with an extra westward glide that fades by 0:01.6
# (e = A (1 - t/T)^3: C2-continuous at T), and keeps the eastward follow from beginning before the rise has begun.
A1, T1 = 0.30, 1.6
P1_START = 2.0                                          # C1's pitch-up begins at 0:01.9 (was 0:02.5), still +25 deg at 0:07.3
def pitch8_c1(t):
    if t < P1_START: return 0.0
    if t <= 7.3: return float(ease(t, P1_START, 7.3, 0.0, 25.0))
    return None
def cam8_c1(t):
    o, p, y, f = rev7(t)
    o = np.array(o, float)
    if t < T1:
        o[0] += A1*(1 - t/T1)**3
    q = pitch8_c1(t)
    if q is not None:
        p = q
    return o, p, y, f

# R8-C3: the C3 truck, re-keyed (lateral y only; x, z, pitch and lens as revision 7).
Y_TURN, T_TURN, V5 = 1050.0, 23.9, 36.0
STRIP_SHIFT = 170.0                                     # the strip's row starts 170 m further north (Y0 -742 -> -572 m)
TA0, TA1 = 12.2, 13.2                                  # the truck's ease-in to 36 m/s (line 5)
def _vramp(t):                                          # velocity of the ease-in
    return V5*S((t-TA0)/(TA1-TA0))
_tt = np.linspace(TA0, TA1, 401)
_yA1 = float(np.trapezoid([_vramp(x) for x in _tt], _tt))
Y169 = _yA1 + V5*(16.9-TA1)
A_TURN = -24.0                                          # the turn's southward acceleration (m/s^2)
_north = herm5(Y169, V5, 0.0, Y_TURN, 0.0, A_TURN, T_TURN-16.9)
def _y7(t): return float(CP.truck_y(t))
def _v7(t, h=1e-3): return (_y7(t+h)-_y7(t-h))/(2*h)
def _a7(t, h=1e-2): return (_y7(t+h)-2*_y7(t)+_y7(t-h))/(h*h)
T_JOIN = 30.0
_south = herm5(Y_TURN, 0.0, A_TURN, _y7(T_JOIN), _v7(T_JOIN), _a7(T_JOIN), T_JOIN-T_TURN)
def truck8(t):
    if t < TA0: return 0.0
    if t < TA1:
        tt = np.linspace(TA0, t, 101); return float(np.trapezoid([_vramp(x) for x in tt], tt))
    if t < 16.9: return _yA1 + V5*(t-TA1)
    if t < T_TURN: return float(_north(t-16.9))
    if t < T_JOIN: return float(_south(t-T_TURN))
    return _y7(t)
PITCH_END = 0.6                                         # line 8: the tilt back ends 0.6 deg up (wall top +441 px)
def cam8_c3(t):
    o, p, y, f = rev7(t)
    o = np.array(o, float)
    if 12.0 <= t < 38.6:
        o[1] += truck8(t) - _y7(t)
    if CP.UP7[0] <= t < 34.8:
        p = p + PITCH_END*S((t-CP.UP7[0])/(CP.UP7[1]-CP.UP7[0]))
    return o, p, y, f

# R8-C7: the yaw toward the plant from 0:59.7 (was 1:00.0), ending 1:04.5 as before.
YAW8 = (59.7, 64.5, 19.0)
def yaw8(t):
    a, b, Y = YAW8
    if t < a: return 0.0
    if t < b: return float(ease(t, a, b, 0.0, Y))
    if t < 66.6: return Y
    return float(C6R.yaw_r6(t)) if t < 71.2 else 0.0
def cam8_c7(t):
    o, p, y, f = rev7(t)
    if 59.0 <= t < 66.6:
        y = yaw8(t)
    return o, p, y, f

# R8-C9: one pitch curve from the break to the 2017 window (r8_c8_c10.pitch8), and the second widening sooner.
import r8_c8_c10 as RC
def pitch8_c9(t): return RC.pitch8(t)
def cam8_c9(t): return RC.cam8(t)

# R8-C12: the back-out from the board, one continuous move.
XIN, XOUT = -700.3, -700.0                              # the north east window's inner and outer faces
T_B0, T_B1, T_B2, T_B3 = 110.6, 113.3, 114.3, 116.84
_x7_116 = float(rev7(T_B3)[0][0])
_v7_116 = (float(rev7(T_B3+0.02)[0][0]) - float(rev7(T_B3-0.02)[0][0]))/0.04
_a7_116 = (float(rev7(T_B3+0.05)[0][0]) - 2*_x7_116 + float(rev7(T_B3-0.05)[0][0]))/0.0025
_b1 = herm5(CP.X12_IN, 0.0, 0.30, XIN-0.10, 0.50, 0.0, T_B1-T_B0)
_b2 = herm5(XIN-0.10, 0.50, 0.0, XOUT+0.10, 0.50, 0.0, T_B2-T_B1)
_b3 = herm5(XOUT+0.10, 0.50, 0.0, _x7_116, _v7_116, _a7_116, T_B3-T_B2)
def x8_c12(t):
    if t < T_B0: return None
    if t < T_B1: return float(_b1(t-T_B0))
    if t < T_B2: return float(_b2(t-T_B1))
    if t < T_B3: return float(_b3(t-T_B2))
    return None
def cam8_c12(t):
    o, p, y, f = rev7(t)
    o = np.array(o, float)
    x = x8_c12(t)
    if x is not None:
        o[0] = x
        p = float(ease(min(t, 114.3), T_B0, 114.3, -3.0, -4.0)) if t < 114.5 else p
        f = 65.0 if t < 114.5 else f
    return o, p, y, f

# R8-C13/C14: a truck north at the vantage through the swell, handed to C14's descent.
TV0, TV1, TV2 = 125.0, 125.8, 127.0
def _vv(t): return V5*S((t-TV0)/(TV1-TV0))
def e13(t):
    if t < TV0: return 0.0
    tt = np.linspace(TV0, min(t, TV2), 121)
    return float(np.trapezoid([_vv(x) for x in tt], tt))
E127 = e13(TV2)
_y13_127 = float(rev7(127.0)[0][1])
_y14 = herm5(_y13_127 + E127, V5, 0.0, 2.25, 0.0, 0.0, 134.4-127.0)
def cam8_c14a(t):
    o, p, y, f = rev7(t)
    o = np.array(o, float)
    if TV0 <= t < 127.0:
        o[1] += e13(t)
    elif 127.0 <= t < 134.4:
        o[1] = float(_y14(t-127.0))
    return o, p, y, f

# R8-C14 push and C15's start.
_q1 = herm5(11.0, -0.45, 0.0, 9.5, -0.75, 0.0, 136.26-134.4)
_q2 = herm5(9.5, -0.75, 0.0, 8.0, -0.55, 0.0, 138.6-136.26)
_q3 = herm5(8.0, -0.55, 0.0, 7.55, -0.30, 0.0, 139.66-138.6)
_q4 = herm5(7.55, -0.30, 0.0, 7.40, 0.0, 0.0, 140.9-139.66)
def push8(t):
    if t < 136.26: return float(_q1(t-134.4))
    if t < 138.6: return float(_q2(t-136.26))
    if t < 139.66: return float(_q3(t-138.6))
    return float(_q4(min(t, 140.9)-139.66))
TR8 = (135.6, 138.4)                                    # the truck 2.25 m south, inside the push
def zpre8(t):                                           # the pre-lift rise eased in from 2:18.0, 0.25 m/s by 2:19.0
    if t < 138.0: return 22.0
    if t < 139.0:
        tt = np.linspace(138.0, t, 51); return 22.0 + float(np.trapezoid(0.25*S((tt-138.0)/1.0), tt))
    return 22.0 + float(np.trapezoid(0.25*S((np.linspace(138, 139, 51)-138.0)/1.0), np.linspace(138, 139, 51))) + 0.25*(t-139.0)
def cam8_c14b(t):
    if t < 134.4:
        return cam8_c14a(t)
    if t < CP.LIFT:
        return np.array([CP.XW_+push8(t), float(ease(t, TR8[0], TR8[1], 2.25, 0.0)), zpre8(t)]), 0.0, 0.0, 42.0
    # C15: C1's law from "turn", its offset east blended from the push's last position over the word's first 0.6 s
    o, p, y, f = rev7(t)
    o = np.array(o, float)
    h = CP.river_word_h(t)
    s = S(min((t-CP.LIFT)/0.6, 1.0))
    z_pre = zpre8(CP.LIFT)
    o[2] = h*(1-0.0507*s)+(z_pre-22.0)*(1-s)
    o[0] = CP.XW_ + push8(t)*(1-s) + (8/22*h)*s if t < CP.LIFT+0.6 else o[0]
    return o, p, y, f

import r8_roofs as RF
def roof_bump(t):
    for _, _, keys, D in RF.R8:
        if keys[0] <= t <= keys[3]:
            return RF.bump(t, *keys, D)
    return 0.0
def cam8(t):
    o, p, y, f = _cam8(t)
    b = roof_bump(t)
    if b:
        o = np.array(o, float); o[0] += b
    return o, p, y, f
C6P8 = (53.4, 58.5)                                     # C6's tilt down 0 -> -11.5 deg begins 0:53.4 (was 0:53.9)
def cam8_c6(t):
    o, p, y, f = rev7(t)
    return o, float(ease(t, C6P8[0], C6P8[1], 0.0, -11.5)) if t < C6P8[1] else p, y, f
def _cam8(t):
    if 52.5 <= t < 59.0: return cam8_c6(t)
    if t < 9.0: return cam8_c1(t)
    if t < 43.4: return cam8_c3(t)
    if 59.0 <= t < 66.6: return cam8_c7(t)
    if 70.0 <= t < 82.6: return cam8_c9(t)
    if 110.6 <= t < 116.84: return cam8_c12(t)
    if 125.0 <= t < 145.4: return cam8_c14b(t)
    return rev7(t)

WINDOWS = [('C1: the opening and the turn into the crane', 0.0, 3.2),
           ('C2-C3: line 5 (sink, held film, swell, truck)', 12.0, 17.6),
           ('C3: line 8 (the truck turns, the tilt ends)', 23.6, 27.0),
           ('C6-C7: the handover and the yaw', 59.2, 61.2),
           ('C8-C9: the region view (the pitch lifts and turns down)', 70.0, 77.0),
           ('C9-C10: the top of the climb', 77.0, 79.2),
           ('C11-C12: leaving the board', 110.2, 117.2),
           ('C13-C14: the vantage, the swell, the descent', 125.4, 128.2),
           ('C14-C15: the closing rooms', 133.8, 141.0),
           ('C4: the landing at her window (roof clearance)', 39.6, 43.8),
           ('C6: the rise off her floor (roof clearance)', 52.6, 56.0)]

def main():
    say('Revision 8, the camera-stop rule on the plan camera (r8_camstop.py)')
    say('rule: image speed (median screen motion of the surfaces in view, 1080p) never under 10 px/s for 0.3 s or more;')
    say('      design margin 15 px/s; starts eased (no jump over 30 px/s in one frame from under 10 px/s)\n')
    say('1. Revision 7 (campath.cam_at, as animatic v4 drew it): the estimator against G8 on animatic v4')
    say('   G8 on v4 (camera_stop_animatic.txt): stops at 0:00.0, 0:13.0, 0:13.7, 0:14.8-0:17.0, 0:25.1, 1:00.0, 1:17.8-1:18.5,')
    say('   1:51.4, 1:53.4, 1:54.4, 2:05.9-2:07.2, 2:18.1; uneased starts 0:02.5, 0:13.4, 2:18.6')
    for name, a, b in WINDOWS:
        report(name, rev7, a, b)
    say('\n2. Revision 8 re-keys')
    res = {}
    for name, a, b in WINDOWS:
        res[name] = report(name, cam8, a, b)
    say('\n3. The re-keys in numbers')
    say(f'  R8-C1: start {A1:.2f} m further east (x {float(cam8(0.0)[0][0]):.2f}); extra westward glide {3*A1/T1:.3f} m/s at frame 0, gone by {T1} s;')
    v0 = (float(cam8(0.02)[0][0])-float(cam8(0.0)[0][0]))/0.02
    say(f'         camera x-speed at frame 0 {v0:.3f} m/s (revision 7: {(float(rev7(0.02)[0][0])-float(rev7(0.0)[0][0]))/0.02:.3f}); '
        f'x at 0:01.0 {float(cam8(1.0)[0][0]):.2f} (rev 7 {float(rev7(1.0)[0][0]):.2f}); from {T1} s identical')
    import r7_act1 as RA
    def hero_metrics():
        out = {}
        ys = [RA.hero(t, RA.drop7)[0] for t in np.arange(0.9, 2.15, 0.02)]
        out['drift_read'] = max(abs(np.diff(ys)))/0.02
        ys2 = [RA.hero(t, RA.drop7)[0] for t in np.arange(2.6, 7.3, 0.02)]
        out['drift_after'] = max(abs(np.diff(ys2)))/0.02
        out['centre'] = max(abs(RA.hero(t, RA.drop7)[0]) for t in np.arange(1.0, 7.3, 0.05))
        cl = []
        for t in np.arange(1.0, 3.61, 0.05):
            yc, yb, yband, ypar, em, zc = RA.hero(t, RA.drop7)
            if yb >= ypar: cl.append((yb-yband)/em)
        out['band'] = min(cl)
        return out
    m7 = hero_metrics()
    p_orig = RA.A.pitch
    RA.A.pitch = lambda t: pitch8_c1(t) if t <= 7.3 else p_orig(t)
    m8 = hero_metrics()
    RA.A.pitch = p_orig
    say(f'         C1 pitch-up from {mmss(P1_START)} (was 0:02.50), +25 deg at 0:07.3 as before: peak {25*1.875/(7.3-P1_START):.2f} deg/s (cap 10) (r7_act1.hero):')
    say(f'           the hero line drifts at most {m8["drift_read"]:.0f} px/s while read 0:00.9-0:02.1 (rev 7 {m7["drift_read"]:.0f}; cap 300), '
        f'{m8["drift_after"]:.0f} px/s over 0:02.6-0:07.3 (rev 7 {m8["drift_after"] and m7["drift_after"]:.0f}); its centre within {m8["centre"]:.0f} px '
        f'(rev 7 {m7["centre"]:.0f}; limit 334); lowest glyph over the band {m8["band"]:+.2f} em (rev 7 {m7["band"]:+.2f}; needs +0.40)')
    ys = {t: truck8(t) for t in (12.2, 13.2, 13.7, 14.21, 15.47, 16.71, 16.9, 19.0, 21.8, 23.2, 23.9, 24.86, 25.1, 25.45, 26.92, 27.9, 29.0, 30.0, 31.0, 34.0, 36.21)}
    say('  R8-C3: truck y (m north): ' + ', '.join(f'{mmss(t)} {y:.0f}' for t, y in ys.items()))
    vt = lambda t: (truck8(t+0.005)-truck8(t-0.005))/0.01
    tt = np.arange(12.0, 38.6, 0.01); vv = np.array([vt(x) for x in tt])
    say(f'         speed: 36 m/s from 0:13.2 to 0:16.9 (on the face {36*1280/1104:.0f} px/s at 1,104 m); peak north {vv.max():.0f} m/s at {mmss(tt[vv.argmax()])}; '
        f'turn at {mmss(T_TURN)}; south {-vt(25.1):.1f} m/s at 0:25.1, {-vt(25.45):.1f} at "tenth"; joins revision 7 at {mmss(T_JOIN)} ({-_v7(T_JOIN):.0f} m/s)')
    mono = np.all(np.diff([truck8(x) for x in np.arange(12.0, T_TURN, 0.01)]) >= -1e-6) and np.all(np.diff([truck8(x) for x in np.arange(T_TURN, 38.6, 0.01)]) <= 1e-6)
    say(f'         monotone (north to the turn, then south): {mono}; lateral rate against the face at the peak {vv.max()/1100:.3f}/s (cap 0.5)')
    o, p, _, f = cam8(25.45)
    top = np.degrees(np.arctan2(1400-o[2], o[0]-1850)) - p
    base = np.degrees(np.arctan2(600-o[2], o[0]-1850)) - p
    sty = np.degrees(np.arctan2(675-o[2], o[0]-1850)) - p
    px = lambda a: np.tan(np.radians(a))*f/10.125*540
    say(f'         line 8 at "tenth": pitch {p:+.2f} deg; the wall top {px(top):+.0f} px, base {px(base):+.0f} px, the strip top {px(sty):+.0f} px '
        f'(title-safe +-486); the crowns may rise {486-px(top):.0f} px above the mean top and stay in title-safe')
    import r6_act1 as R6A
    Lrow, length = R6A.layout()
    def kinds(ypath):
        seen, per = set(), []
        for t in np.arange(17.4, 24.29, 0.1):
            yc = ypath(t); hw = R6A.title_safe_half(float(rev7(t)[0][0])-1850.0)
            w = []
            for k in range(-1, 2):
                for a, b, s_, name, kind in Lrow:
                    a2, b2 = a+k*(length+R6A.GAP*R6A.EM_STRIP), b+k*(length+R6A.GAP*R6A.EM_STRIP)
                    if a2 >= yc-hw and b2 <= yc+hw: w.append((name, kind))
            seen.update(n for n, _ in w)
            per.append((sum(1 for _, k in w if k == 'L'), sum(1 for _, k in w if k == 'S')))
        return seen, min(p[0] for p in per), min(p[1] for p in per)
    s7, l7, o7 = kinds(_y7)
    Lrow = [(a+STRIP_SHIFT, b+STRIP_SHIFT, s_, n, k) for a, b, s_, n, k in Lrow]
    s8, l8, o8 = kinds(truck8)
    say(f'         the strip (r6_act1 layout) 0:17.4-0:24.28: kinds wholly in title-safe at some point: revision 7 {len(s7)} of {len(Lrow)}, '
        f'revision 8 (the row {STRIP_SHIFT:.0f} m further north) {len(s8)} (not whole: {", ".join(sorted(set(n for *_, n, _ in Lrow) - s8)) or "none"}); every frame holds at least '
        f'{l8} Latin-script kinds and {o8} other scripts (revision 7: {l7} and {o7})')
    say(f'  R8-C7: yaw 0 -> 19 deg over {mmss(YAW8[0])}-{mmss(YAW8[1])}: peak {19*1.875/(YAW8[1]-YAW8[0]):.2f} deg/s; '
        f'at 1:00.0 {yaw8(60.0):.2f} deg (rate {(yaw8(60.01)-yaw8(59.99))/0.02:.2f} deg/s); at 1:00.82 (line 21 ends) {yaw8(60.82):.2f} deg '
        f'(rev 7 {C6R.yaw_r6(60.82):.2f}); at 1:01.5 {yaw8(61.5):.2f} (rev 7 {C6R.yaw_r6(61.5):.2f})')
    # the plant's screen place at 1:01.5 (rev 7 942 px left at its own yaw): shift by the yaw difference
    for t in (60.82, 61.3, 61.5):
        dy = yaw8(t)-C6R.yaw_r6(t); f7 = rev7(t)[3]
        say(f'         {mmss(t)}: yaw {dy:+.2f} deg ahead of revision 7, the plant {np.tan(np.radians(dy))*f7/18*960:.0f} px further right on screen')
    say(f'  R8-C6: the tilt down 0 -> -11.5 deg over {mmss(C6P8[0])}-{mmss(C6P8[1])} (was 0:53.9-0:58.5): peak {11.5*1.875/(C6P8[1]-C6P8[0]):.2f} deg/s; '
        f'{ease(54.0, *C6P8, 0, -11.5):.2f} deg at 0:54.0 (rev 7 {ease(54.0, 53.9, 58.5, 0, -11.5):.2f}), {ease(55.71, *C6P8, 0, -11.5):.2f} at 0:55.71 (rev 7 {ease(55.71, 53.9, 58.5, 0, -11.5):.2f}); '
        f'the camera 6 m farther out over 0:53.95-0:55.4 (r8_roofs), taken off the retreat')
    pr = lambda t: (pitch8_c9(t+0.005)-pitch8_c9(t-0.005))/0.01
    say(f'  R8-C9: pitch -25 (held to 1:10.0) -> -20 (1:11.8) -> -31.0 (1:17.6, {pr(77.6):.2f} deg/s) -> -42 (1:22.6); at 1:16.0 {pitch8_c9(76.0):.2f} (rev 7 -30.0), '
        f'1:18.3 {pitch8_c9(78.3):.2f}, 1:19.36 {pitch8_c9(79.36):.2f} (rev 7 -30.6), 1:21.3 {pitch8_c9(81.3):.2f}; peak rate '
        f'{max(abs(pr(x)) for x in np.arange(70.05, 82.5, 0.05)):.2f} deg/s (cap 10)')
    dip = lambda h: np.degrees(np.sqrt(2*h/6371000.0))
    for t in (77.6, 78.3, 79.0):
        o, p, _, f = cam8(t)
        a = -dip(o[2]) - p
        say(f'         {mmss(t)}: {o[2]/1000:.1f} km, the limb {np.tan(np.radians(a))*f/10.125*540:+.0f} px from centre (frame edge 540)')
    sp = lambda t: abs(x8_c12(t+0.005)-x8_c12(t-0.005))/0.01
    tin = next(t for t in np.arange(T_B0, T_B3, 0.005) if x8_c12(t) >= XIN)
    tout = next(t for t in np.arange(T_B0, T_B3, 0.005) if x8_c12(t) >= XOUT)
    say(f'  R8-C12: back-out east from {mmss(T_B0)} ({CP.X12_IN:.2f} m; the window\'s inner face {XIN} at {mmss(tin)}, its outer face at {mmss(tout)}); '
        f'speed 1:51.0 {sp(111.0):.2f}, 1:51.5 {sp(111.5):.2f}, 1:52.3 {sp(112.3):.2f}, 1:53.3 {sp(113.3):.2f}, 1:53.7 {sp(113.7):.2f}, '
        f'1:54.5 {sp(114.5):.2f}, 1:55.5 {sp(115.5):.2f}, 1:56.8 {sp(116.8):.2f} m/s; joins revision 7 at 1:56.84 ({_v7_116:.2f} m/s)')
    near = min(abs(sp(x))/0.5 for x in np.arange(113.3, 114.3, 0.01))
    say(f'         through the reveal (sides 0.5 m from the axis): {max(sp(x) for x in np.arange(113.3, 114.3, 0.01)):.2f} m/s at most, '
        f'{max(sp(x) for x in np.arange(113.3, 114.3, 0.01))/0.5:.2f}/s against them (tracking cap 1.4)')
    say(f'  R8-C13/C14: truck north at the vantage {mmss(TV0)}-{mmss(TV2)} (36 m/s by {mmss(TV1)}, {36*1280/1076:.0f} px/s on the face at 1,076 m), '
        f'{E127:.0f} m north at 2:07.0; C14 then y {_y13_127+E127:.0f} -> 2.25 m by 2:14.4')
    yy = np.array([float(_y14(x)) for x in np.arange(0, 7.4, 0.01)]); vy = np.gradient(yy, 0.01)
    say(f'         C14 y: furthest north {yy.max():.0f} m at 2:{7.0+np.argmax(yy)*0.01:05.2f}, lateral speed at most {np.abs(vy).max():.0f} m/s')
    pv = lambda t: abs(push8(t+0.005)-push8(t-0.005))/0.01
    say(f'  R8-C14: the push 11.0 m (2:14.4) -> 9.5 (2:16.26) -> 8.0 (2:18.6) -> {push8(139.66):.2f} (2:19.66) -> 7.40 (2:20.9); '
        f'speed {pv(134.5):.2f} / {pv(137.0):.2f} / {pv(138.6):.2f} / {pv(139.66):.2f} m/s; the truck south over {mmss(TR8[0])}-{mmss(TR8[1])}')
    em = lambda d: 107.0*8.0/d
    say(f'         the message: em {em(9.5):.0f} px at 9.5 m, {em(8.0):.0f} at 8.0 m, {em(push8(139.66)):.0f} at 2:19.66 '
        f'(its line "Meet me by the river" about 9.4 em: {9.4*em(push8(139.66)):.0f} px wide, title-safe 1,728)')
    say(f'         C15 pre-lift rise eased in from 2:18.0 (0.25 m/s by 2:19.0): z {zpre8(138.5):.3f} m at 2:18.5, {zpre8(139.66):.3f} at "turn"')
    part4()
    with open(OUT, 'w') as fh:
        fh.write('\n'.join(LOG)+'\n')


def part4():
    """revision 8.1 (R81-10): the camera the animatic draws, campath.cam_at = the revision 8 re-keys (cam8 here) with the
    editor's seams (SEAMS8), the C9 turn's acceleration (A_TURN_C9) and C14's two re-timings (WARPS81) taken into the plan"""
    say('\n4. Revision 8.1: campath.cam_at (the seams, the C9 turn\'s acceleration and the C14 re-timings in the plan)')
    win = [(a, b, 'seam') for (a, b) in CP.SEAMS8]+[(a, b, 're-timing') for (a, b, _) in CP.WARPS81]+[(70.0, 77.6, 'C9 turn (A_TURN_C9)')]
    say('  windows: '+'; '.join(f'{mmss(a)}-{mmss(b)} {k}' for a, b, k in win))
    worst = (0.0, 0.0)
    worst_ang = (0.0, 0.0)
    for k in range(0, 4362):
        t = k/30
        if any(a-1e-9 <= t <= b+1e-9 for a, b, _ in win):
            continue
        o1, p1, y1, f1 = CP.cam_at(t)
        o0, p0, y0, f0 = cam8(t)
        dp = float(np.linalg.norm(np.asarray(o1)-np.asarray(o0)))
        da = max(abs(p1-p0), abs(y1-y0), abs(f1-f0))
        if dp > worst[0]:
            worst = (dp, t)
        if da > worst_ang[0]:
            worst_ang = (da, t)
    say(f'  outside the windows campath.cam_at equals the revision 8 re-keys: largest position difference {worst[0]:.3f} m '
        f'(at {mmss(worst[1])}), largest angle or focal difference {worst_ang[0]:.3f} (at {mmss(worst_ang[1])})')
    say('  the camera-stop rule on campath.cam_at:')
    allw = list(WINDOWS)+[(f'{k} {mmss(a)}-{mmss(b)}', max(0.0, a-0.3), b+0.3) for a, b, k in win]
    bad = 0
    for name, a, b in allw:
        r = report(name, CP.cam_at, a, b)
        if r[2]:
            bad += 1
    for (a, b, D) in CP.WARPS81:
        sp = [(CP.warp81(t+0.005)-CP.warp81(t-0.005))/0.01 for t in np.arange(a+0.01, b-0.01, 0.01)]
        say(f'  re-timing {mmss(a)}-{mmss(b)} (D {D} s): the camera runs {min(sp):.3f} to {max(sp):.3f} x its revision 8 speed')
    say(f'  windows with a stop: {bad}')

if __name__ == '__main__':
    main()
