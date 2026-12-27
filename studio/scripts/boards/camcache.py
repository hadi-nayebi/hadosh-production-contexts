"""Runs the plan's camera simulations once and stores their time tables in camcache.npz, so the
boards and the animatic read the exact simulated cameras without re-running the ray casts.
Run: python3 camcache.py   (about 4 minutes)

Shot plan revision 7 (plan_checks/r7_*.py where revision 7 changed a camera, r6_*/r5_* elsewhere).
Stored (all on the film clock):
  c4   C4 to her window, revision 7 (r7_act1 part 3: C4 from 0:34.8 with a 2.2 s ease-in, re-solved to land
       at 0:43.4): t, s, x, z, v, rate, cap  (x is the path's own; campath adds the pull-back's offset at 0:34.8)
  c6   C6's rise from 22 m (r5_c4c6.solve_c6, unchanged): t, z, vz, rate
  c79  C7-C9, revision 7 (r7_c7_c9: the settle up to 330 m, C8's rise from 1:05.6, the lens 24 -> 18 mm and the
       pitch -25 -> -30 deg under the climb) every 1/120 s from 1:00.5 to 1:18.3: t, x, y, z, pitch, yaw, focal
  c10  C10, revision 7 (r7_c10: from 18 mm, the zoom 18 -> 50 mm from 1:20.2 at 0.7 of the descent, the slow second,
       and from 1:25.0 the governed arrival braking from 1.3 m over 1.6 s to 5 % of its rate, never stopping):
       t, D (metres from the title), rate, focal mm
  c12  C12-C13 outside the window (r5_act4.sim): t, d, x, z, pitch, focal (revision 7 uses it only 1:54.5-1:56.84)
  c14  C14's descent from line 5's vantage (r6_c14's set-up, unchanged)
"""
import os
import sys
import numpy as np
from scipy.optimize import brentq

sys.path.insert(0, '/home/claude/q4/wt/studio/scripts/plan_checks')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'camcache.npz')
from common import S, herm5, ease, log_ease      # noqa: E402

import r5_c4c6 as Q                              # noqa: E402
taper6, c6 = Q.solve_c6()
# revision 7 (R7-5): C4's descending push begins at 0:34.8 with a 2.2 s ease-in, re-solved to land at 0:43.4
Q.C4_T0, Q.C4_EIN = 34.8, 2.2
Q.y4 = herm5(0.0, 0.0, 0.0, 1.0, 0.85, 0.0, Q.C4_T1-Q.C4_T0)
tout = brentq(lambda x: Q.run4(x)[-1, 0]-Q.C4_T1, 36.0, 43.3, xtol=0.005)
c4 = Q.run4(tout)
print('C4 (revision 7) arrives', c4[-1, 0], '900 m at', c4[np.argmax(c4[:, 3] <= 900), 0], 'C6 taper', taper6)

import r7_c7_c9 as R79                           # noqa: E402  (patches r6_c7_c9: settle, rise, pitch, lens)
B = R79.B
t79 = np.arange(60.5, B.T10+1e-9, 1/120)
c79 = np.array([np.r_[t, B.cam(t)[0], B.pitch(t), B.yaw(t), B.focal(t)] for t in t79])
print('C7-C9 (revision 7) to', c79[-1, 0], 'at', c79[-1, 1:4], 'focal', c79[-1, 6])

import r7_c10 as R7                              # noqa: E402
R10, M10 = R7.R, R7.M
deck, Rr = R7.run()
t_ = Rr[:, 0]
keep = t_ < R7.T_END0
f_r = np.array([R7.focal_r7(x) for x in t_[keep]])
i0 = int(np.argmin(abs(t_-R7.T_END0))); D0 = Rr[i0, 1]; f0 = R7.focal_r7(R7.T_END0)


def arrive(eout=1.6, dbrake=1.3, resid=0.05, dt=1/240):
    """r7_c10.py part 5, as it stands: from 1:25.0 the governed descent (1.4/s against the nearest surface), braking
    from 1.3 m over 1.6 s to 5 % of the governed rate; the zoom at a quarter of the camera's rate to 150 mm"""
    t, D, lf, rows, tb = R7.T_END0, D0, np.log(f0), [], None
    lmax = np.log(R10.FEND)
    while t < 91.6:
        dn = M10.nearest(D, t, 0, deck, 9, 7) if D > 1.5 else 0.9*D
        c = min(1.4*dn/D, 1.4)
        if tb is None and D <= dbrake:
            tb = t
        if tb is not None:
            c *= (1-(1-resid)*S((t-tb)/eout))
        z = R10.ZFRAC*c if lf < lmax else 0.0
        rows.append((t, D, c, np.exp(lf)))
        D *= np.exp(-c*dt); lf = min(lf+z*dt, lmax); t += dt
    return np.array(rows), tb


A, tb = arrive()
c10 = np.r_[np.c_[t_[keep], Rr[keep, 1], Rr[keep, 2], f_r], A]
print('C10 (revision 7): braking from', tb, '; at 1:30.6 D', np.interp(90.6, c10[:, 0], c10[:, 1]), 'f', np.interp(90.6, c10[:, 0], c10[:, 3]))

import r5_act4 as A4                             # noqa: E402
c12, tsw = A4.sim()
print('C12-C13 to', c12[-1, 0])

# C14 (revision 6, r6_c14.py's set-up): from line 5's vantage to 11 m east of her facade, centred 2.25 m north
Q.C4_T0, Q.C4_EIN = 35.4, 1.6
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

np.savez(OUT, c4=c4, c6=c6, c79=c79, c10=c10, c12=c12[:, :6], c14=c14)
print('saved', OUT)
