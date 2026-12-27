"""Revision 7, lines 34-36: the newborn cloud that can never read as a mushroom cloud (V3-01, rank 4; story #1), and the
film that spreads as a ceiling in view instead of wiping the frame (V3-02, rank 4; story #4).
Run: python3 r7_act4.py

Why v3 read as a mushroom cloud: a solid column of honey light from one roof, a domed cap centred on it, straight
above the building, held level over the roofs against the horizon. Revision 7 removes every one of those:
  - no column: the light leaves the roof as MOTES (the same vocabulary as line 2's rising words): small points of
    honey light, 6-14 px, at least three of their own widths apart, rising from the 2017 roof and its lit windows
    1:57.5-2:00.2, faster as they climb (speed in proportion to height, like the words), and leaning 35 deg to the
    north-east with the wind, so their paths fan out and curve right on screen; the stream thins to nothing by 2:00.2
    (so it is never a stem under the cloud);
  - the seed gathers where the motes gather, up the wind's line from the roof: 14 m north of the building when it is born,
    then along that 35 deg line (north offset 14 m + 0.7 x its height over the roof), so on screen it sits up and to the
    right of the building, never above it;
  - it forms flat-based and wider than tall (width = 2.5 x height at birth, 3 x by 2:01.5), soft-edged, and it keeps
    drifting north-east and widening as it forms; it rises in step with the pull-back so it holds about 350 px above the
    frame centre in open sky (its base about 250 px up), and when the film spreads from it, it stays the film's billowed head
    (300 m tall, 1.2 km or more wide), so the young cloud is still in view behind the ceiling's front;
  - the camera crabs north as it pulls back (from 1:59.6, once the window no longer needs centring; 0.12 x its distance,
    eased to 90 m at most), so the building
    sits left of the frame centre and the seed right of it, and pitches only to -5.5 deg, so the seed sits in open sky
    well above the horizon band, never on it.
Why the film wiped the frame: C13 rose to 1,000 m while the film spread at 600 m, so its front passed under the lens.
Revision 7 keeps C13's pull-back distances (so its speeds are unchanged) but changes its height: it climbs like 25 deg
over the old-town roofs only to 300-360 m, runs on under the film's height over the city, and climbs to 1,000 m only once
it is out over the sea, east of the cliff line, where there is no film above it. The film's front is one cubic ease
from the seed to the cliff line (2:02.8-2:05.3), always 800 m or more west of the camera, so it stays in view as a lit
edge moving across the upper frame: a ceiling forming over the roofs, its threads hanging to them, the city below, the
seed's billowed heads still showing above the film behind the front.
"""
import numpy as np
from common import *
import r6_cams as C
import r6_act4 as A6
from r6_act1 import thick, SWELL as SW1

XW, YW, ZW, ROOF = -700.0, 83.0, 8.5, 12.0
XB = XW-4.0                                   # the 2017 building's roof centre (x)
LEAN = 0.7                                    # the wind's line: north offset / height (35 deg)
FILM0, FILM1, CLIFF = 122.8, 125.3, 1850.0

def dcam(t): return A6.dcam(t)
def cam(t):
    """revision 7: C12/C13 positions (x from the pull-back distance as revision 6, y crabbed north, z capped under the film)"""
    d = dcam(t); x = XW+d
    c = 0.12*d; c = c if c <= 60.0 else 60.0+30.0*(1.0-np.exp(-(c-60.0)/30.0))     # the crab, eased to 90 m at most
    y = YW+c*S((t-119.56)/1.2)
    zc = A6.campos(t)[2] if t < 120.41 else ZW+d*np.tan(np.radians(25))       # revision 6's 25 deg climb
    z = zc if zc <= 300.0 else 300.0+60.0*(1.0-np.exp(-(zc-300.0)/60.0))          # eased into a level run under 360 m
    if t >= 123.6: z = z+(1000.0-z)*S((t-123.6)/2.4)                                 # out over the sea: up to line 5's height
    return np.array([x, y, z])
def pitch(t):
    if t < 119.0: return -4.0
    if t < 120.6: return ease(t, 119.0, 120.6, -4.0, -5.5)
    if t < 121.2: return -5.5
    if t < 123.6: return ease(t, 121.2, 123.6, -5.5, 3.0)
    if t < 124.4: return 3.0
    return ease(t, 124.4, 126.0, 3.0, 0.0)
def focal(t):
    if t < 117.5: return log_ease(t, 114.5, 117.5, 65.0, 28.0)
    return log_ease(t, 120.0, 122.0, 28.0, 24.0)
SEED_T0 = 118.4
Y_SEED = 250.0                                 # the seed's flat base on screen, px above the frame centre (open sky)
def _seed_H_raw(t):
    o = cam(t); p = pitch(t); f = focal(t)
    phi = p+np.degrees(np.arctan(Y_SEED/540*10.125/f))
    dist = o[0]-XB
    return max(ROOF+6.0, o[2]+dist*np.tan(np.radians(phi)))
_ST = np.arange(SEED_T0, FILM0+1e-9, 0.01)
_SH = np.maximum.accumulate([min(_seed_H_raw(x), 600.0) for x in _ST]); _SH[-1] = 600.0
def seed(t):
    """the seed: base height (held so its centre sits about 350 px above the frame centre, never sinking), centre (x, y)
    up the wind's line from the roof, width and height (m)"""
    if t < SEED_T0: return None
    H = float(np.interp(t, _ST, _SH)) if t < FILM0 else 600.0
    W2H = 2.5+0.5*S((t-SEED_T0)/3.1)
    h = 6.0+0.18*(H-ROOF)                       # its own height: 6 m at birth, 112 m at 600 m
    if t >= FILM0: h = 112.0+188.0*S((t-FILM0)/1.0)   # as the film spreads from it, it stays its billowed head (300 m)
    w = W2H*h if t < FILM0 else max(W2H*h, 1200.0)
    return H, np.array([XB+0.15*(H-ROOF), YW+14.0+LEAN*(H-ROOF)]), w, h
def film_front(t):
    if t < FILM0: return None
    u = (t-FILM0)/(FILM1-FILM0); u = min(max(u, 0), 1)
    return XB+(CLIFF-XB)*u*u*(3-2*u)

if __name__ == '__main__':
    print('== 1. the motes and the seed (1:57.5-2:02.8): never a column, never a cap on a stem ==')
    print('   t      cam d m  cam z  pitch  f    building x,y px | seed: base m, centre x,y px, w x h px, w/h | base over horizon px | seed off the building\'s vertical')
    worst_off, worst_hz = 1e9, 1e9
    for t in np.arange(118.4, 122.81, 0.3):
        o = cam(t); p = pitch(t); f = focal(t)
        bx, by, _ = project(o, p, 0, f, (XB, YW, ROOF))
        H, c, w, h = seed(t)
        sx, sy, F = project(o, p, 0, f, (c[0], c[1], H+h/2))
        _, sb, _ = project(o, p, 0, f, (c[0], c[1], H))
        wpx, hpx = w*pxpm(F, f), h*pxpm(F, f)
        hz = ypx(-p, f)                                   # the horizon line on screen
        off = abs(sx-bx)-wpx/2                            # gap between the seed's side and the building's vertical
        infr = abs(sx) < 960 and abs(sy) < 540
        if infr: worst_off = min(worst_off, off); worst_hz = min(worst_hz, sb-hz)
        print(f'  {t:6.2f} {dcam(t):7.0f} {o[2]:6.0f} {p:5.1f} {f:4.0f}   {bx:6.0f},{by:6.0f}   |  {H:5.0f}  {sx:6.0f},{sy:6.0f}  {wpx:5.0f} x {hpx:4.0f}  {w/h:3.1f} |'
              f'   {sb-hz:6.0f}             | {off:6.0f} px' + ('' if infr else '  (seed above the frame: born out of view, the motes rising to it)'))
    print(f'  while it is in frame the seed\'s near (left) side stays at least {worst_off:.0f} px right of the building\'s vertical and its base at least '
          f'{worst_hz:.0f} px above the horizon line: no stem-and-cap, no cap on the skyline; wider than tall throughout')
    print('  the motes: 6-14 px points, three widths apart or more, released 1:57.5-2:00.2 from the roof and the two lit windows, rising '
          'in proportion to height along paths leaning 35 deg north-east (a fan opening up to the right), thinning to none by 2:00.2; '
          'from 1:58.4 they end in the seed; no continuous light connects the roof to the cloud after 2:00.2')

    print('\n== 2. the film as a ceiling forming (2:02.8-2:05.3) and the climb over the sea ==')
    print('   t      cam x m   z m  pitch | front x m  gap m | front edge y px (in frame)  ceiling band px | seed heads above the front edge | city in the lower frame')
    gmin, ok_front = 1e9, True
    for t in np.arange(122.8, 125.51, 0.25):
        o = cam(t); p = pitch(t); f = focal(t); xf = film_front(t)
        gap = o[0]-xf
        _, yf, _ = project(o, p, 0, f, (xf, o[1], 600.0))
        _, yfar, _ = project(o, p, 0, f, (XB-1500, o[1], 600.0))       # the film's far part, back over the seed
        band = (yf-yfar) if o[2] < 600 else 0.0
        H, c, w, h = seed(t)
        _, ysh, _ = project(o, p, 0, f, (c[0], c[1], 600.0+h))
        heads = 'yes' if (o[2] < 600 and ysh > yf) else ('-' if o[2] >= 600 else 'no')
        _, yground, _ = project(o, p, 0, f, (o[0]-1500, o[1], 0.0))
        inf = -540 <= yf <= 540
        if t < 125.3: gmin = min(gmin, gap); ok_front &= inf
        print(f'  {t:6.2f} {o[0]:7.0f} {o[2]:6.0f} {p:5.1f} | {xf:7.0f} {gap:6.0f} | {yf:6.0f} ({"yes" if inf else "NO"})                {band:5.0f}       |   {heads:3s}'
              f'                          | {"yes" if yground < 0 else "no"}')
    print(f'  the front stays in frame through the spread: {ok_front}; at least {gmin:.0f} m west of the camera; the camera crosses 600 m at '
          f'{next(t for t in np.arange(123.6, 126.0, 0.01) if cam(t)[2] >= 600):.2f}, x {cam(next(t for t in np.arange(123.6, 126.0, 0.01) if cam(t)[2] >= 600))[0]:.0f} m '
          f'(east of the cliff line {CLIFF:.0f} m: no film above it), and is level at 1,000 m by 2:06.0 for the swell')
    # rates: camera speed / nearest surface (ground at the bottom ray, the film front, the sea)
    worst = (0, 0)
    for t in np.arange(120.41, 126.0, 0.05):
        o, o2 = cam(t), cam(t+0.01); v = np.linalg.norm(o2-o)/0.01; vz = (o2[2]-o[2])/0.01
        p = pitch(t); f = focal(t)
        bot = np.radians(-(p-halfv(f)))
        dg = o[2]/np.sin(bot) if bot > 0 else 1e9
        xf = film_front(t)
        df = np.hypot(o[0]-xf, 600.0-o[2]) if xf is not None and o[0] > xf else 1e9
        r = v/min(dg, df)
        if r > worst[0]: worst = (r, t, v, min(dg, df), vz)
    print(f'  peak speed / nearest surface in view {worst[0]:.2f}/s at {worst[1]:.2f} ({worst[2]:.0f} m/s against {worst[3]:.0f} m; cap 1.4, C12-C13 tracking class); '
          f'the climb over the sea peaks {max((cam(t+0.01)[2]-cam(t)[2])/0.01 for t in np.arange(123.6, 126.0, 0.01)):.0f} m/s = '
          f'{max((cam(t+0.01)[2]-cam(t)[2])/0.01/(cam(t)[2]/np.sin(np.radians(halfv(focal(t))-pitch(t)))) for t in np.arange(123.6, 126.0, 0.01)):.2f}/s '
          'against the sea at the frame bottom (height cap 0.7)')
    pr = max(abs(pitch(t+0.01)-pitch(t))/0.01 for t in np.arange(118.0, 126.5, 0.01))
    print(f'  pitch rate at most {pr:.2f} deg/s (cap 10); the crab north peaks {max(abs(cam(t+0.01)[1]-cam(t)[1])/0.01 for t in np.arange(119.0, 126.0, 0.01)):.0f} m/s')
    print('  the swell (2:05.3-2:07.6) grows from the film by line 5\'s curve and drawing model, seen side-on from 1,076 m off the cliff; '
          f'largest per-frame step of a deck edge {max(abs(thick(t+1/30)-thick(t)) for t in np.arange(SW1[0], SW1[1], 1/30))*pxpm(1076, 24):.0f} px')
    shown = []
    for t in np.arange(120.4, 127.0, 0.1):
        o = cam(t); p = pitch(t); f = focal(t)
        if o[2] >= 600.0: continue                       # above the film: the station (220 m) is hidden under the opaque sheet
        for zz in (0.0, 110.0, 220.0):
            x, y, F = project(o, p, 0, f, (-500.0, -1100.0, zz))
            if F > 0 and abs(x) <= 960 and abs(y) <= 540:
                shown.append((t, x, y, F, 220.0*pxpm(F, f))); break
    if shown:
        print(f'  the power station: while the camera is under the film it is in frame {shown[0][0]:.1f}-{shown[-1][0]:.1f} at the left edge '
              f'(x {shown[0][1]:.0f} to {shown[-1][1]:.0f} px, y {shown[0][2]:.0f} to {shown[-1][2]:.0f} px, {shown[0][3]/1000:.1f}-{shown[-1][3]/1000:.1f} km, '
              f'stacks {shown[-1][4]:.0f}-{shown[0][4]:.0f} px): unlit, no plume, far level of detail, at the land\'s tone under the film\'s shadow '
              '(under 1.5:1 against the land behind it), well below the film\'s front on screen; above the film (from 2:04.64) it is hidden under it')
    print('\n== 3. "river" (2:19.66-2:25.4): 4.5:1 everywhere (V3-21, measured 3.22:1 where threads pass behind it) ==')
    cream, under = 0.80, 0.13
    print(f'  cream (luminance {cream:.2f}, measured in v3) on the shaded underside held at {under:.2f} or less by the mist cap: {(cream+0.05)/(under+0.05):.2f}:1')
    thread = 0.30
    print(f'  a rain thread is about {thread:.2f} (v3\'s ring measure behind "river": 0.19-0.21): {(cream+0.05)/(thread+0.05):.2f}:1, so no thread may pass '
          'behind the word: the clear zone the hero line has (no thread, bead or rising word inside the word\'s box plus one em on screen, '
          'culled, not faded) now holds for "river" from "turn" to the fade; the threads either side stay 1 em or more from its letters')
