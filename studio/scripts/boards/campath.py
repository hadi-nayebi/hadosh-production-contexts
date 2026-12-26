"""The camera at any time of the film, from the shot plan rev 3.1 §3.

C1-C3 come straight from the plan's own check script (plan_checks/c1_c2.py: the
hero line's law, C1, C2 and the north drift and yaw), so the boards use exactly the
simulated camera. The later segments are rebuilt here from the keys §3 states
(positions at given times, pitch and focal eases); where the plan gives only a range
the key is noted. Returns (position, pitch deg, yaw deg toward south, focal mm).
"""
import math
import sys
import numpy as np

sys.path.insert(0, '/home/claude/q4/wt/studio/scripts/plan_checks')
import c1_c2 as P12                                     # noqa: E402
from common import S, ease, log_ease, herm5            # noqa: E402

FACE = 1850.0


def qe(t, t0, t1, a, b):
    """quintic ease, clamped"""
    return ease(min(max(t, t0), t1), t0, t1, a, b)


def le(t, t0, t1, a, b):
    return log_ease(min(max(t, t0), t1), t0, t1, a, b)


def loglin(t, keys):
    """log-linear interpolation of a positive value through (t, v) keys"""
    ts = [k[0] for k in keys]; vs = [math.log(k[1]) for k in keys]
    return math.exp(float(np.interp(t, ts, vs)))


# ---- C3 (0:13.1-0:36.0)
def c3_out_up(t):
    """distance out from the face and height (push-in 17.0-20.5, pull-back 23.3-25.4)"""
    if t < 17.0:
        return 1100.0, 1000.0
    if t < 23.3:
        return qe(t, 17.0, 20.5, 1100, 600), qe(t, 17.0, 20.5, 1000, 650)
    return qe(t, 23.3, 25.4, 600, 1100), qe(t, 23.3, 25.4, 650, 1000)


# ---- C4 (0:36.0-0:43.2): leg 1 straight to (2000, 450) by 39.9; leg 2 down to (1733.5, 18)
def c4_y(t):
    tau = min(max(t-36.0, 0), 7.2)
    return P12.camy(36.0)+8.0*tau-7.15*tau*tau/14.4


def c4(t):
    if t < 39.9:
        u = S((t-36.0)/3.9)
        x = 2950+(2000-2950)*u; z = 1000+(450-1000)*u
    else:
        z = loglin(t, [(39.9, 450.0), (41.8, 70.0), (43.2, 18.0)])
        x = 1733.5+(z-18)/432*266.5
    pitch = qe(t, 36.0, 39.9, 0, 14) if t < 39.9 else qe(t, 39.9, 42.6, 14, 0)
    return np.array([x, c4_y(t), z]), pitch, 0.0, le(t, 37.5, 42.8, 24, 50)


ROOM1 = c4_y(43.2)-0.5
_T5 = np.array([43.2, 46.6, 47.7, 48.9, 50.6, 51.8, 53.4]); _X5 = np.array([0.5, 3.4, 5.3, 6.8, 8.9, 10.1, 11.5])
_V5 = np.array([0.85, 1.45, 1.45, 1.25, 1.05, 0.95, 0.85])
_A5 = np.gradient(_V5, _T5); _A5[0] = _A5[-1] = 0.0
_S5 = [herm5(_X5[i], _V5[i], _A5[i], _X5[i+1], _V5[i+1], _A5[i+1], _T5[i+1]-_T5[i]) for i in range(6)]


def c5_off(t):
    t = min(max(t, 43.2), 53.4)
    i = min(np.searchsorted(_T5, t, side='right')-1, 5)
    return float(_S5[i](t-_T5[i]))


# ---- C6 (0:53.4-1:02.4)
def c6(t):
    y = ROOM1+11.5
    z = 18.0+1.0*max(0, min(t, 55.1)-53.4) if t < 55.1 else min(19.7*math.exp(0.46*(t-55.1)), 250.0)
    if t > 60.6:
        z = 250.0+3.0*(t-60.6)*S(min((t-60.6)/1.0, 1))
    x = qe(t, 55.1, 60.5, 1733.5, 1883.5)
    return np.array([x, y, z]), qe(t, 55.2, 59.8, 0, -11.5), 0.0, le(t, 55.2, 60.5, 50, 28)


# ---- C7-C9 (plan_checks/c7_c9.py's keys; the climb by its stated heights)
_xg = herm5(1883.5, 0, 0, 700.0, 0, 0, 69.2-62.4)
_z7 = herm5(255.0, 3.0, 0, 180.0, 0, 0, 66.5-62.4)
_y7 = herm5(ROOM1+11.5, 0, 0, 20.0, 0, 0, 66.5-62.4)
_xe = herm5(700.0, 0, 0, 44300.0, -900.0, 0, 82.0-75.5)


def c7_9(t):
    if t < 69.2:
        x = float(_xg(t-62.4))
    elif t < 75.5:
        x = 700.0
    else:
        x = float(_xe(min(t, 82.0)-75.5))
    y = float(_y7(min(t, 66.5)-62.4)) if t < 66.5 else 20.0
    if t < 66.5:
        z = float(_z7(t-62.4))
    else:
        z = loglin(t, [(66.5, 180.0), (69.5, 600.0), (71.9, 1400.0), (73.0, 2000.0), (75.0, 5300.0), (76.0, 10800.0),
                       (77.0, 21000.0), (78.0, 34000.0), (79.0, 43000.0), (80.6, 45700.0), (82.0, 45000.0)])
    if t < 66.0:
        pitch = qe(t, 62.4, 66.0, -11.5, -3.0)
    elif t < 66.5:
        pitch = -3.0
    else:
        pitch = qe(t, 66.5, 75.0, -3.0, -25.0)
    f = le(t, 62.4, 66.5, 28, 38) if t < 66.5 else le(t, 66.5, 72.0, 38, 24)
    return np.array([x, y, z]), pitch, 0.0, f


# ---- C10 (1:22.0-1:32.9): the 45-degree line due west to the title
XT, YT, ZT = -700.0-0.3-0.6, 80.0, 7.75


def c10_D(t):
    keys = [(82.0, 63640.0), (85.2, (2560-ZT)*2**0.5), (86.4, (690-ZT)*2**0.5), (87.6, (160-ZT)*2**0.5),
            (88.1, 28*135/36), (89.0, 8.7*135/36), (91.7, 1.27), (92.0, 0.85), (92.9, 0.48)]
    return loglin(min(max(t, 82.0), 92.9), keys)


def c10(t):
    D = c10_D(t)
    pos = np.array([XT+D/2**0.5, YT, ZT+D/2**0.5])
    return pos, qe(t, 82.5, 86.5, -25, -45), 0.0, 24*math.exp(math.log(135/24)*S(min(max((t-85.0)/3.0, 0), 1)))


# ---- C11 (1:32.9-1:53.5): in the office
_K11 = [(98.3, 1.00, 0.0), (98.9, 1.01, 0.03), (99.7, 1.05, 0.12), (102.2, 1.62, 0.25), (104.6, 2.50, 0.42),
        (106.9, 3.32, 0.22), (110.5, 3.72, 0.12), (111.8, 3.88, 0.12), (113.5, 4.00, 0.0)]
_S11 = [herm5(_K11[i][1], _K11[i][2], 0, _K11[i+1][1], _K11[i+1][2], 0, _K11[i+1][0]-_K11[i][0]) for i in range(len(_K11)-1)]


def c11_south(t):
    """metres from the office's south wall"""
    if t <= 98.3:
        return 1.0
    t = min(t, 113.5)
    i = max(0, min(len(_S11)-1, np.searchsorted([k[0] for k in _K11], t, side='right')-1))
    return float(_S11[i](t-_K11[i][0]))


def c11(t):
    xb = -708.3                                   # the board (west wall)
    if t < 93.9:
        D = 0.48
        pos = np.array([XT+D/2**0.5, YT, ZT+D/2**0.5])
        return pos, -45.0, 0.0, 135.0
    hz = qe(t, 93.9, 96.9, 0.34, 1.0)             # height above the desk
    back = qe(t, 93.9, 96.9, 0.34, 0.25)          # distance back east of the title (keeps 0.48 -> 1.06 m)
    x = XT+back
    x = x+(qe(t, 96.3, 98.9, xb+7.7, xb+5.5)-(xb+7.7))  # the glide west
    y = 79.0+c11_south(t)
    pitch = qe(t, 93.9, 98.6, -45, -4)
    f = le(t, 93.9, 96.9, 135, 65)
    return np.array([x, y, ZT+hz]), pitch, 0.0, f


# ---- C12-C15
def c12(t):
    x = qe(t, 113.5, 114.4, -702.8, -699.2) if t < 114.4 else -699.2+300*S(min((t-114.4)/(121.3-114.4), 1))
    y = 83.0
    z = 8.75 if t < 114.0 else min(8.75*math.exp(0.6*(t-114.0)), 450.0)
    return np.array([x, y, z]), qe(t, 114.0, 120.0, -4, -8), 0.0, le(t, 114.5, 119.5, 65, 28)


def c13(t):
    x = qe(t, 121.3, 129.3, -400, 1700)
    y = float(np.interp(t, [121.3, 129.3], [80.0, -60.0]))
    return np.array([x, y, 450.0]), -8.0, 0.0, 28.0


def c14(t):
    z = le(t, 129.3, 136.0, 450, 22)
    x = qe(t, 129.3, 136.0, 1700, 1668)-0.3*max(0, min(t, 138.4)-136.0)
    if t > 138.4:
        x = 1668-0.72-qe(t, 138.4, 140.6, 0, 8.3)
    y = qe(t, 129.3, 136.0, -60, 0)
    return np.array([x, y, z]), qe(t, 129.3, 136.0, -8, 0), 0.0, le(t, 130.0, 133.0, 28, 35)


def river_word_h(t):
    if t < 142.0:
        return 22.0
    if t < 145.0:
        return 22.0*math.exp(math.log(300/22)*(t-142.0)/3.0)
    return 300.0*math.exp(0.15*(1-math.exp(-(t-145.0))))


def c15(t):
    h = river_word_h(t)
    if t < 142.0:
        return np.array([XW_+8.0, 0.0, 22.0+0.25*(t-140.6)]), 0.0, 0.0, 35.0
    return np.array([XW_+8/22*h, 0.0, h*0.95]), 0.0, 0.0, 35.0


XW_ = 1651.0


def cam_at(t):
    if t < 13.1:
        return np.array([P12.camx(t), P12.camy(t), P12.camz(t)]), P12.pitch(t), P12.yaw(t), P12.fcl(t)
    if t < 36.0:
        out, up = c3_out_up(t)
        return np.array([FACE+out, P12.camy(t), up]), 0.0, P12.yaw(t), 24.0
    if t < 43.2:
        return c4(t)
    if t < 53.4:
        return np.array([1733.5, ROOM1+c5_off(t), 18.0]), 0.0, 0.0, 50.0
    if t < 62.4:
        return c6(t)
    if t < 82.0:
        return c7_9(t)
    if t < 92.9:
        return c10(t)
    if t < 113.5:
        return c11(t)
    if t < 121.3:
        return c12(t)
    if t < 129.3:
        return c13(t)
    if t < 140.6:
        return c14(t)
    return c15(t)


def segment(t):
    for name, t1 in (('C1', 9.0), ('C2', 13.1), ('C3', 36.0), ('C4', 43.2), ('C5', 53.4), ('C6', 62.4), ('C7', 66.5),
                     ('C8', 76.0), ('C9', 82.0), ('C10', 92.9), ('C11', 113.5), ('C12', 121.3), ('C13', 129.3),
                     ('C14', 140.6), ('C15', 148.0)):
        if t < t1:
            return name
    return 'C15'


if __name__ == '__main__':
    for t in (1.0, 8.4, 15.5, 35.6, 41.8, 45.8, 60.0, 66.0, 81.5, 92.9, 110.5, 127.5, 144.0):
        p, pi, ya, f = cam_at(t)
        print(f'{t:6.1f} {segment(t):4s} pos ({p[0]:9.1f}, {p[1]:7.1f}, {p[2]:9.2f}) pitch {pi:6.1f} yaw {ya:4.1f} f {f:5.1f}')
