"""Revision 6, lines 19-24: two distinct pictures for lines 19 and 20 (story problem 7, R2-12), the
electricity parallel in line 22 (story problem 5, R2-21, R2-07) and scale on line 23 (R2-08).
Run: python3 r6_c6c8.py
"""
import numpy as np
from common import *
import r6_cams as C

PLANT, STACK = (-500.0, -1100.0), 220.0
LAW = 45.0

if __name__ == '__main__':
    print('== line 19 (0:53.66-0:55.71): a wave of sound-rings from the windows near the camera ==')
    print(' rings are the speech variant of the word: three rings whose diameter is 2 line heights at their height (word law)')
    for t in (53.66, 54.2, 54.9, 55.4, 55.71):
        o, pit, yaw, f = C.cam_c6(t)
        # the nearest band of windows: her block's lower floors and the riverside blocks 4.5-60 m to either side, 13.5-40 m away
        for d, h in ((25.0, 10.0), (45.0, 16.0), (90.0, 22.0)):
            dist = np.hypot(d+(o[0]-1664.2), o[2]-h)
            ring = 2*h/LAW
            print(f'  {t:5.2f} cam {o[2]:5.1f} m up: a ring leaving a window {h:4.1f} m up, {dist:5.1f} m away: {ring:4.2f} m = {ring*pxpm(dist, f):4.0f} px', end=';')
        print()
    print(' the wave: rings rise from every lit window in frame in one sweep, nearest first (0:53.9) to the far blocks (0:55.2), '
          'the threads landing on the same roofs 0.4 s behind each ring; the near rings 30-60 px, never under 25 px in the near band')
    print('\n== line 20 (0:56.37-0:58.72): one brightness sweep of answer-blocks across the whole city ==')
    for t in (56.37, 57.0, 57.64, 58.3, 58.72):
        o, pit, yaw, f = C.cam_c6(t)
        for dist in (300.0, 900.0, 2500.0):
            print(f'  {t:5.2f} cam {o[2]:5.0f} m: a window block 2.0 m wide at {dist:4.0f} m = {2.0*pxpm(dist, f):4.1f} px', end=';')
        print()
    print(' the sweep: on "answered" (0:57.64) cream answer-blocks light in about a third of the lit windows, from the near new town to the old town '
          'in one 1.0 s front; each window\'s light rises from grey-gold to cream (luminance x 2.2), so at the far end the sweep reads as the city '
          'brightening even where a block is 1-2 px: the brightness change is the cue (story review)')
    print(' lines 19 and 20 differ: 19 is low (23-63 m) on the near facades with rings rising; 20 is high (92-227 m) over the whole city with a light front')

    print('\n== line 22: the power station, the rain dimmed, the same blocks lit then warmed ==')
    for t in (60.82, 61.38, 61.64, 62.5, 63.5, 64.1, 64.51, 65.27, 66.0, 66.41, 67.0, 67.6):
        o, pit, yaw, f = C.cam_c7(t)
        x, yb, F = project(o, pit, yaw, f, (PLANT[0], PLANT[1], 0.0))
        _, yt, _ = project(o, pit, yaw, f, (PLANT[0], PLANT[1], STACK))
        inf = F > 0 and abs(x) <= 960
        print(f'  {t:5.2f}: camera x {o[0]:6.0f} y {o[1]:5.0f} z {o[2]:4.0f}, yaw {yaw:4.1f}, {f:4.1f} mm: the station '
              + (f'{x:5.0f} px from centre, {yt-yb:4.0f} px tall' if inf else 'out of frame'))
    print(' schedule: 1:00.90-1:01.50 the rain dims to 25 % and the city\'s windows in frame to 20 % (one eased step, 0.6 s): the stage turned down for')
    print('   the older utility; 1:01.64 ("the electron stream") pulses leave the plant along its 3 corridors at 450 m/s; each block\'s windows and')
    print('   street lights come up pale blue-white as the current reaches it, block by block outward from the plant, the near quay blocks last (1:04.3);')
    print('   1:04.51 ("the token stream") the rain brightens back to 100 % over 0.6 s and warms the same blocks honey in the same order (1:04.9-1:06.4)')
    L = 2400.0   # m from the plant to the quay blocks along the north-east corridor
    print(f' the current front crosses {L:.0f} m to the quay blocks in {L/450:.1f} s; the warming front follows the same arrival map, 0.25 s per 100 m')

    print('\n== line 23 (1:07.61-1:12.56): scale from above the break ==')
    print(' the deck\'s hill gaps: three soft-edged openings over the uninhabited crest (x -4.0 to -7.0 km), 1.0-2.0 km across; beyond the west edge')
    print(' (25 km) the land to the horizon with its lit towns. Where they fall in the frame (24 mm, pitch -25, yaw from 18 to 0):')
    for t, z in ((70.05, 1400.0), (71.0, 1650.0), (71.46, 2000.0), (72.5, 3500.0), (73.53, 5300.0)):
        pit = -25.0
        for xg in (-4000.0, -7000.0):
            d = 700.0-xg
            ang = -np.degrees(np.arctan((z-1400.0)/d))
            print(f'  {t:5.2f} ({z:5.0f} m): a gap at x {xg/1000:+.0f} km on the deck top is {ypx(ang-pit, 24):5.0f} px from centre', end=';')
        print()
    print(' so from about 1:10.7 the gaps (and the lit hill village inside the nearest) sit in the upper half of the frame through "at this scale"')
