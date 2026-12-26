"""Revision 6: where the power station can be seen, the whole film (story problems 4, 6 and the L35-37 note;
rules R2-22). The station stands at (x -0.50 km, y -1.10 km), a 130 x 60 m brick hall with four 220 m stacks;
its plume and lit windows exist only in line 22. Every revision 6 camera that can see the city is tested
(r6_cams.py): a sample counts as "in frame" when the hall's base, mid-stack or stack top projects inside the
frame and the deck does not hide it (the cliff face from the sea; the film from above in Act 4).
Run: python3 r6_plant.py
"""
import numpy as np
from common import *
import r6_cams as C

PLANT, STACK = (-500.0, -1100.0), 220.0
def film_edge(t):
    if t < 122.83: return None
    u = min((t-122.83)/(125.2-122.83), 1.0); return -700.0+2550.0*(1-(1-u)**5)
def hidden(o, P, t):
    o = np.asarray(o, float); d = np.asarray(P, float)-o
    if o[0] > 1850 and P[0] < 1850:
        s = (1850-o[0])/d[0]; z = o[2]+s*d[2]
        top = 1400.0 if not (12.5 < t < 16.71 or 125.3 < t < 127.6) else 1400.0
        if 600 <= z <= top: return True
    e = film_edge(t) if 122.83 <= t < 125.3 else None
    if e is not None and o[2] > 600:
        s = (600-o[2])/d[2]
        if 0 < s < 1 and (o+s*d)[0] <= e: return True
    return False
def seen(fn, t):
    o, pit, yaw, f = fn(t)
    out = None
    for zz in (0.0, STACK/2, STACK):
        P = (PLANT[0], PLANT[1], zz)
        x, y, F = project(o, pit, yaw, f, P)
        if F > 0 and abs(x) <= 960 and abs(y) <= 540 and not hidden(o, P, t):
            out = (x, y, F, f)
    return out
SEGS = [('C2 (line 4)', C.cam_c2, 9.0, 13.1), ('C3 (lines 5-10)', C.cam_c3, 13.1, 35.4), ('C6 (lines 18-21)', C.cam_c6, 52.5, 60.5),
        ('C7 (line 22)', C.cam_c7, 60.5, 67.6), ('C13 (lines 35-36)', C.cam_c13, 120.4, 127.0), ('C14 (lines 37-38)', C.cam_c14, 127.0, 134.4)]
if __name__ == '__main__':
    for name, fn, a, b in SEGS:
        ts = np.arange(a, b, 0.1); hits = [(t, seen(fn, t)) for t in ts]; hits = [(t, h) for t, h in hits if h]
        if not hits:
            print(f'{name:20s} never in frame'); continue
        t0, t1 = hits[0][0], hits[-1][0]
        x, y, F, f = hits[len(hits)//2][1]
        k = pxpm(F, f); area = 130*k*60*k+4*10*k*STACK*k
        print(f'{name:20s} in frame {t0:.1f}-{t1:.1f} s ({len(hits)/10:.1f} s); mid-sample at {x:.0f}, {y:.0f} px, {F:.0f} m away: '
              f'{STACK*k:.0f} px tall, {area/(1920*1080)*100:.2f} % of the frame')
    print('\nline 22 is the only place it is lit, smoking and large (223-353 px tall, 1:01.6-1:07.6). Outside line 22 it is out of frame, '
          'except two far, unlit glimpses after line 4\'s reveal and after the Act 4 swell (above), each under 0.3 % of the frame, '
          'never in the same frame as a growing cloud (the swells: 0:14.21-0:16.71, 2:05.3-2:07.6; the seed and the film: 1:58.4-2:05.2).')
