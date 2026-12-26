"""Runs the plan's camera simulations once (shot plan rev 4, plan_checks/*.py) and stores
their time tables in camcache.npz, so the boards read the exact simulated cameras
without re-running the ray casts. Run: python3 camcache.py   (about 5 minutes)

Stored: C4 (c3_c6.solve_c4), C6 (c3_c6.solve_c6), C7-C9 (c7_c9.cam), C10
(c10.final_rows) and C12-C13 (c11_c15.sim12)."""
import os
import sys
import numpy as np

sys.path.insert(0, '/home/claude/q4/wt/studio/scripts/plan_checks')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'camcache.npz')

import c3_c6                                    # noqa: E402
tout4, o4 = c3_c6.solve_c4()
taper6, o6 = c3_c6.solve_c6()
print('C4 arrives', o4[-1, 0], 'C6 taper', taper6)
import c7_c9                                    # noqa: E402
t79 = np.arange(60.5, 79.9+1e-9, 1/120)
c79 = np.array([np.r_[t, c7_c9.cam(t)[0], c7_c9.pitch(t), c7_c9.focal(t)] for t in t79])
print('C7-C9 done')
import c11_c15                                  # noqa: E402
o12, tsw = c11_c15.sim12()
print('C12-C13 done')
import c10                                      # noqa: E402
rows10, deck, T10 = c10.final_rows()
print('C10 arrives', rows10[-1, 0])
np.savez(OUT, c4=o4, c6=o6, c79=c79, c12=o12, c10=rows10[:, :2])
print('saved', OUT)
