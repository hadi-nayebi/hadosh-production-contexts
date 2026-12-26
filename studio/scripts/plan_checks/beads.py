"""R6: the bead law, the fall, spacing against strobing, the drawn smear (A4).
Run: python3 beads.py"""
import numpy as np
from scipy.optimize import brentq
from common import pxpm

def bead(h): return 1.15*h/48.9
for h in (600, 300, 117, 45, 25, 18):
    print(f'height {h:4d} m: bead {bead(h):6.2f} m')
FALL = 600-25
v = brentq(lambda v: 80/v+(FALL-60)/v+40/(v+10)-1.2, 100, 5000)
print(f'fall {FALL} m in 1.2 s (40 m acceleration, cruise, 20 m ease to 10 m/s): cruise {v:.1f} m/s; '
      f'last 20 m take {40/(v+10):.3f} s; {v/30:.2f} m per frame')
for rate in (6,):
    print(f'{rate} beads/s: {v/rate:.1f} m apart at cruise = {v/rate/(v/30):.1f} x the per-frame move; '
          f'{10/rate:.2f} m apart landing = {10/rate/bead(25):.2f} diameters on a 25 m roof')
sm = v/240
print(f'smear over 1/240 s: {sm:.2f} m; at the base {1+sm/bead(600):.2f} x the diameter; '
      f'reaches the 1.8 x cap below {sm/0.8*48.9/1.15:.0f} m')
print(f'line 3 capsule height at the base from 302-350 m (42 mm): '
      f'{bead(600)*pxpm(350, 42):.0f}-{bead(600)*pxpm(302, 42):.0f} px')
print(f'K5: a mid-height bead (300 m) 400 m away at 44 mm: {bead(300)*pxpm(400, 44):.0f} px; '
      f'a landing bead (25 m roof) 400 m away: {bead(25)*pxpm(400, 44):.1f} px')
print(f'K6: a skylight bead (18 m) at 13.5 m and 50 mm: {bead(18)*pxpm(13.5, 50):.0f} px')
print(f'far beads: base bead 2 km away at 24 mm {bead(600)*pxpm(2000, 24):.1f} px; mid-fall bead at 500 m, 33 mm '
      f'{bead(300)*pxpm(500, 33):.0f} px')
