import sys; sys.path.insert(0, '/home/claude/q4/wt/studio/scripts/plan_checks')
import numpy as np
from common import *
import c10
rows, deck, T = c10.final_rows()
for tt in np.arange(82.0, 92.6, 0.5):
    u = min((tt-82)/T, 1); pit = c10.pitch_at(u); f = c10.focal_at(u, tt)
    off = 45+pit   # target below the axis (deg)
    print(f't={tt:5.1f} pitch {pit:6.2f} f {f:6.1f} target {off:5.2f} deg below axis = {ypx(off, f):6.0f} px (half {halfv(f):5.2f} deg; title-safe {tsv(f):5.2f})')
