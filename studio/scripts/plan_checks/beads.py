"""Revision 4: the bead law with its cap, the fall, spacing against strobing, the drawn
smear, the size fade, and the on-screen sizes at the key frames (board notes, problem
10, and the director's notes on K5, K7, K8, K12 and K13). Run: python3 beads.py

Revision 4 changes: a rain bead (a token that carries no glyph) follows the law
1.15 x height / 48.9 only up to 117 m (2.75 m) and is capped at 2.75 m above it, so
the 1.8 x smear cap and the size cap meet at the same height. A token that carries a
glyph (line 3's capsules, the skylight answers) keeps the word it came from's size.
A free-falling rain bead larger than 16 px on screen fades out by 24 px (§2.1), so
near beads never read as blobs; each active shaft is drawn as a thread (§2.1)."""
import numpy as np
from scipy.optimize import brentq
from common import pxpm

CAP_H = 117.0
def law(h): return 1.15*h/48.9
def bead(h): return law(min(h, CAP_H))
def fade(px): return float(np.clip((24-px)/8, 0, 1))      # opacity: 1 up to 16 px, 0 from 24 px

if __name__ == '__main__':
    for h in (600, 300, 117, 45, 25, 18):
        print(f'height {h:4d} m: law {law(h):6.2f} m, rain bead {bead(h):5.2f} m')
    FALL = 600-25
    v = brentq(lambda v: 80/v+(FALL-60)/v+40/(v+10)-1.2, 100, 5000)
    print(f'fall {FALL} m in 1.2 s: cruise {v:.1f} m/s ({v/30:.2f} m per frame); last 20 m take {40/(v+10):.3f} s')
    print(f'6 beads/s per shaft: {v/6:.1f} m apart at cruise = {v/6/(v/30):.1f} x the per-frame move; '
          f'{10/6:.2f} m apart landing = {10/6/bead(25):.2f} diameters on a 25 m roof')
    sm = v/240
    print(f'smear over 1/240 s: {sm:.2f} m = {sm/bead(600):.2f} x the capped bead (cap 1.8 x: {1.8*bead(600):.2f} m)')
    print(f'line 3 capsules (glyph-carrying, word size at the base): {law(600):.1f} m')
    print('on screen (bead px; size fade opacity) at the key frames:')
    for name, dist, f, h in (('K5 shaft 400 m away, beads near the base', 400, 47.0, 600),
                             ('K5 shaft 400 m away, landing on a 25 m roof', 400, 47.0, 25),
                             ('K5 shaft 2.1 km away, base', 2100, 47.0, 600),
                             ('K7 nearest shaft ~300 m, mid-fall', 300, 28.1, 300),
                             ('K7 shaft 2 km, base', 2000, 28.1, 600),
                             ('K8 shaft 600 m, base', 600, 37.8, 600),
                             ('K12 shaft 200 m, at the camera height 450 m', 200, 28.0, 450),
                             ('K13 shaft 150 m, at the camera height 119 m', 150, 35.0, 119),
                             ('K6 skylight bead at 13.5 m (glyph-carrying answer beads)', 13.5, 50.0, 18)):
        px = bead(h)*pxpm(dist, f)
        print(f'  {name:58s} {px:6.1f} px; opacity {fade(px) if "skylight" not in name else 1.0:.2f}')
    print(f'thread width 0.35 x the bead diameter, at least 2 px: a 2.75 m bead 2 km away at 28 mm is '
          f'{2.75*pxpm(2000, 28):.1f} px, its thread {max(2, 0.35*2.75*pxpm(2000, 28)):.1f} px')
