"""The camera at any time of the film, from the shot plan revision 5 §3 (film clock =
the v8 take's WAV clock + 1.600 s).  Returns (position, pitch deg, yaw deg toward
south, focal mm).

Every segment comes from the plan's own camera models in plan_checks/:
- C1: c1_c2.py (unchanged); C2: c1_c2.py's curve with no yaw and no north drift (R5-1);
- C3: r5_act1.d3 (one steady pull-back, 1,100 -> 1,150 m, 2.24 m/s);
- C4, C5, C6: r5_c4c6 (C4 governed run to her window; C5's keyed truck; C6's governed
  rise; the yaw toward the power station from 0:58.7);
- C7-C9: r5_c7_c9.cam / pitch / yaw / focal;
- C10: r5_c10.run (the 45-degree descent from 1:19.2 and its riding zoom);
- C11: r5_c11 (settle, rise, the tilt held to 700 px/s, glide, the drift north);
- C12-C13: r5_act4.sim (out of the north east window to line 5's vantage);
- C14: r5_act4's governed descent from the vantage, then the push 15 -> 13.2 -> 8 m;
- C15: the crane with "river" (revision 4's move, word law / 45).
The governed runs are read from camcache.npz (camcache.py).
"""
import math
import os
import sys
import numpy as np

sys.path.insert(0, '/home/claude/q4/wt/studio/scripts/plan_checks')
import c1_c2 as P12                                     # noqa: E402
import r5_act1 as A1                                    # noqa: E402
import r5_c4c6 as Q                                     # noqa: E402
import r5_c11 as R11                                    # noqa: E402
from common import S, ease, log_ease, herm5             # noqa: E402

FACE = 1850.0
XW_ = 1650.7                                            # the opening block's east face
_C = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'camcache.npz'))
C4, C6, C79, C10, C12, C14 = _C['c4'], _C['c6'], _C['c79'], _C['c10'], _C['c12'], _C['c14']
Z10T, Z10L = _C['z10t'], _C['z10l']
ROOM1 = 0.0                                             # her window's centre (y), rooms on a 4.5 m pitch
ROOM_PITCH = 4.5
TILT = R11.simulate()


def qe(t, t0, t1, a, b):
    return ease(min(max(t, t0), t1), t0, t1, a, b)


# ---- C4 (0:35.4-0:43.4)
def c4(t):
    x = float(np.interp(t, C4[:, 0], C4[:, 2]))
    z = float(np.interp(t, C4[:, 0], C4[:, 3]))
    y = float(Q.y4(min(max(t-Q.C4_T0, 0.0), Q.C4_T1-Q.C4_T0)))
    return np.array([x, y, z]), Q.pitch4(t), 0.0, Q.focal4(t)


# ---- C5 (0:43.4-0:52.5) and C6 (0:52.5-1:00.5)
def c5(t):
    return np.array([Q.XC, Q.c5(t), Q.ZW]), 0.0, 0.0, Q.F5


def c6(t):
    z = float(np.interp(t, C6[:, 0], C6[:, 1]))
    return np.array([Q.x6(t), Q.y6(t), z]), Q.pitch6(t), Q.yaw_at(t), Q.focal6(t)


# ---- C7-C9 (1:00.5-1:19.2)
def c79(t):
    r = [float(np.interp(t, C79[:, 0], C79[:, k])) for k in range(1, 7)]
    return np.array(r[:3]), r[3], r[4], r[5]


# ---- C10 (1:19.2-1:31.0): the 45-degree line due west to the title
XT, YT, ZT = -700.0-0.3-0.6, 80.0, 7.75
T10_END = float(C10[-1, 0])


def c10(t):
    D = title_distance(t)
    pos = np.array([XT+D/2**0.5, YT, ZT+D/2**0.5])
    pitch = -25-20*S(min(max((t-79.7)/4.0, 0), 1))
    f = 24*math.exp(float(np.interp(t, Z10T, Z10L)))
    return pos, pitch, 0.0, f


def title_distance(t):
    if t < T10_END:
        return math.exp(float(np.interp(t, C10[:, 0], np.log(C10[:, 1]))))
    return 0.48-0.005*(min(t, R11.T_READ_END)-T10_END)


# ---- C11 (1:31.0-1:51.5): in the office
XB = -708.3                                   # the board (west wall)


def c11(t):
    if t < R11.T_READ_END:
        D = title_distance(t)
        return np.array([XT+D/2**0.5, YT, ZT+D/2**0.5]), -45.0, 0.0, 135.0
    pitch = float(np.interp(t, TILT[:, 0], TILT[:, 1])) if t < TILT[-1, 0] else float(TILT[-1, 1])
    y = 79.0+(R11.p11(t) if t >= R11.T11[0] else R11.X11[0])
    return np.array([XB+R11.dboard(t), y, R11.zcam(t)]), pitch, 0.0, R11.focal(t)


# ---- C12-C13 (1:51.5-2:07.0)
T12_IN, T12_REV, T12_OUT = 111.5, 113.5, 114.5
X12_IN = XB+5.5
_x126 = float(C12[-1, 2]); _v126 = float((C12[-1, 2]-C12[-12, 2])/(C12[-1, 0]-C12[-12, 0]))
T13_END = float(C12[-1, 0])
BRIDGE = _v126*0.5                            # the retreat's last metres, eased out over 2:06.0-2:07.0


def c12(t):
    if t < T12_REV:       # backing east inside to the window's inner face
        x = qe(t, T12_IN, T12_REV, X12_IN, -700.3)
        return np.array([x, 83.0, 8.75]), -4.0, 0.0, 65.0
    if t < T12_OUT:       # through the 0.3 m reveal
        x = qe(t, T12_REV, T12_OUT, -700.3, float(C12[0, 2]))
        z = qe(t, T12_REV, T12_OUT, 8.75, float(C12[0, 3]))
        return np.array([x, 83.0, z]), -4.0, 0.0, 65.0
    if t < T13_END:
        r = C12
        x = float(np.interp(t, r[:, 0], r[:, 2])); z = float(np.interp(t, r[:, 0], r[:, 3]))
        return np.array([x, 83.0, z]), float(np.interp(t, r[:, 0], r[:, 4])), 0.0, float(np.interp(t, r[:, 0], r[:, 5]))
    u = min(t-T13_END, 1.0)
    return np.array([_x126+_v126*(u-u*u/2), 83.0, 1000.0]), 0.0, 0.0, 24.0


def window_distance(t):
    """C12-C13: the camera's distance from the north east window's outer face"""
    if t < T12_OUT:
        return 0.0
    p = cam_at(t)[0]
    return float(math.hypot(p[0]+700.0, p[2]-8.65))


# ---- C14 (2:07.0-2:18.6) and C15 (2:18.6-2:25.4)
_y14 = herm5(83.0, 0.0, 0.0, 0.0, 0.0, 0.0, 7.4)
_p1 = herm5(15.0, -0.5, 0, 13.2, -1.2, 0, 136.26-134.4)
_p2 = herm5(13.2, -1.2, 0, 8.0, 0.0, 0, 138.6-136.26)
T14_PUSH, T14_END = 134.4, 138.6


def pitch14(t):
    if t < 127.6:
        return 0.0
    if t < 130.5:
        return ease(t, 127.6, 130.5, 0, -5)
    return ease(t, 130.5, 133.5, -5, 0)


def push_d(t):
    return float(_p1(t-134.4)) if t < 136.26 else float(_p2(min(t, T14_END)-136.26))


def c14(t):
    if t < T14_PUSH:
        x = float(np.interp(t, C14[:, 0], C14[:, 2]))+(_x126+BRIDGE-3000.0)*(1-S(min((t-127.0)/2.0, 1.0)))
        z = float(np.interp(t, C14[:, 0], C14[:, 3]))
        y = float(_y14(min(t-127.0, 7.4)))
        return np.array([x, y, z]), pitch14(t), 0.0, log_ease(t, 128.5, 133.5, 24, 35)
    return np.array([XW_+push_d(t), 0.0, 22.0]), 0.0, 0.0, 35.0


LIFT = 139.66                     # "river" lifts on "turn"
LAW = 45.0


def river_word_h(t):
    if t < LIFT:
        return 22.0
    if t < LIFT+3.0:
        return 22.0*math.exp(math.log(300/22)*(t-LIFT)/3.0)
    return 300.0*math.exp(0.15*(1-math.exp(-(t-LIFT-3.0))))


def c15(t):
    z_pre = 22.0+0.25*(min(t, LIFT)-T14_END)
    if t < LIFT:
        return np.array([XW_+8.0, 0.0, z_pre]), 0.0, 0.0, 35.0
    h = river_word_h(t)
    s = S(min((t-LIFT)/0.6, 1.0))
    # the camera keeps 8/22 h east of the word and 0.0507 h below it (the word ~260 px above
    # centre at 35 mm), the drop easing in over the word's first 0.6 s of rise
    z = h*(1-0.0507*s)+(z_pre-22.0)*(1-s)
    return np.array([XW_+8/22*h, 0.0, z]), 0.0, 0.0, 35.0


def cam_at(t):
    if t < 13.1:
        return np.array([P12.camx(t), 0.0, P12.camz(t)]), P12.pitch(t), 0.0, P12.fcl(t)
    if t < 35.4:
        return np.array([FACE+A1.d3(t), 0.0, 1000.0]), 0.0, 0.0, 24.0
    if t < 43.4:
        return c4(t)
    if t < 52.5:
        return c5(t)
    if t < 60.5:
        return c6(t)
    if t < 79.2:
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


SEGS = (('C1', 9.0), ('C2', 13.1), ('C3', 35.4), ('C4', 43.4), ('C5', 52.5), ('C6', 60.5), ('C7', 64.6),
        ('C8', 74.1), ('C9', 79.2), ('C10', 91.0), ('C11', 111.5), ('C12', 120.4), ('C13', 127.0),
        ('C14', 138.6), ('C15', 999.0))


def segment(t):
    for name, t1 in SEGS:
        if t < t1:
            return name
    return 'C15'


if __name__ == '__main__':
    for t in (1.0, 8.4, 15.5, 34.0, 41.3, 45.25, 58.7, 64.1, 78.9, 91.0, 95.4, 110.4, 113.0, 114.0, 116.84, 123.0,
              126.4, 126.9, 127.5, 134.4, 137.11, 138.6, 139.66, 141.7):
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
