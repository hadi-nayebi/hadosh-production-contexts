"""Revision 6: camera states for the segments that revision 6 changes or that must keep the
power station out of frame (C2, C3, C6, C7, C8's start, C13, C14), as functions of film time.
Each returns (position xyz in metres, pitch deg, yaw deg toward the south, focal mm).
C2 is revision 4/5's governed curve (c1_c2.py). C3, C7 and C14 are revision 6's moves, written
here once and used by r6_act1.py, r6_c6c8.py, r6_act4.py and r6_plant.py. C6 and C13 follow the
plan's section 3 waypoints (heights, distances, pitch, focal) by monotone interpolation; they
are good to a few metres, enough for a frame-membership test, and the layout scan decides.
"""
import numpy as np
from common import *

# ---------------- C3 (revision 6): the side-on wall, then down-and-along the coast, then up ----------------
XFACE = 1850.0
C3_T = (13.1, 35.4)
def c3_x(t): return 2950.0+2.24*(t-13.1)          # the steady pull-back (1,100 -> 1,150 m off the face)
# lateral truck north along the coast and back (one eased curve each way)
TRUCK = (16.9, 24.6, 35.4, 950.0)                 # out over 16.9-24.6, back over 24.6-35.4, 950 m
def c3_y(t):
    a, m, b, Y = TRUCK
    if t < a: return 0.0
    if t < m: return ease(t, a, m, 0.0, Y)
    if t < b: return ease(t, m, b, Y, 0.0)
    return 0.0
def c3_vy(t):
    a, m, b, Y = TRUCK
    if a <= t < m: return ease_rate(t, a, m, 0.0, Y)
    if m <= t < b: return ease_rate(t, m, b, Y, 0.0)
    return 0.0
DOWN, UP, ZLOW, PLOW = (16.9, 20.0), (24.3, 27.6), 900.0, -15.0
def c3_z(t):
    if t < DOWN[0]: return 1000.0
    if t < DOWN[1]: return ease(t, *DOWN, 1000.0, ZLOW)
    if t < UP[0]: return ZLOW
    if t < UP[1]: return ease(t, *UP, ZLOW, 1000.0)
    return 1000.0
def c3_vz(t):
    if DOWN[0] <= t < DOWN[1]: return ease_rate(t, *DOWN, 1000.0, ZLOW)
    if UP[0] <= t < UP[1]: return ease_rate(t, *UP, ZLOW, 1000.0)
    return 0.0
def c3_pitch(t):
    if t < DOWN[0]: return 0.0
    if t < DOWN[1]: return ease(t, *DOWN, 0.0, PLOW)
    if t < UP[0]: return PLOW
    if t < UP[1]: return ease(t, *UP, PLOW, 0.0)
    return 0.0
def cam_c3(t): return np.array([c3_x(t), c3_y(t), c3_z(t)]), c3_pitch(t), 0.0, 24.0

# ---------------- C2 (unchanged) ----------------
def cam_c2(t):
    import c1_c2 as A
    return np.array([A.camx(t), 0.0, A.camz(t)]), A.pitch(t) if t < 9.0 else float(np.interp(t, [9.0, 12.9, 13.1], [25.0, 0.0, 0.0])), 0.0, A.fcl(t)

# ---------------- C6 (lines 18-21): section 3 waypoints; revision 6 holds 45 mm and yaw 0 to 1:00.0 ----------------
_T6 = [52.5, 53.66, 55.71, 56.37, 58.70, 59.44, 60.5, 61.0]
_Z6 = [22.0, 23.0, 63.0, 92.0, 227.0, 248.0, 254.7, 255.0]
def c6_z(t): return float(np.exp(np.interp(t, _T6, np.log(_Z6))))
def c6_x(t): return 1664.2+215.8*S((t-55.4)/4.4)
def c6_y(t): return 12.6+0.6*S((t-52.5)/1.5)
def c6_pitch(t): return ease(t, 53.9, 58.5, 0.0, -11.5)
def c6_focal(t): return 45.0
def yaw_r6(t):
    if t < 60.0: return 0.0
    if t < 64.5: return ease(t, 60.0, 64.5, 0.0, 19.0)
    if t < 66.6: return 19.0
    if t < 71.2: return ease(t, 66.6, 71.2, 19.0, 0.0)
    return 0.0
def cam_c6(t): return np.array([c6_x(t), c6_y(t), c6_z(t)]), c6_pitch(t), yaw_r6(t), c6_focal(t)

# ---------------- C7 (revision 6): glide west-south-west, the plant held at the left ----------------
G7 = (60.5, 67.3)
def c7_x(t): return 1880.0+(700.0-1880.0)*S((t-G7[0])/(G7[1]-G7[0]))
def c7_y(t): return 13.2+(-60.0-13.2)*S((t-G7[0])/(G7[1]-G7[0]))
def c7_z(t):
    if t < 64.6: return ease(t, 60.5, 64.6, 254.7, 180.0)
    return 180.0*np.exp(0.5*max(t-65.8, 0)*S((t-64.6)/1.2)) if t < 67.3 else 180.0*np.exp(0.5*1.5)
def c7_pitch(t):
    if t < 64.1: return ease(t, 60.5, 64.1, -11.5, -3.0)
    if t < 64.6: return -3.0
    return ease(t, 64.6, 69.6, -3.0, -25.0)
F7 = (60.5, 64.6, 45.0, 50.0)
def c7_focal(t):
    if t < F7[1]: return log_ease(t, F7[0], F7[1], F7[2], F7[3])
    return log_ease(t, 64.6, 71.6, F7[3], 24.0)
def cam_c7(t): return np.array([c7_x(t), c7_y(t), c7_z(t)]), c7_pitch(t), yaw_r6(t), c7_focal(t)

# ---------------- C13 (section 3 waypoints) and C14 (revision 6: lands 11 m out at y +2.25 m, yaw -15 deg early, 24 -> 42 mm) ----------------
XW17, YW17, ZW17 = -700.0, 83.0, 8.5
_T13 = [120.41, 121.0, 122.0, 123.0, 123.92, 125.5, 126.0, 127.0]
_D13 = [144.0, 272.0, 721.0, 1579.0, 2583.0, 3626.0, 3640.0, 3650.0]
def c13_d(t): return float(np.exp(np.interp(t, _T13, np.log(_D13))))
def c13_pos(t):
    d = c13_d(t); z = min(ZW17+d*np.tan(np.radians(25)), 1000.0)
    return np.array([XW17+d, YW17, z])
def c13_pitch(t):
    if t < 121.5: return ease(t, 119.0, 121.5, -4.0, -13.0)
    if t < 122.0: return -13.0
    return ease(t, 122.0, 125.5, -13.0, 0.0)
def c13_focal(t): return log_ease(t, 121.0, 124.0, 28.0, 24.0)
_T14 = [127.0, 128.04, 129.39, 130.43, 130.75, 131.32, 132.22, 134.4]     # r6_c14.py
_Z14 = [1000.0, 900.0, 600.0, 450.0, 300.0, 150.0, 60.0, 22.0]
_X14 = [3000.0, 2822.0, 2285.0, 2035.0, 1894.0, 1768.0, 1693.0, 1661.7]
def c14_pos(t):
    z = float(np.exp(np.interp(t, _T14, np.log(_Z14)))); x = float(np.interp(t, _T14, _X14))
    y = 83.0+(2.25-83.0)*S((t-127.0)/7.4)
    return np.array([x, y, z])
def c14_yaw(t):
    if t < 127.0: return 0.0
    if t < 130.6: return ease(t, 127.0, 130.6, 0.0, -15.0)
    if t < 134.4: return ease(t, 130.6, 134.4, -15.0, 0.0)
    return 0.0
def c14_pitch(t):
    if t < 127.6: return 0.0
    if t < 130.5: return ease(t, 127.6, 130.5, 0.0, -5.0)
    return ease(t, 130.5, 133.5, -5.0, 0.0)
def c14_focal(t): return log_ease(t, 128.5, 133.5, 24.0, 42.0)
def cam_c13(t): return c13_pos(t), c13_pitch(t), 0.0, c13_focal(t)
def cam_c14(t): return c14_pos(t), c14_pitch(t), c14_yaw(t), c14_focal(t)

def in_frame(cam, pitch, yaw, f, P, margin=0.0):
    x, y, F = project(cam, pitch, yaw, f, P)
    return F > 0 and abs(x) <= 960+margin and abs(y) <= 540+margin, x, y, F
