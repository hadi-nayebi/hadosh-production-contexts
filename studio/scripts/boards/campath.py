"""The camera at any time of the film, from the shot plan revision 7 §3 (film clock =
the v8 take's WAV clock + 1.600 s).  Returns (position, pitch deg, yaw deg toward
south, focal mm).

Revision 7 (r7_*.py, Appendix D) changes, on top of the revision 6 notes below:
- C1: the camera lags 3.5 % of the hero line's height below it over the 1.6 s after it leaves the window (r7_act1 part 1);
- C3: the rise and tilt back run 0:21.8-0:25.3; the truck back south ends at 0:38.6 (one quintic from 0:24.6);
- C4: begins at 0:34.8 with a 2.2 s ease-in (re-solved, lands 0:43.4), its y the truck's tail plus its own drift;
- C5: r7_rooms' keys; C7-C9: r7_c7_c9 (330 m settle, 24 -> 18 mm and -25 -> -30 deg under the climb);
- C10: r7_c10 from 18 mm, braking from 1.3 m over 1.6 s into a drift that never stops;
- C11: r7_c11 (the lens widening 150 -> 36 mm and the camera backing up its line of sight, the tilt held to
  560 px/s, the rise to 1.50 m above the floor, the glide to 5.5 m, 65 mm and -3 deg at 1:37.6);
- C12-C13: r7_act4 (the crab north, the pitch only to -5.5 deg, the level run under the film, the climb over the sea).

Every segment comes from the plan's own camera models in plan_checks/:
- C1: c1_c2.py (unchanged); C2: c1_c2.py's curve with no yaw and no north drift;
- C3 (revision 6): r6_cams.cam_c3 (side-on, then the truck 950 m north along the coast while it comes
  down to 900 m and tilts to -15 deg, up to 1,000 m with the band of light, and the drift back south);
- C4: r5_c4c6 (governed run to her window); C5 (revision 6): r6_rooms_c11's keys (faster between
  room 2's read and room 3's); C6: r5_c4c6's governed rise, revision 6 holding 45 mm and yaw 0 to 1:00.0;
- C7-C9 (revision 6): r6_c7_c9 (yaw 0 -> 19 deg over 1:00.0-1:04.5, the glide west-south-west, the
  climb topping out at 25 km and handing over at 1:18.3);
- C10 (revision 6): r6_c10 (the 45-degree descent from 25 km, the slow second 1:23.61-1:24.6 held to
  0.45/s at 50 mm, the zoom riding at 0.6 then 0.25 of the descent's rate, 150 mm at 0.53 m);
- C11: r5_c11 with revision 6's start (rise 0.375 -> 1.00 m, 150 -> 65 mm; the tilt held to 700 px/s);
- C12-C13: r5_act4.sim (out of the north east window to line 5's vantage, unchanged);
- C14 (revision 6): r6_c14's descent to 11 m out, centred 2.25 m north, 24 -> 42 mm, yawed 15 deg
  north over 2:07.0-2:10.6 and back by 2:14.4; then the push 11 -> 9.5 -> 8 m with the truck 2.25 m south;
- C15 (revision 6): "river" rises on C1's own curve (r6_act4) and the camera follows by C1's law.
The governed runs are read from camcache.npz (camcache.py).
"""
import math
import os
import sys
import numpy as np

sys.path.insert(0, '/home/claude/q4/wt/studio/scripts/plan_checks')
import c1_c2 as P12                                     # noqa: E402
import r6_cams as C6R                                   # noqa: E402
import r5_c4c6 as Q                                     # noqa: E402
import r6_rooms_c11 as _R6R                             # noqa: E402,F401  (sets C5's revision 6 keys on r5_c4c6)
import r5_c11 as R11                                    # noqa: E402
import r7_rooms as _R7R                                 # noqa: E402,F401  (sets C5's revision 7 keys on r5_c4c6)
import r7_c11 as C11R                                   # noqa: E402
import r7_act4 as A7                                    # noqa: E402
from common import S, dS, ease, log_ease, herm5         # noqa: E402

# revision 7 (R7-18): C1's camera lags 3.5 % of the line's height below it over the 1.6 s after it leaves the window
def _drop7(t, d=0):
    u0, u1, u2 = (t-1.0)/1.6, (t-1.0)/4.0, (t-5.0)/2.3
    if d == 0:
        return 0.035*S(u0)+0.015*S(u1)+0.23*S(u2)
    return 0.035*dS(u0)/1.6+0.015*dS(u1)/4.0+0.23*dS(u2)/2.3


P12.drop = _drop7

FACE = 1850.0
XW_ = 1650.7                                            # the opening block's east face
_C = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'camcache.npz'))
C4, C6, C79, C10, C12, C14 = _C['c4'], _C['c6'], _C['c79'], _C['c10'].copy(), _C['c12'], _C['c14']
Z10T, Z10L = C10[:, 0], np.log(C10[:, 3])


def _smooth_rate(t, y, sigma):
    """make a simulated curve C2-continuous: its rate dy/dt is smoothed with a Gaussian (sigma s) and
    re-integrated, and a linear correction keeps both end values (a governor that switches its nearest
    surface in one step otherwise gives a one-frame speed jump, which §2.5 forbids)"""
    t = np.asarray(t, float); y = np.asarray(y, float)
    tu = np.arange(t[0], t[-1]+1e-9, 1/240)
    yu = np.interp(tu, t, y)
    r = np.gradient(yu, tu)
    k = np.arange(-int(4*sigma*240), int(4*sigma*240)+1)/240
    g = np.exp(-0.5*(k/sigma)**2); g /= g.sum()
    pad = len(k)//2
    rp = np.r_[np.full(pad, r[0]), r, np.full(pad, r[-1])]
    rs = np.convolve(rp, g, mode='valid')
    ys = yu[0]+np.r_[0, np.cumsum((rs[1:]+rs[:-1])/2*np.diff(tu))]
    ys += (yu[-1]-ys[-1])*(tu-tu[0])/(tu[-1]-tu[0])
    return np.interp(t, tu, ys)


# C10's governed run switches its nearest surface as it drops into the break (1:22.4, 1:22.57): smooth
# its log-distance and its riding zoom over 0.2 s so speed and zoom rate stay continuous
_m = (C10[:, 0] > 80.5) & (C10[:, 0] < 84.0)
C10[_m, 1] = np.exp(_smooth_rate(C10[_m, 0], np.log(C10[_m, 1]), 0.2))
_m = (Z10T > 80.5) & (Z10T < 84.0)
Z10L[_m] = _smooth_rate(Z10T[_m], Z10L[_m], 0.2)
_m = (Z10T > 87.6) & (Z10T < 90.0)                       # the zoom eases into 150 mm (no one-frame stop)
Z10L[_m] = _smooth_rate(Z10T[_m], Z10L[_m], 0.2)
# revision 7: C11's braking push along the 45 deg line is C10's own arrival table (r7_c10), not r7_c11's fit of it
_A = C10[C10[:, 0] >= 85.0]
C11R.D45 = lambda t: float(np.interp(t, _A[:, 0], _A[:, 1]))
T11_START = 90.6
ROOM1 = 0.0                                             # her window's centre (y), rooms on a 4.5 m pitch
ROOM_PITCH = 4.5


def qe(t, t0, t1, a, b):
    return ease(min(max(t, t0), t1), t0, t1, a, b)


# ---- C3 (0:13.1-0:34.8), revision 7 (r7_act1 parts 2-3)
UP7 = (21.8, 25.3)                 # the rise 900 -> 1,000 m and the tilt -15 -> 0 deg (was 0:24.3-0:27.6)
TRUCK7 = (16.9, 24.6, 38.6, 950.0)  # the truck north, and back south ending at 0:38.6 (was 0:35.4)
T4 = 34.8                          # C4 begins (was 0:35.4)


def truck_y(t):
    a, m, b, Y = TRUCK7
    if t < a:
        return 0.0
    if t < m:
        return float(ease(t, a, m, 0.0, Y))
    if t < b:
        return float(ease(t, m, b, Y, 0.0))
    return 0.0


def c3(t):
    D0, D1 = C6R.DOWN
    if t < D0:
        z, p = 1000.0, 0.0
    elif t < D1:
        z, p = ease(t, D0, D1, 1000.0, C6R.ZLOW), ease(t, D0, D1, 0.0, C6R.PLOW)
    elif t < UP7[0]:
        z, p = C6R.ZLOW, C6R.PLOW
    elif t < UP7[1]:
        z, p = ease(t, *UP7, C6R.ZLOW, 1000.0), ease(t, *UP7, C6R.PLOW, 0.0)
    else:
        z, p = 1000.0, 0.0
    return np.array([C6R.c3_x(t), truck_y(t), float(z)]), float(p), 0.0, 24.0


# ---- C4 (0:34.8-0:43.4), revision 7
Q.C4_T0, Q.C4_EIN = T4, 2.2
Q.y4 = herm5(0.0, 0.0, 0.0, 1.0, 0.85, 0.0, Q.C4_T1-T4)
X4_OFF = C6R.c3_x(T4)-3000.0       # C4's path starts where the pull-back is at 0:34.8


def c4(t):
    x = float(np.interp(t, C4[:, 0], C4[:, 2]))+X4_OFF
    z = float(np.interp(t, C4[:, 0], C4[:, 3]))
    y = truck_y(t)+float(Q.y4(min(max(t-T4, 0.0), Q.C4_T1-T4)))
    return np.array([x, y, z]), Q.pitch4(t), 0.0, Q.focal4(t)


# ---- C5 (0:43.4-0:52.5) and C6 (0:52.5-1:00.5)
def c5(t):
    return np.array([Q.XC, Q.c5(t), Q.ZW]), 0.0, 0.0, Q.F5


def c6(t):
    z = float(np.interp(t, C6[:, 0], C6[:, 1]))
    return np.array([Q.x6(t), Q.y6(t), z]), Q.pitch6(t), C6R.yaw_r6(t), 45.0


# ---- C7-C9 (1:00.5-1:18.3)
def c79(t):
    r = [float(np.interp(t, C79[:, 0], C79[:, k])) for k in range(1, 7)]
    return np.array(r[:3]), r[3], r[4], r[5]


# ---- C10 (1:18.3-1:30.6): the 45-degree line due west to the title (revision 7)
XT, YT, ZT = -700.0-0.3-0.6, 80.0, 7.75
T10_START = float(C10[0, 0])
T10_END = T11_START


def pitch10(t):
    if t < 79.0:
        return -30.0
    if t < 84.6:
        return float(ease(min(t, 82.6), 79.0, 82.6, -30.0, -42.0))
    return float(ease(t, 84.6, 85.8, -42.0, -45.0))


def c10(t):
    D = title_distance(t)
    pos = np.array([XT+D/2**0.5, YT, ZT+D/2**0.5])
    f = math.exp(float(np.interp(t, Z10T, Z10L)))
    return pos, pitch10(t), 0.0, f


def title_distance(t):
    return math.exp(float(np.interp(t, C10[:, 0], np.log(C10[:, 1]))))


# ---- C11 (1:31.0-1:51.5): in the office
XB = -708.3                                   # the board (west wall)


def c11(t):
    """revision 7 (r7_c11): one continuous move from the title to the board, never stopping; x and z from the title
    (the camera's own line of sight backing up, the rise, the glide), the board drift north from rev 6 (r5_c11.p11)"""
    c = C11R.cam(min(t, 98.4))
    y = 79.0+board_drift8(t)
    return np.array([XT+float(c[0]), y, ZT+float(c[1])]), C11R.pitch(min(t, 98.4)), 0.0, float(C11R.focal(t))


# ---- C12-C13 (1:51.5-2:07.0)
T12_IN, T12_REV, T12_OUT = 111.5, 113.5, 114.5
X12_IN = XB+5.5
_x126 = float(C12[-1, 2]); _v126 = float((C12[-1, 2]-C12[-12, 2])/(C12[-1, 0]-C12[-12, 0]))
T13_END = float(C12[-1, 0])
BRIDGE = _v126*0.5                            # the retreat's last metres, eased out over 2:06.0-2:07.0


T12_R7 = 116.84                                # from here r7_act4's camera (its pull-back distances are r6's)
Z11 = ZT+0.75                                   # 1.50 m above the floor (revision 7)


def c12(t):
    if t < T12_REV:       # backing east inside to the window's inner face, easing -3 -> -4 deg
        x = qe(t, T12_IN, T12_REV, X12_IN, -700.3)
        return np.array([x, 83.0, Z11]), qe(t, T12_IN, T12_REV, -3.0, -4.0), 0.0, 65.0
    if t < T12_OUT:       # through the 0.3 m reveal
        x = qe(t, T12_REV, T12_OUT, -700.3, float(C12[0, 2]))
        return np.array([x, 83.0, Z11]), -4.0, 0.0, 65.0
    if t < T12_R7:
        x = float(np.interp(t, C12[:, 0], C12[:, 2]))
        return np.array([x, 83.0, Z11]), -4.0, 0.0, float(A7.focal(t))
    return A7.cam(min(t, 127.0)), float(A7.pitch(t)), 0.0, float(A7.focal(t))


def window_distance(t):
    """C12-C13: the camera's distance from the north east window's outer face"""
    if t < T12_OUT:
        return 0.0
    p = cam_at(t)[0]
    return float(math.hypot(p[0]+700.0, p[2]-8.65))


# ---- C14 (2:07.0-2:18.6) and C15 (2:18.6-2:25.4), revision 6 (starting where revision 7's C13 ends)
_P13 = A7.cam(127.0)
_y14 = herm5(float(_P13[1]), 0.0, 0.0, 2.25, 0.0, 0.0, 7.4)
T14_PUSH, T14_END = 134.4, 138.6
_p1 = herm5(11.0, -0.3, 0, 9.5, -0.8, 0, 136.26-134.4)
_p2 = herm5(9.5, -0.8, 0, 8.0, 0.0, 0, 138.6-136.26)
TRUCK14 = (135.9, 137.9)          # the truck 2.25 m south that centres her window (line 39)


def pitch14(t):
    if t < 127.6:
        return 0.0
    if t < 130.5:
        return ease(t, 127.6, 130.5, 0, -5)
    return ease(t, 130.5, 133.5, -5, 0)


def yaw14(t):
    """15 deg north over 2:07.0-2:10.6 and back by 2:14.4, so the plant stays out of the descent"""
    if t < 127.0 or t >= 134.4:
        return 0.0
    if t < 130.6:
        return float(ease(t, 127.0, 130.6, 0.0, -15.0))
    return float(ease(t, 130.6, 134.4, -15.0, 0.0))


def push_d(t):
    return float(_p1(t-134.4)) if t < 136.26 else float(_p2(min(t, T14_END)-136.26))


def push_y(t):
    return float(ease(t, TRUCK14[0], TRUCK14[1], 2.25, 0.0))


def c14(t):
    if t < T14_PUSH:
        x = float(np.interp(t, C14[:, 0], C14[:, 2]))+(float(_P13[0])-float(C14[0, 2]))*(1-S(min((t-127.0)/2.0, 1.0)))
        z = float(np.interp(t, C14[:, 0], C14[:, 3]))
        y = float(_y14(min(t-127.0, 7.4)))
        return np.array([x, y, z]), pitch14(t), yaw14(t), log_ease(t, 128.5, 133.5, 24, 42)
    return np.array([XW_+push_d(t), push_y(t), 22.0]), 0.0, 0.0, 42.0


LIFT = 139.66                     # "river" lifts on "turn"
LAW = 45.0
_T300 = LIFT-1.0+P12.T300
_REST = herm5(300.0, float(P12.h(P12.T300, 1)), 0.0, 430.0, 0.0, 0.0, 145.4-_T300)


def river_word_h81(t):
    """revision 6 (R6-18): "river" rises on C1's own curve (at rest 22 m on "turn", 40 m two seconds
    later, 300 m at 2:24.22), then one ease to rest at 430 m at 2:25.4 (r6_act4). Superseded by revision 8.2"""
    if t < LIFT:
        return 22.0
    if t <= _T300:
        return float(P12.h(t-LIFT+1.0))
    return float(_REST(min(t, 145.4)-_T300))


# Shot plan revision 8.2 (R82-5, V6-06): C15 is one eased rise. On revision 8.1's camera, on "turn" the camera dropped
# 1.4 m below the word (C1's law easing in over 0.6 s) while the word had not yet risen, then rose with the word on C1's
# curve: a move down, a near-stop (13-26 px/s, 2:21.1-2:22.1) and a rise again, with the facade and her roof sweeping the
# frame's foot at 900-1,800 px/s. Now the camera never moves down: its height carries on from the push's 0.25 m/s and
# rises on one curve of log-height, G(u) = g0 T (u - u^2/2) + A F(u), u = (t - LIFT)/T, F' = u^a (1 - u)^b normalised
# (the rate grows smoothly from the pre-lift rise, slow while the facade and her roof fill the frame's foot, then
# keeps growing as the roofs fall away, easing at the last frame), and "river" leads it: it lifts from 22 m and reaches
# C1's place (the camera 0.0507 of its height below it, 8/22 of it east) over its first 0.8 s, so on screen it rises
# from the line to its place above the frame centre. a, b and the end height from plan_checks/r82_c15.py.
C15_A, C15_B, C15_ZEND = 2.4, 0.5, 260.0
_T15 = 145.4-LIFT
_u15 = np.linspace(0.0, 1.0, 4001)
_F15 = np.zeros_like(_u15)


def c15_shape(a=None, b=None):
    global C15_A, C15_B
    C15_A = C15_A if a is None else a
    C15_B = C15_B if b is None else b
    f = _u15**C15_A*(1.0-_u15)**C15_B
    F = np.concatenate([[0.0], np.cumsum(0.5*(f[1:]+f[:-1])*np.diff(_u15))])
    _F15[:] = F/F[-1]


c15_shape()


def c15_z82(t):
    """revision 8.2 (R82-5): the camera's height in C15 (from LIFT)"""
    z0 = zpre8(LIFT)
    g0 = 0.25/z0
    u = min(max((t-LIFT)/_T15, 0.0), 1.0)
    A = math.log(C15_ZEND/z0)-g0*_T15*0.5
    return float(z0*math.exp(g0*_T15*(u-0.5*u*u)+A*float(np.interp(u, _u15, _F15))))


C15_BACK = (0.5, 139.8, 141.5, 142.5, 143.9)     # (extra share, out from, out by, back from, back by)


def c15_back(t):
    """revision 8.2 (R82-5): the camera passes her facade's top and roof farther out (to 1 + C15_BACK[0] times C1's
    distance east of the word), then makes the distance up with a push while it rises (§2.5's roof-crossing rule)"""
    k, a, b, c, d = C15_BACK
    if t <= a or t >= d:
        return 1.0
    if t < b:
        return 1.0+k*S((t-a)/(b-a))
    if t < c:
        return 1.0+k
    return 1.0+k*(1.0-S((t-c)/(d-c)))


def river_word_h(t):
    """revision 8.2 (R82-5): "river" at rest 22 m on "turn"; it leads the camera to C1's place over 0.8 s, then rides
    0.0507 of its height above it (the camera's c15_z82)"""
    if t < LIFT:
        return 22.0
    hz = c15_z82(t)/(1.0-0.0507)
    return float(22.0+(hz-22.0)*S(min((t-LIFT)/0.8, 1.0)))


def c15(t):
    z_pre = 22.0+0.25*(min(t, LIFT)-T14_END)
    f = log_ease(t, LIFT, LIFT+1.6, 42.0, 35.0) if t > LIFT else 42.0
    if t < LIFT:
        return np.array([XW_+8.0, 0.0, z_pre]), 0.0, 0.0, f
    h = river_word_h(t)
    s = S(min((t-LIFT)/0.6, 1.0))
    # C1's law: the camera keeps 8/22 h east of the word and 0.0507 h below it (the word ~260 px above
    # centre at 35 mm), the drop easing in over the word's first 0.6 s of rise
    z = h*(1-0.0507*s)+(z_pre-22.0)*(1-s)
    return np.array([XW_+8/22*h, 0.0, z]), 0.0, 0.0, float(f)


def cam_at7(t):
    """revision 7's camera (with revision 8's board drift, board_drift8, inside C11); revision 8 re-keys it in cam_at"""
    if t < 13.1:
        return np.array([P12.camx(t), 0.0, P12.camz(t)]), P12.pitch(t), 0.0, P12.fcl(t)
    if t < T4:
        return c3(t)
    if t < 43.4:
        return c4(t)
    if t < 52.5:
        return c5(t)
    if t < 60.5:
        return c6(t)
    if t < T10_START:
        return c79(t)
    if t < T10_END:
        return c10(t)
    if t < T12_IN:
        return c11(t)
    if t < 127.0:
        return c12(t)
    if t < T14_END:
        return c14(t)
    return c15(t)


SEGS = (('C1', 9.0), ('C2', 13.1), ('C3', 34.8), ('C4', 43.4), ('C5', 52.5), ('C6', 60.5), ('C7', 64.6),
        ('C8', 74.1), ('C9', 78.3), ('C10', 91.0), ('C11', 111.5), ('C12', 120.4), ('C13', 127.0),
        ('C14', 138.6), ('C15', 999.0))


def segment(t):
    for name, t1 in SEGS:
        if t < t1:
            return name
    return 'C15'


# ======================================================================== revision 8 (shot plan R8-1..R8-6, R8-13,
# R8-14, R8-18; plan_checks r8_camstop.py, r8_c8_c10.py, r8_roofs.py, r8_board.py, Appendix E). The re-keys below are
# copied from those check scripts as they stand and laid over revision 7's camera (cam_at7), so the boards and the
# animatic draw exactly the camera the plan measured.

# R8-14: the board drift north, re-keyed (r8_board.K: time, metres from the south wall, m/s)
_BK = [(96.4, 1.00, 0.0), (97.0, 1.01, 0.03), (98.1, 1.10, 0.08), (100.6, 1.40, 0.15), (102.4, 1.66, 0.22), (103.6, 2.15, 0.55),
       (105.0, 2.95, 0.55), (106.1, 3.45, 0.30), (109.0, 3.80, 0.10), (110.4, 3.93, 0.08), (111.5, 4.00, 0.0)]
_BS = [herm5(_BK[i][1], _BK[i][2], 0.0, _BK[i+1][1], _BK[i+1][2], 0.0, _BK[i+1][0]-_BK[i][0]) for i in range(len(_BK)-1)]


def board_drift8(t, d=0):
    if t < _BK[0][0]:
        return 1.0 if d == 0 else 0.0
    i = min(max([j for j in range(len(_BK)-1) if _BK[j][0] <= t] or [0]), len(_BS)-1)
    return float(_BS[i](min(t, _BK[-1][0])-_BK[i][0], d))


# R8-6 C1: the push already moving at frame 0; the pitch-up from 0:02.0
A1_8, T1_8, P1_START8 = 0.30, 1.6, 2.0


def _c1_8(t):
    o, p, y, f = cam_at7(t)
    o = np.array(o, float)
    if t < T1_8:
        o[0] += A1_8*(1-t/T1_8)**3
    if P1_START8 <= t <= 7.3:
        p = float(ease(t, P1_START8, 7.3, 0.0, 25.0))
    elif t < P1_START8:
        p = 0.0
    return o, p, y, f


# R8-4 / R8-5 C2-C3: the truck north from 0:12.2 through line 5, turning at 1,050 m at 0:23.9, joining rev 7 at 0:30.0
Y_TURN8, T_TURN8, V5_8 = 1050.0, 23.9, 36.0
STRIP_SHIFT8 = 170.0
TA0_8, TA1_8 = 12.2, 13.2


def _vramp8(t):
    return V5_8*S((t-TA0_8)/(TA1_8-TA0_8))


_tt8 = np.linspace(TA0_8, TA1_8, 401)
_yA1_8 = float(np.trapezoid([_vramp8(x) for x in _tt8], _tt8))
_Y169_8 = _yA1_8+V5_8*(16.9-TA1_8)
A_TURN8 = -24.0
_north8 = herm5(_Y169_8, V5_8, 0.0, Y_TURN8, 0.0, A_TURN8, T_TURN8-16.9)


def _v7y(t, h=1e-3):
    return (truck_y(t+h)-truck_y(t-h))/(2*h)


def _a7y(t, h=1e-2):
    return (truck_y(t+h)-2*truck_y(t)+truck_y(t-h))/(h*h)


T_JOIN8 = 30.0
_south8 = herm5(Y_TURN8, 0.0, A_TURN8, truck_y(T_JOIN8), _v7y(T_JOIN8), _a7y(T_JOIN8), T_JOIN8-T_TURN8)


def truck8(t):
    if t < TA0_8:
        return 0.0
    if t < TA1_8:
        tt = np.linspace(TA0_8, t, 101)
        return float(np.trapezoid([_vramp8(x) for x in tt], tt))
    if t < 16.9:
        return _yA1_8+V5_8*(t-TA1_8)
    if t < T_TURN8:
        return float(_north8(t-16.9))
    if t < T_JOIN8:
        return float(_south8(t-T_TURN8))
    return float(truck_y(t))


PITCH_END8 = 0.6


def _c3_8(t):
    o, p, y, f = cam_at7(t)
    o = np.array(o, float)
    if 12.0 <= t < 38.6:
        o[1] += truck8(t)-truck_y(t)
    if UP7[0] <= t < 34.8:
        p = p+PITCH_END8*S((t-UP7[0])/(UP7[1]-UP7[0]))
    return o, p, y, f


# R8-6 C7: the yaw toward the plant from 0:59.7
YAW8 = (59.7, 64.5, 19.0)


def yaw8(t):
    a, b, Y = YAW8
    if t < a:
        return 0.0
    if t < b:
        return float(ease(t, a, b, 0.0, Y))
    if t < 66.6:
        return Y
    return float(C6R.yaw_r6(t)) if t < 71.2 else 0.0


def _c7_8(t):
    o, p, y, f = cam_at7(t)
    if 59.0 <= t < 66.6:
        y = yaw8(t)
    return o, p, y, f


# R8-13 / R8-6 C8-C10: one pitch curve from the break to the 2017 window; the second widening sooner (r8_c8_c10)
# animatic v5 (G8 on v5: a stop at 1:13.2-1:13.4, 8.8 px/s): the turn at 1:11.8 now carries -4 deg/s^2, so the pitch
# down builds sooner and the far lights' motion reverses (down with the zoom and the climb, up with the pitch) in one
# drawing instead of three; the keys (-25, -20 at 1:11.8, -31 at 1:17.6) are kept. On a test render G8's slowest
# step there rose from 8 to 26 px/s.
A_TURN_C9 = -4.0
_pa8 = herm5(-25.0, 0.0, 0.0, -20.0, 0.0, A_TURN_C9, 71.8-70.0)
_pb8 = herm5(-20.0, 0.0, A_TURN_C9, -31.0, -0.9, 0.0, 77.6-71.8)
_pc8 = herm5(-31.0, -0.9, 0.0, -42.0, 0.0, 0.0, 82.6-77.6)


def pitch8_c9(t):
    if t < 70.0:
        return None
    if t < 71.8:
        return float(_pa8(t-70.0))
    if t < 77.6:
        return float(_pb8(t-71.8))
    if t < 82.6:
        return float(_pc8(t-77.6))
    return None


def focal8_c9(t):
    if 71.6 <= t < 73.3:
        return float(log_ease(t, 71.6, 73.3, 24.0, 18.0))
    if 73.3 <= t < 80.2:
        return 18.0
    return None


def _c9_8(t):
    o, p, y, f = cam_at7(t)
    q = pitch8_c9(t); g = focal8_c9(t)
    return o, (p if q is None else q), y, (f if g is None else g)


# R8-2 C11-C12: the back-out from the board, one continuous move
XIN8, XOUT8 = -700.3, -700.0
T_B0, T_B1, T_B2, T_B3 = 110.6, 113.3, 114.3, 116.84
_x7_116 = float(cam_at7(T_B3)[0][0])
_v7_116 = (float(cam_at7(T_B3+0.02)[0][0])-float(cam_at7(T_B3-0.02)[0][0]))/0.04
_a7_116 = (float(cam_at7(T_B3+0.05)[0][0])-2*_x7_116+float(cam_at7(T_B3-0.05)[0][0]))/0.0025
_b1_8 = herm5(X12_IN, 0.0, 0.30, XIN8-0.10, 0.50, 0.0, T_B1-T_B0)
_b2_8 = herm5(XIN8-0.10, 0.50, 0.0, XOUT8+0.10, 0.50, 0.0, T_B2-T_B1)
_b3_8 = herm5(XOUT8+0.10, 0.50, 0.0, _x7_116, _v7_116, _a7_116, T_B3-T_B2)


def x8_c12(t):
    if t < T_B0:
        return None
    if t < T_B1:
        return float(_b1_8(t-T_B0))
    if t < T_B2:
        return float(_b2_8(t-T_B1))
    if t < T_B3:
        return float(_b3_8(t-T_B2))
    return None


def _c12_8(t):
    o, p, y, f = cam_at7(t)
    o = np.array(o, float)
    x = x8_c12(t)
    if x is not None:
        o[0] = x
        p = float(ease(min(t, 114.3), T_B0, 114.3, -3.0, -4.0)) if t < 114.5 else p
        f = 65.0 if t < 114.5 else f
    return o, p, y, f


# R8-6 C13-C14: a truck north at the vantage through the swell, turned south by C14's descent
TV0_8, TV1_8, TV2_8 = 125.0, 125.8, 127.0


def _vv8(t):
    return V5_8*S((t-TV0_8)/(TV1_8-TV0_8))


def e13_8(t):
    if t < TV0_8:
        return 0.0
    tt = np.linspace(TV0_8, min(t, TV2_8), 121)
    return float(np.trapezoid([_vv8(x) for x in tt], tt))


_E127 = e13_8(TV2_8)
_y13_127 = float(cam_at7(127.0)[0][1])
_y14_8 = herm5(_y13_127+_E127, V5_8, 0.0, 2.25, 0.0, 0.0, 134.4-127.0)


def _c14a_8(t):
    o, p, y, f = cam_at7(t)
    o = np.array(o, float)
    if TV0_8 <= t < 127.0:
        o[1] += e13_8(t)
    elif 127.0 <= t < 134.4:
        o[1] = float(_y14_8(t-127.0))
    return o, p, y, f


# R8-3 C14-C15: the push never stops; the truck south rides inside it; C15's pre-lift rise eased in
_q1_8 = herm5(11.0, -0.45, 0.0, 9.5, -0.75, 0.0, 136.26-134.4)
_q2_8 = herm5(9.5, -0.75, 0.0, 8.0, -0.55, 0.0, 138.6-136.26)
_q3_8 = herm5(8.0, -0.55, 0.0, 7.55, -0.30, 0.0, 139.66-138.6)
_q4_8 = herm5(7.55, -0.30, 0.0, 7.40, 0.0, 0.0, 140.9-139.66)


def push8(t):
    if t < 136.26:
        return float(_q1_8(t-134.4))
    if t < 138.6:
        return float(_q2_8(t-136.26))
    if t < 139.66:
        return float(_q3_8(t-138.6))
    return float(_q4_8(min(t, 140.9)-139.66))


TR8 = (135.6, 138.4)
_tz = np.linspace(138, 139, 51)
_ZPRE139 = 22.0+float(np.trapezoid(0.25*S((_tz-138.0)/1.0), _tz))


def zpre8(t):
    if t < 138.0:
        return 22.0
    if t < 139.0:
        tt = np.linspace(138.0, t, 51)
        return 22.0+float(np.trapezoid(0.25*S((tt-138.0)/1.0), tt))
    return _ZPRE139+0.25*(t-139.0)


def push_y8(t):
    return float(ease(t, TR8[0], TR8[1], 2.25, 0.0))


def _c14b_8(t):
    if t < 134.4:
        return _c14a_8(t)
    if t < LIFT:
        return np.array([XW_+push8(t), push_y8(t), zpre8(t)]), 0.0, 0.0, 42.0
    o, p, y, f = cam_at7(t)
    o = np.array(o, float)
    h = river_word_h(t)
    # revision 8.2 (R82-5): the camera's height is its own one curve (c15_z82), never moving down; its distance east of
    # the word eases from the push to C1's 8/22 h over the word's first 0.8 s
    s = S(min((t-LIFT)/0.8, 1.0))
    o[2] = c15_z82(t)
    # (the widening 42 -> 35 mm rides the whole rise, 2:19.66-2:25.4, instead of its first 1.6 s, where it ended while the
    # rise was still slow and left the picture nearly still: §2.5's focal rule, at most the camera's own rate)
    f = float(log_ease(t, LIFT, 145.4, 42.0, 35.0))
    o[0] = XW_+push8(t)*(1-s)+(8/22*h)*s*c15_back(t)
    return o, p, y, f


# R8-18: the roof crossings slowed by clearance (r8_roofs.R8: bump keys and metres east)
ROOF8 = [((39.9, 41.0, 41.7, 43.4), 10.0), ((52.95, 53.95, 55.4, 59.8), 6.0), ((131.6, 132.9, 133.4, 134.6), 5.0)]


def _bump8(t, a, b, c, d, D):
    if t < a or t > d:
        return 0.0
    if t < b:
        return D*S((t-a)/(b-a))
    if t < c:
        return D
    return D*(1-S((t-c)/(d-c)))


def roof_bump8(t):
    for keys, D in ROOF8:
        if keys[0] <= t <= keys[3]:
            return _bump8(t, *keys, D)
    return 0.0


C6P8 = (53.4, 58.5)


def _c6_8(t):
    o, p, y, f = cam_at7(t)
    return o, (float(ease(t, C6P8[0], C6P8[1], 0.0, -11.5)) if t < C6P8[1] else p), y, f


def _cam8(t):
    if 52.5 <= t < 59.0:
        return _c6_8(t)
    if t < 9.0:
        return _c1_8(t)
    if t < 43.4:
        return _c3_8(t)
    if 59.0 <= t < 66.6:
        return _c7_8(t)
    if 70.0 <= t < 82.6:
        return _c9_8(t)
    if 110.6 <= t < 116.84:
        return _c12_8(t)
    if 125.0 <= t < 145.4:
        return _c14b_8(t)
    return cam_at7(t)


def _cam_raw8(t):
    o, p, y, f = _cam8(t)
    b = roof_bump8(t)
    if b:
        o = np.array(o, float); o[0] += b
    return np.array(o, float), float(p), float(y), float(f)


# Animatic v5 (editor): the seams. A scan of revision 8's camera at 30 fps found places where one segment hands over to
# the next with a jump in position or angle, or a step in velocity: the pitch steps 0.6 deg at 0:34.8 (C3 -> C4: the
# tilt's new 0.6 deg end was not carried into C4), x steps 1.37 m at 0:43.4 (C4's table ends short of C5's distance),
# x and z halt from 870 m/s at 1:18.3 (C9 -> C10) with a 140 m step in y (bridged over 1:18.0-1:18.6, where x turns
# west and the bridge stays one descent), z steps 9.4 m at 2:00.4 (C12 -> C13),
# x's speed steps at 2:03.0, 2:03.9 and 2:05.5 (C13's table: 1,190 -> 850, 1,350 -> 560 and 770 -> 28 m/s in one or two
# frames), z's at 2:10.4-2:10.5, and the zoom starts at 15 mm/s in one frame at 1:25.0. Each is bridged by one
# quintic Hermite per channel (position, pitch, yaw, focal) between the camera just outside the window, matching
# position, velocity and acceleration at both ends, so the camera is unchanged outside the windows and C2-continuous
# through them. No window holds a board's time, so every board keeps its camera.
SEAMS8 = ((34.50, 35.10), (42.40, 43.80), (78.00, 78.60), (84.95, 85.50), (120.10, 120.70), (122.96, 123.29),
          (123.62, 124.30), (125.22, 125.90), (130.20, 130.80))
_SEAM_FN = {}


def _vec8(t):
    o, p, y, f = _cam_raw8(t)
    return np.array([o[0], o[1], o[2], p, y, f], float)


def _seam_fn(a, b):
    if (a, b) not in _SEAM_FN:
        h = 1/60.0
        A0, A1, A2 = _vec8(a), _vec8(a-h), _vec8(a-2*h)          # one-sided differences, away from the seam
        B0, B1, B2 = _vec8(b), _vec8(b+h), _vec8(b+2*h)
        va, aa = (A0-A1)/h, (A0-2*A1+A2)/(h*h)
        vb, ab = (B1-B0)/h, (B2-2*B1+B0)/(h*h)
        _SEAM_FN[(a, b)] = [herm5(A0[k], va[k], aa[k], B0[k], vb[k], ab[k], b-a) for k in range(6)]
    return _SEAM_FN[(a, b)]


# Shot plan revision 8.1 (R81-8, V5-18, V5-17): three local re-timings of the camera on its own path. Each replaces t by
# tau(t) = t - D B(u), u = (t - a)/(b - a), B(u) = 64 u^3 (1 - u)^3 (zero with its first and second derivatives at both
# ends, so the camera is unchanged outside the window and C2-continuous at its ends); the camera runs up to
# 3.43 D/(b - a) slower in the window's first part (at u = 0.28) and as much faster in its second (u = 0.72), along the
# same path. C14's descent over the rain and roofs (2:10.6-2:13.2, D 0.12 s: -16 % at 2:11.33, where G2 measured
# 60-62 % of pixels changing per drawing, +16 % at 2:12.47, where it measured 44-50 %; on the drawings the worst step
# fell from 58.7 to 57.0 %; D 0.22 s moved the worst step later and raised it to 59.0 %, because the rain's beads
# slide down their threads every drawing whatever the camera does); C14's parapet crossing
# (2:13.2-2:15.0, D 0.06 s: -11 % at 2:13.70, so the parapet takes 0.75 s or more to cross; +11 % at 2:14.50, in the
# slow push into the rooms). No window holds a must-read text. (C4's push into the strip stack was tried the same way,
# D 0.12 s, -16 % at 0:35.93: the share fell only from 61.4 to 60.4 %, because the frame is full of text moving more
# than a stroke's width per drawing, so G2's share there counts the textured area, not the speed; revision 8.1
# amends G2 for it instead, §2.6.)
WARPS81 = ((130.6, 133.2, 0.12), (133.2, 135.0, 0.06))


def warp81(t):
    for (a, b, D) in WARPS81:
        if a < t < b:
            u = (t-a)/(b-a)
            return t-D*64.0*u**3*(1-u)**3
    return t


def cam_at(t):
    """the camera at film time t, shot plan revision 8.1 (the animatic v5 seams bridged, the revision 8.1 re-timings)"""
    t = warp81(t)
    for (a, b) in SEAMS8:
        if a < t < b:
            v = [float(fn(t-a)) for fn in _seam_fn(a, b)]
            return np.array(v[:3], float), v[3], v[4], v[5]
    return _cam_raw8(t)


if __name__ == '__main__':
    for t in (1.0, 8.4, 15.8, 21.0, 25.45, 34.0, 41.3, 45.25, 58.7, 64.1, 77.6, 83.61, 84.6, 91.0, 95.4, 110.4, 113.0,
              114.0, 116.84, 123.0, 126.8, 127.5, 134.4, 137.11, 138.6, 139.66, 143.0):
        p, pi, ya, f = cam_at(t)
        print(f'{t:7.2f} {segment(t):4s} pos ({p[0]:9.2f}, {p[1]:7.2f}, {p[2]:9.2f}) pitch {pi:6.1f} yaw {ya:4.1f} f {f:5.1f}')
    prev = None; worst = []
    for k in range(0, 4362):
        t = k/30; p = cam_at(t)[0]
        if prev is not None:
            worst.append((np.linalg.norm(p-prev)/max(p[2], 1.0), t))
        prev = p
    worst.sort(reverse=True)
    print('largest per-frame moves (relative to height):', [(round(a, 3), round(b, 2)) for a, b in worst[:8]])
