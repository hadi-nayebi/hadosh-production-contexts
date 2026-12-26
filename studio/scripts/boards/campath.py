"""The camera at any time of the film, from the shot plan revision 4 §3 (times on the
film clock = the v8 take's WAV clock + 1.600 s).

Every segment comes from the plan's own camera models in plan_checks/:
- C1-C3: c1_c2.py (the hero line's law, C1, C2, the north drift and yaw) and
  c3_c6.py's push-in (0:16.8-0:20.0) and pull-back (0:22.7-0:24.8);
- C4 and C6: c3_c6.py's governed runs (solve_c4, solve_c6), C5 its keyed truck;
- C7-C9: c7_c9.cam; C10: c10.final_rows (keyed against the nearest surface in view);
- C11: c11_c15.py's rise, tilt, glide and keyed drift;
- C12-C13: c11_c15.sim12 (the pull-back from the north east window);
- C14-C15: c11_c15.py's keys (descent, push, the word's crane).
The governed runs are read from camcache.npz (camcache.py). Returns
(position, pitch deg, yaw deg toward south, focal mm).
"""
import math
import os
import sys
import numpy as np

sys.path.insert(0, '/home/claude/q4/wt/studio/scripts/plan_checks')
import c1_c2 as P12                                     # noqa: E402
import c3_c6 as P36                                     # noqa: E402
import c11_c15 as P1115                                 # noqa: E402
from common import S, ease, log_ease                    # noqa: E402

FACE = 1850.0
XW_ = 1651.0
_C = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'camcache.npz'))
C4, C6, C79, C12, C10 = _C['c4'], _C['c6'], _C['c79'], _C['c12'], _C['c10']
ROOM1 = P36.ROOM1_Y                                     # 221.8 m: room 1's centre


def qe(t, t0, t1, a, b):
    return ease(min(max(t, t0), t1), t0, t1, a, b)


def le(t, t0, t1, a, b):
    return log_ease(min(max(t, t0), t1), t0, t1, a, b)


# ---- C3 (0:13.1-0:35.4)
def c3_out_up(t):
    a, b = P36.C3_PUSH
    c, d = P36.C3_PULL
    if t < c:
        return qe(t, a, b, 1100, 600), qe(t, a, b, 1000, 650)
    return qe(t, c, d, 600, 1100), qe(t, c, d, 650, 1000)


# ---- C4 (0:35.4-0:43.4)
def c4(t):
    x = float(np.interp(t, C4[:, 0], C4[:, 2]))
    z = float(np.interp(t, C4[:, 0], C4[:, 3]))
    return np.array([x, P36.drift_y(t), z]), P36.pitch4(t), 0.0, P36.focal4(t)


# ---- C5 (0:43.4-0:52.5) and C6 (0:52.5-1:00.5)
def c5(t):
    return np.array([1733.5, ROOM1+P36.c5(min(t, 52.5)), 18.0]), 0.0, 0.0, 50.0


def c6(t):
    u = min(max((t-52.5)/1.5, 0), 1)
    # C5's 0.85 m/s north eased to rest by 0:54.0 (integral of 0.85 (1 - S))
    uu = np.linspace(0, u, 60)
    y = ROOM1+10.0+(0.85*1.5*float(np.trapezoid(1-S(uu), uu)) if u > 0 else 0.0)
    z = float(np.interp(t, C6[:, 0], C6[:, 1]))
    return np.array([P36.x6(t), y, z]), P36.pitch6(t), 0.0, P36.focal6(t)


# ---- C7-C9 (1:00.5-1:19.9)
def c79(t):
    r = [float(np.interp(t, C79[:, 0], C79[:, k])) for k in range(1, 6)]
    return np.array(r[:3]), r[3], 0.0, r[4]


# ---- C10 (1:19.9-1:30.75): the 45-degree line due west to the title
XT, YT, ZT = -700.0-0.3-0.6, 80.0, 7.75
T10_END = float(C10[-1, 0])


def c10(t):
    D = math.exp(float(np.interp(t, C10[:, 0], np.log(C10[:, 1]))))
    pos = np.array([XT+D/2**0.5, YT, ZT+D/2**0.5])
    pitch = -25-20*S(min(max((t-80.4)/4.0, 0), 1))
    f = 24*math.exp(math.log(135/24)*S(min(max((t-82.7)/3.0, 0), 1)))
    return pos, pitch, 0.0, f


# ---- C11 (1:30.75-1:52.7): in the office
XB = -708.3                                   # the board (west wall)


def c11(t):
    D = 0.48
    if t < P1115.RISE[0]:
        s = 0.005*(t-T10_END)/2**0.5          # settles over the page at 5 mm/s
        return np.array([XT+D/2**0.5-s, YT, ZT+D/2**0.5-s]), -45.0, 0.0, 135.0
    hz = qe(t, P1115.RISE[0], P1115.RISE[1], 0.34, 1.0)
    x = XB+P1115.dist11(t)                    # 7.7 m from the board until the glide (= 0.34 m east of the title)
    y = 79.0+P1115.p11(t)                     # metres from the south wall (79.0)
    f = le(t, P1115.RISE[0], P1115.RISE[1], 135, 65)
    return np.array([x, y, ZT+hz]), P1115.pitch11(t), 0.0, f


# ---- C12-C13 (1:52.7-2:07.0)
def c12(t):
    if t < 114.5:      # backing east inside to the window's inner face
        x = qe(t, 112.7, 114.5, XB+5.5, -700.3)
        return np.array([x, 83.0, 8.75]), -4.0, 0.0, 65.0
    if t < P1115.T_OUT:   # through the 0.3 m reveal
        x = -700.3+0.6*(t-114.5)
        return np.array([x, 83.0, 8.75-0.1*(t-114.5)]), -4.0, 0.0, 65.0
    r = C12
    x = float(np.interp(t, r[:, 0], r[:, 2])); z = float(np.interp(t, r[:, 0], r[:, 3]))
    return np.array([x, 83.0, z]), float(np.interp(t, r[:, 0], r[:, 4])), 0.0, float(np.interp(t, r[:, 0], r[:, 5]))


def window_distance(t):
    """C12-C13: the camera's distance from the north east window (sim12's d)"""
    if t < P1115.T_OUT:
        return 0.0
    return float(np.interp(t, C12[:, 0], C12[:, 1]))


# ---- C14 (2:07.0-2:18.7) and C15 (2:18.7-2:25.4)
def c14(t):
    a, b = P1115.C14
    z = le(t, a, b, 450, 22)
    x = qe(t, a, b, 1700, XW_+17.0)-0.3*max(0, min(t, P1115.C14_PUSH[0])-b)
    if t > P1115.C14_PUSH[0]:
        d0 = 17.0-0.3*(P1115.C14_PUSH[0]-b)
        x = XW_+le(t, P1115.C14_PUSH[0], P1115.C14_PUSH[1], d0, 8.0)
    y = qe(t, a, b, 83.0, 0.0)
    return np.array([x, y, z]), qe(t, *P1115.C14_PITCH, -8, 0), 0.0, le(t, *P1115.C14_ZOOM, 28, 35)


def river_word_h(t):
    L = P1115.LIFT
    if t < L:
        return 22.0
    if t < L+3.0:
        return 22.0*math.exp(math.log(300/22)*(t-L)/3.0)
    return 300.0*math.exp(0.15*(1-math.exp(-(t-L-3.0))))


def c15(t):
    h = river_word_h(t)
    if t < P1115.LIFT:
        return np.array([XW_+8.0, 0.0, 22.0+0.25*(t-P1115.C14_PUSH[1])]), 0.0, 0.0, 35.0
    # the camera keeps 8/22 h east of the word and 0.0507 h below it (the word ~260 px above
    # centre at 35 mm), the drop easing in over the word's first 0.6 s of rise
    z = h*(1-0.0507*S(min((t-P1115.LIFT)/0.6, 1.0)))
    return np.array([XW_+8/22*h, 0.0, z]), 0.0, 0.0, 35.0


def cam_at(t):
    if t < 13.1:
        return np.array([P12.camx(t), P12.camy(t), P12.camz(t)]), P12.pitch(t), P12.yaw(t), P12.fcl(t)
    if t < 35.4:
        out, up = c3_out_up(t)
        return np.array([FACE+out, P12.camy(t), up]), 0.0, P12.yaw(t), 24.0
    if t < 43.4:
        return c4(t)
    if t < 52.5:
        return c5(t)
    if t < 60.5:
        return c6(t)
    if t < 79.9:
        return c79(t)
    if t < T10_END:
        return c10(t)
    if t < 112.7:
        return c11(t)
    if t < 127.0:
        return c12(t)
    if t < P1115.C14_PUSH[1]:
        return c14(t)
    return c15(t)


def segment(t):
    for name, t1 in (('C1', 9.0), ('C2', 13.1), ('C3', 35.4), ('C4', 43.4), ('C5', 52.5), ('C6', 60.5), ('C7', 64.6),
                     ('C8', 74.1), ('C9', 79.9), ('C10', T10_END), ('C11', 112.7), ('C12', 120.4), ('C13', 127.0),
                     ('C14', 138.7), ('C15', 146.0)):
        if t < t1:
            return name
    return 'C15'


if __name__ == '__main__':
    for t in (1.0, 8.4, 15.5, 35.0, 41.3, 45.8, 58.7, 64.1, 79.6, 90.75, 110.4, 113.4, 115.9, 118.8, 123.0, 126.1,
              130.5, 135.2, 137.9, 141.7):
        p, pi, ya, f = cam_at(t)
        print(f'{t:7.2f} {segment(t):4s} pos ({p[0]:9.2f}, {p[1]:7.2f}, {p[2]:9.2f}) pitch {pi:6.1f} yaw {ya:4.1f} f {f:5.1f}')
