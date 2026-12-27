"""Runs the plan's camera simulations once and stores their time tables in camcache.npz, so the
boards and the animatic read the exact simulated cameras without re-running the ray casts.
Run: python3 camcache.py   (about 4 minutes)

Shot plan revision 6 (plan_checks/r6_*.py where revision 6 changed a camera, r5_*.py elsewhere).
Stored (all on the film clock):
  c4   C4 to her window (r5_c4c6.run4, unchanged): t, s, x, z, v, rate, cap
  c6   C6's rise from 22 m (r5_c4c6.solve_c6, unchanged heights; revision 6 holds 45 mm and yaw 0 to 1:00.0): t, z, vz, rate
  c79  C7-C9, revision 6 (r6_c7_c9.cam, pitch, yaw, focal) every 1/120 s from 1:00.5 to 1:18.3: t, x, y, z, pitch, yaw, focal
  c10  C10, revision 6 (r6_c10.sim with the slow second): t, D (metres from the title), rate; and its riding
       zoom (z10t, z10l: log focal/24), computed as r6_c10.py does
  c12  C12-C13 outside the window (r5_act4.sim, unchanged): t, d, x, z, pitch, focal
  c14  C14's descent from line 5's vantage, revision 6 (r6_c14: lands 11 m out, centred 2.25 m north, 24 -> 42 mm)
"""
import os
import sys
import numpy as np
from scipy.optimize import brentq

sys.path.insert(0, '/home/claude/q4/wt/studio/scripts/plan_checks')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'camcache.npz')

import r5_c4c6 as Q                              # noqa: E402
tout = brentq(lambda x: Q.run4(x)[-1, 0]-Q.C4_T1, 40.0, 43.3, xtol=0.005)
c4 = Q.run4(tout)
taper6, c6 = Q.solve_c6()
print('C4 arrives', c4[-1, 0], 'C6 taper', taper6)

import r6_c7_c9 as R79                           # noqa: E402
t79 = np.arange(60.5, R79.T10+1e-9, 1/120)
c79 = np.array([np.r_[t, R79.cam(t)[0], R79.pitch(t), R79.yaw(t), R79.focal(t)] for t in t79])
print('C7-C9 (revision 6) to', c79[-1, 0], 'at', c79[-1, 1:4])

import r6_c10 as R10                             # noqa: E402
from common import S                             # noqa: E402
deck = R10.Deck6(R10.SHRINK[0], R10.SHRINK[1]-R10.SHRINK[0], t_clear=R10.CLEAR)
l1, lmax = np.log(50.0/24.0), np.log(R10.FEND/24.0)
for _ in range(4):
    R = R10.sim(deck)
    tt = R[:, 0]; cum = [0.0]
    for j in range(1, len(tt)):
        l = cum[-1]; dt = tt[j]-tt[j-1]
        if tt[j] >= R10.ZOOM[0][0] and l < l1:
            l = min(l+R10.ZFRAC1*R[j-1, 2]*S((tt[j]-R10.ZOOM[0][0])/0.5)*dt, l1)
        elif tt[j] >= R10.ZOOM[1][0] and l < lmax:
            l = min(l+R10.ZFRAC*R[j-1, 2]*S((tt[j]-R10.ZOOM[1][0])/0.5)*dt, lmax)
        cum.append(l)
    cum = np.array(cum)
    R10.ZRIDE['t'], R10.ZRIDE['l'] = np.append(tt, 300.0), np.append(cum, cum[-1])
print('C10 (revision 6) arrives', R[-1, 0], 'D', R[-1, 1])

import r5_act4 as A4                             # noqa: E402
c12, tsw = A4.sim()
print('C12-C13 to', c12[-1, 0])

# C14 (revision 6, r6_c14.py's set-up): from line 5's vantage to 11 m east of her facade, centred 2.25 m north
from common import herm5, ease, log_ease         # noqa: E402
XL = Q.XF+11.0
Q.A4, Q.B4, Q.C4P = np.array([A4.XV, A4.ZV]), np.array([2020., 450.]), np.array([XL, 22.0])
pts = [Q.A4+(Q.B4-Q.A4)*u for u in np.linspace(0, 0.85, 200)]
for u in np.linspace(0, 1, 120):
    P0, P2 = Q.A4+(Q.B4-Q.A4)*0.85, Q.B4+(Q.C4P-Q.B4)*0.15
    pts.append((1-u)**2*P0+2*(1-u)*u*Q.B4+u*u*P2)
pts += [Q.B4+(Q.C4P-Q.B4)*u for u in np.linspace(0.15, 1, 300)]
Q.pts = np.array(pts); Q.seg = np.r_[0, np.cumsum(np.hypot(*np.diff(Q.pts, axis=0).T))]
Q.C4_T0, Q.C4_T1, Q.C4_EIN = 127.0, 134.4, 1.6
Q.y4 = herm5(A4.YW, 0.0, 0.0, 2.25, 0.0, 0.0, 7.4)
Q.pitch4 = lambda t: 0.0 if t < 127.6 else (ease(t, 127.6, 130.5, 0, -5) if t < 130.5 else ease(t, 130.5, 133.5, -5, 0))
Q.C4_FOCAL = (128.5, 133.5)
Q.focal4 = lambda t: log_ease(t, 128.5, 133.5, 24, 42)
tout14 = brentq(lambda x: Q.run4(x)[-1, 0]-134.4, 128.5, 134.3, xtol=0.01)
c14 = Q.run4(tout14)
print('C14 (revision 6) arrives', c14[-1, 0], c14[-1, 2:4])

np.savez(OUT, c4=c4, c6=c6, c79=c79, c10=R[:, :3], z10t=R10.ZRIDE['t'], z10l=R10.ZRIDE['l'],
         c12=c12[:, :6], c14=c14)
print('saved', OUT)
