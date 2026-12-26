"""Runs the plan's revision 5 camera simulations once (plan_checks/r5_*.py) and stores
their time tables in camcache.npz, so the boards and the animatic read the exact
simulated cameras without re-running the ray casts.  Run: python3 camcache.py

Stored (all on the film clock):
  c4   C4 to her window (r5_c4c6.run4): t, s, x, z, v, rate, cap
  c6   C6's rise from 22 m (r5_c4c6.solve_c6): t, z, vz, rate
  c79  C7-C9 (r5_c7_c9.cam, pitch, yaw, focal) every 1/120 s: t, x, y, z, pitch, yaw, focal
  c10  C10 (r5_c10.run): t, D (metres from the title), and its riding zoom (z10t, z10l: log focal/24)
  c12  C12-C13 outside the window (r5_act4.sim): t, d, x, z, pitch, focal
  c14  C14's descent from line 5's vantage (r5_act4's C14 set-up of r5_c4c6.run4): t, s, x, z, ...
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

import r5_c7_c9 as R79                           # noqa: E402
t79 = np.arange(60.5, 79.2+1e-9, 1/120)
c79 = np.array([np.r_[t, R79.cam(t)[0], R79.pitch(t), R79.yaw(t), R79.focal(t)] for t in t79])
print('C7-C9 done')

import r5_c10 as R10                             # noqa: E402
rows10, deck10 = R10.run(R10.F)
print('C10 arrives', rows10[-1, 0])

import r5_act4 as A4                             # noqa: E402
c12, tsw = A4.sim()
print('C12-C13 to', c12[-1, 0])

# C14: r5_act4's own set-up of the governed descent, from line 5's vantage to her block
from common import herm5, ease, log_ease         # noqa: E402
XL = Q.XF+15.0
Q.A4, Q.B4, Q.C4P = np.array([A4.XV, A4.ZV]), np.array([2020., 450.]), np.array([XL, 22.0])
pts = [Q.A4+(Q.B4-Q.A4)*u for u in np.linspace(0, 0.85, 200)]
for u in np.linspace(0, 1, 120):
    P0, P2 = Q.A4+(Q.B4-Q.A4)*0.85, Q.B4+(Q.C4P-Q.B4)*0.15
    pts.append((1-u)**2*P0+2*(1-u)*u*Q.B4+u*u*P2)
pts += [Q.B4+(Q.C4P-Q.B4)*u for u in np.linspace(0.15, 1, 300)]
Q.pts = np.array(pts); Q.seg = np.r_[0, np.cumsum(np.hypot(*np.diff(Q.pts, axis=0).T))]
Q.C4_T0, Q.C4_T1, Q.C4_EIN = 127.0, 134.4, 1.6
Q.y4 = herm5(A4.YW, 0.0, 0.0, 0.0, 0.0, 0.0, 7.4)
Q.pitch4 = lambda t: 0.0 if t < 127.6 else (ease(t, 127.6, 130.5, 0, -5) if t < 130.5 else ease(t, 130.5, 133.5, -5, 0))
Q.focal4 = lambda t: log_ease(t, 128.5, 133.5, 24, 35)
tout14 = brentq(lambda x: Q.run4(x)[-1, 0]-134.4, 128.5, 134.3, xtol=0.01)
c14 = Q.run4(tout14)
print('C14 arrives', c14[-1, 0])

np.savez(OUT, c4=c4, c6=c6, c79=c79, c10=rows10[:, :2], z10t=R10.ZOOM['t'], z10l=R10.ZOOM['l'],
         c12=c12[:, :6], c14=c14)
print('saved', OUT)
