"""Revision 7: the stillness estimate on the v3 rules review's own measure (u10: the share of the frame whose pixels change
by less than 10 grey levels over a 2.0 s window), for every stretch revision 7 changes.
Run: python3 r7_stillness.py      (imports r7_c7_c9 and r7_c10, about 80 s)

Model (calibrated on animatic v3, r7_measure_v3.py part 1): a pixel changes by 10 levels or more within 2 s when
  - it lies on a surface carrying relief (luminance varying 6 % or more, about 15 levels, at 40-120 px: the plan's
    surface rule) and the image there moves 40 px or more in the window, or
  - an element changes there (a light grows, the tide's soft edge passes, a glow thickens, text forms).
Flat fills carry no relief and never change under a moving camera: that is why v3's night land (flat dark land, 1-2 %
lit) measured 77-80 % unchanged although the camera was moving. The estimate below reproduces that from v3's drawing
(land drawn flat) and then gives revision 7's, where the land carries relief (hill shading, river and coast lines, field
and forest tones) and the elements of the plan change on their schedules. The render's frame difference decides.
Gate: the v3 reviewer passed every window up to 0.83 (the board) by the client's wording ("no visible change for over 2 s")
and flagged the 0.70-0.83 stretches; revision 7 aims to keep every changed stretch under 0.70.
"""
import numpy as np
from common import *
import r7_c7_c9 as N
import r7_c10 as T

def img_speed(o1, o2, p1, p2, yaw, f1, f2, sy, dt, ground):
    """image speed (px/s) of the ground (or deck top) point seen at screen row sy"""
    fwd, right, up = cam_basis(p1, yaw)
    d = fwd+sy/540*10.125/f1*up; d /= np.linalg.norm(d)
    if d[2] >= 0: return 0.0
    s = (o1[2]-ground)/(-d[2]); P = o1+s*d
    _, y1, _ = project(o1, p1, yaw, f1, P); _, y2, _ = project(o2, p2, yaw, f2, P)
    x1, _, _ = project(o1, p1, yaw, f1, P); x2, _, _ = project(o2, p2, yaw, f2, P)
    return np.hypot(x2-x1, y2-y1)/dt

if __name__ == '__main__':
    deck, Rr = T.run(); t10, D10 = Rr[:, 0], Rr[:, 1]
    def cam10(t):
        i = int(np.argmin(abs(t10-t))); return T.M.cam_at(D10[i]), T.pitch7(0, t), T.focal_r7(t)
    def state(t):
        if t < 78.3:
            o, _ = N.B.cam(t); return o, N.B.pitch(t), N.B.yaw(t), N.B.focal(t)
        o, p, f = cam10(t); return o, p, 0.0, f
    print('== the night land, 1:14.4-1:23.6: camera image speed (px/s) at three rows, and the 2 s window estimate ==')
    print('   t      z km   centre  lower third  upper third')
    sp = {}
    for t in np.arange(74.4, 83.61, 0.2):
        o1, p1, y1, f1 = state(t); o2, p2, y2, f2 = state(t+0.05)
        g = 1400.0 if (t > 81.9 and o1[2] > 1500) else 0.0
        v = [img_speed(o1, o2, p1, p2, y1, f1, f2, sy, 0.05, g) for sy in (0, -300, 300)]
        sp[round(t, 1)] = v
        if abs(t*5-round(t*5)) < 1e-6 and round(t*10) % 4 == 0:
            print(f'  {t:6.2f} {o1[2]/1000:6.2f}  {v[0]:6.0f}   {v[1]:6.0f}      {v[2]:6.0f}')
    LAND = 0.62                                           # the land's share of the frame (sea and sky the rest), K9 framing
    BASE = 0.135                                          # fitted so the v3 drawing gives v3's measured 0.80 at 1:15.6-1:17.6
    def lights(t): return 0.01+0.11*S((t-75.85)/(78.6-75.85))            # lit share of the land, halos included
    def tide(t): return 0.30 if 74.63 <= t <= 76.2 else (0.30*(1-S((t-76.2)/0.4)) if t < 76.6 else 0.0)
    def honey(t): return 0.0 if t < 79.36 else 0.12*S((t-79.36)/3.04)
    print('\n   window        v3 drawing (flat land): est.   revision 7 (land with relief): est.   events in the window')
    worst = (0, 0)
    for t0 in np.arange(74.4, 81.61, 0.4):
        vs = [sp.get(round(x, 1), [0, 0, 0]) for x in np.arange(t0, t0+2.0, 0.2)]
        disp = np.median([np.median(v) for v in vs])*2.0                   # px moved in the window (median of the samples)
        cam_change = min(1.0, disp/40.0)
        grow = abs(lights(t0+2)-lights(t0))*LAND+abs(honey(t0+2)-honey(t0))*LAND+max(tide(x) for x in np.arange(t0, t0+2, 0.1))
        lit_moving = lights(t0)*LAND*cam_change
        v3 = 1-min(1.0, BASE+lit_moving+abs(lights(t0+2)-lights(t0))*LAND*0.4)   # v3: flat land, a 0.9 s growth, the limb band and dots
        relief = 0.85*LAND*cam_change                                        # textured land moving 40 px or more
        r7 = (1-relief)*(1-min(1.0, grow))*(1-lit_moving)*(1-BASE)
        ev = []
        if tide(t0) > 0 or tide(t0+1.9) > 0: ev.append('tide')
        if lights(t0+2)-lights(t0) > 0.001: ev.append('lights grow')
        if honey(t0+2)-honey(t0) > 0.001: ev.append('honey points')
        worst = max(worst, (r7, t0))
        print(f'   {t0:6.2f}-{t0+2:6.2f}         {v3:4.2f}                                {r7:4.2f}                       {", ".join(ev) or "-"}'
              f'   (camera moves {disp:4.0f} px)')
    print(f'  revision 7 worst window {worst[0]:.2f} unchanged at {worst[1]:.2f} (aim: under 0.70; v3 measured up to 0.80 at 1:15.6-1:19.0, and '
          'the same model with v3\'s flat land gives 0.79-0.86 there): the land must carry its relief, as every other surface does; the '
          'camera turns over at the top of the climb (1:17.6-1:18.6, under 25 px/s), and the light\'s growth runs on to 1:18.6 to cover it')

    print('\n== the board, lines 29-32 (1:37-1:51.6): v3 measured up to 0.83 unchanged (V3-09, rank 2) ==')
    T11 = np.array([96.4, 97.0, 98.1, 100.6, 103.6, 106.1, 109.0, 110.4, 111.5]); V11 = np.array([0, 0.03, 0.08, 0.30, 0.40, 0.20, 0.10, 0.08, 0])
    BOARD = 0.70                                          # the board's share of the frame at 5.5 m and 65 mm
    worst_b = (0, 0)
    for t0 in np.arange(97.0, 109.6, 0.5):
        disp = np.mean(np.interp(np.arange(t0, t0+2.0, 0.05), T11, V11))*2.0*pxpm(5.5, 65.0)
        v3b = 1-min(1.0, 0.17)                            # v3: a flat white board; the drawing events alone (about 17 % per 2 s)
        r7b = (1-0.85*BOARD*min(1.0, disp/40.0))*(1-0.17)
        worst_b = max(worst_b, (r7b, t0, disp))
    print(f'  with the board drawn flat (v3) the model gives {v3b:.2f}; with its ghosting carried over the whole board as relief '
          f'(erased writing at 6-10 % luminance, 40-120 px, as the plan has it, now a rule), the drift north moves it {worst_b[2]:.0f} px or more in '
          f'every 2 s window and the worst window comes to {worst_b[0]:.2f} (at {worst_b[1]:.1f})')
    print('\n== the paper and the rise (1:30.6-1:37.6; r7_c11.py) ==')
    print('  v3 measured one window over 0.70 (1:30.3-1:32.3: the frozen title). Revision 7 never stops: the centre moves 120-645 px/s from '
          '1:31.2 and the picture widens up to 1.04/s; the title read (1:30.75-1:31.95) drifts 120-295 px/s and shrinks, over the paper\'s '
          'grain and the lamp\'s pool (relief): estimate 0.35-0.55 unchanged in every 2 s window')
    print('\n== the seed and the film (1:57.5-2:08.0; r7_act4.py) ==')
    print('  v3: at most 0.43. Revision 7 keeps the pull-back\'s speeds, the motes, the seed growing and drifting, the front crossing the upper '
          'frame (its lit edge moving 25-180 px/s down the frame and the film\'s underside moving overhead at 1.0-1.3/s): estimate under 0.45')
    print('\n== the C3-C4 junction (0:33.5-0:37.5; r7_act1.py) ==')
    print('  v3: at most 0.46 (but 0 px/s for 1.4 s). Revision 7: the face moves 76-529 px/s throughout; estimate under 0.40')
    print('\n== the rooms (0:43-0:53; r7_rooms.py) and line 8 (0:21.8-0:27.6) ==')
    print('  unchanged in kind from v3 (at most 0.54 there); the rings, the pages and the truck add motion; line 8\'s rise now runs '
          '0:21.8-0:25.3 under the truck (all 16 grid cells active as in revision 6)')
