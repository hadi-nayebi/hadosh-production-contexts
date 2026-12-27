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
    y = 79.0+(R11.p11(t) if t >= R11.T11[0] else R11.X11[0])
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


def river_word_h(t):
    """revision 6 (R6-18): "river" rises on C1's own curve (at rest 22 m on "turn", 40 m two seconds
    later, 300 m at 2:24.22), then one ease to rest at 430 m at 2:25.4 (r6_act4)"""
    if t < LIFT:
        return 22.0
    if t <= _T300:
        return float(P12.h(t-LIFT+1.0))
    return float(_REST(min(t, 145.4)-_T300))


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


def cam_at(t):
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
