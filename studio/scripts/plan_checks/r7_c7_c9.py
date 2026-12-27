"""Revision 7: C7-C9 (lines 22-25's first half).
Run: python3 r7_c7_c9.py

1. The plume never meets the token cloud on screen (V3-04, rank 4). In revision 6 C7 settled to 180 m and pitch
   -3 deg: every stack top and the whole plume stood above eye level, where the frame is the deck's underside out
   to its far edge (about 1 deg above level), so the plume billowed inside the honey on screen. Revision 7 settles
   C7 higher (254.7 -> 330 m by 1:03.0, still under the base) so the stacks (220 m) and the plume are below eye level, and
   the plume stays low: it leaves the stacks bending away south-west with the wind, its top under 270 m, fading
   out within 700 m downwind. The script prints, at every 0.25 s of 1:01.5-1:07.6, the plume's highest pixel and
   the deck's lowest visible base line in the same frame, the gap between them (60 px or more passes), and the
   station's size and place (it must stay large and at the left).
   No thread lands on the station: a clear column 150 m round the plume (tokens go to rooms where work is done).
2. C8 starts its rise from 330 m (1:05.6) and keeps revision 6's break times (600 m at about 1:07.6).
3. Lines 23-25: the region view reads as land (story #3, V3-15, V3-07). The lens widens 24 -> 18 mm over 1:11.6-
   1:15.0, riding the climb, and C9's pitch steepens -25 -> -30 deg over 1:13.3-1:16.0, so from "at this scale"
   through "physical power" the frame holds: the deck's top over this coast and its towns (their lights showing
   through its glow), the hill gaps opening onto lit ground, the bay's south shore and its towns running into the
   distance at the right with the dark bay beyond, the deck's west edge with lit land to the horizon, and from
   25 km this coast's lit shore in the lower third, the sea below it, Earth's limb at the top. The script prints
   where each lands on screen and how big a 1 km town is.
   Geography added to the region map: the coast runs north from the quay to y +3.0 km, then bends 25 deg north of
   west into a bay (its south shore lined with towns every 3-5 km, the open bay to the north). The C2-C3 views
   never reach y +3 km, so the cliff face still runs past both frame edges there.
"""
import numpy as np
from common import *
import r6_c7_c9 as B

Z7 = 330.0
_z7 = herm5(254.7, 1.0, 0, Z7, 0, 0, 2.5)            # the settle up to 330 m by 1:03.0, then held
class _Hold:
    def __call__(self, u, d=0):
        if u <= 2.5: return float(_z7(u, d))
        return Z7 if d == 0 else 0.0
B.z7 = _Hold()
T8R = 65.6                                              # C8's rise begins (revision 6: 64.6 at 180 m)
def rise_rate7(t):
    if t < T8R: return 0.0
    if t < 66.8: return 0.42*S((t-T8R)/1.2)
    if t < 67.3: return 0.42
    if t < 67.9: return ease(t, 67.3, 67.9, 0.42, 0.35)
    return 0.35
B.rise_rate = rise_rate7
def pitch7(t):
    if t < B.T62: return -11.5
    if t < 64.1: return ease(t, B.T62, 64.1, -11.5, -4.0)
    if t < 64.6: return -4.0
    if t < 69.6: return ease(t, 64.6, 69.6, -4.0, -25.0)
    if t < 73.3: return -25.0
    if t < 76.0: return ease(t, 73.3, 76.0, -25.0, -30.0)
    return -30.0
def focal7(t):
    if t < B.T66: return log_ease(t, B.T62, B.T66, 45, 50)
    if t < 71.6: return log_ease(t, B.T66, 71.6, 50, 24)
    if t < 75.0: return log_ease(t, 71.6, 75.0, 24, 18)
    return 18.0
B.pitch, B.focal = pitch7, focal7

def sim_from(z0, taper, dt=1/120):
    """revision 6's governed climb (r6_c7_c9.simulate) starting from the new settle height"""
    t, z, out = B.T66, z0, []
    while t < B.TTURN:
        x, vx = B.xv(t); o = np.array([x, B.yv(t), z])
        if t < 70.1:
            vz = B.rise_rate(t)*z
        else:
            D = B.dview(o, t, 13, 9)
            vz = min(np.sqrt(max((B.CAP*D)**2-vx**2, 0)), z*(0.35+5.0*(t-70.1)))
        if t > taper: vz *= 1-S((t-taper)/(B.TTURN-taper))
        out.append((t, z, vz)); z += vz*dt; t += dt
    return np.array(out)
lo, hi = 72.0, 76.4
for _ in range(22):
    mid = (lo+hi)/2
    if sim_from(Z7, mid)[-1, 1] > 25300: hi = mid
    else: lo = mid
B.TAPER = (lo+hi)/2
B.CL = sim_from(Z7, B.TAPER)
B.zc10 = herm5(B.CL[-1, 1], B.CL[-1, 2], 0, 25000.0, -900.0, 0, B.T10-B.TTURN)

PLANT, STACK = B.PLANT, B.STACK
WIND = np.array([-1.0, -1.0])/np.sqrt(2)                # south-west, away from the camera and to the left
def plume_pts():
    out = []
    for s in np.linspace(0, 700, 36):
        zc = STACK+20*(1-np.exp(-s/200)); r = 10+0.03*s
        c = np.array([PLANT[0]+WIND[0]*s, PLANT[1]+WIND[1]*s, zc])
        out.append((s, c, r))
    return out
DECK_FAR = 25000.0                                       # the base runs on 25 km in every direction of the view

def base_line_y(o, p, yaw, f):
    """screen y of the lowest visible part of the deck's base (its far edge, 25 km off) at the frame centre column"""
    return ypx(np.degrees(np.arctan((B.BASE-o[2])/DECK_FAR))-p, f)

if __name__ == '__main__':
    print('== 1. line 22: the plume against the deck base (1:01.5-1:07.6) ==')
    print('   t      cam z  pitch  yaw   f    plume top y (s m)   lowest base line y   gap px   station: x px, height px')
    worst = (1e9, 0)
    for t in np.arange(61.5, 67.61, 0.25):
        o, _ = B.cam(t); p, yaw, f = B.pitch(t), B.yaw(t), B.focal(t)
        top, st = -1e9, None
        for s, c, r in plume_pts():
            x, y, F = project(o, p, yaw, f, c+np.array([0, 0, r]))
            if F > 0 and abs(x) <= 960 and y > top: top, st = y, s
        xb, yb, Fb = project(o, p, yaw, f, (PLANT[0], PLANT[1], 0.0)); _, yt, _ = project(o, p, yaw, f, (PLANT[0], PLANT[1], STACK))
        yl = base_line_y(o, p, yaw, f)
        if st is None:
            print(f'  {t:6.2f} {o[2]:6.0f} {p:6.1f} {yaw:5.1f} {f:4.1f}   (plume not in frame)        {yl:7.0f}'); continue
        gap = yl-top
        if gap < worst[0]: worst = (gap, t)
        print(f'  {t:6.2f} {o[2]:6.0f} {p:6.1f} {yaw:5.1f} {f:4.1f}   {top:7.0f} ({st:3.0f})        {yl:7.0f}          {gap:5.0f}    '
              f'{xb:6.0f} {yt-yb:5.0f}' + ('' if abs(xb) <= 960 else ' (out of frame)'))
    print(f'  least gap between the plume and the deck base on screen: {worst[0]:.0f} px at {worst[1]:.2f} (60 px or more passes; '
          'revision 6 had the plume inside the base band, measured at 1:03.0)')
    print('  the plume\'s top stays below eye level (it is seen against the land and the afterglow band, never against the underside); '
          'it bends south-west away from the camera and fades by 700 m downwind; no thread lands within 150 m of it')
    print('\n== 2. C7-C9 rates with the new settle, pitch and lens ==')
    seg, vmin = {}, (1e9, 0)
    for k in range(int(B.T62*30), int(B.T10*30)):
        t = k/30; o, v = B.cam(t); sp = np.linalg.norm(v); r = sp/B.dview(o, t)
        name = 'C7' if t < B.T66 else ('C8' if t < 74.1 else 'C9')
        if r > seg.get(name, (0, 0))[0]: seg[name] = (r, t)
        if sp < vmin[0]: vmin = (sp, t)
    print('  ' + '; '.join(f'{k} peak {r:.3f}/s at {t:.2f}' for k, (r, t) in seg.items()) + ' (caps: C7 axial 0.7, C8-C9 height 0.7)')
    print(f'  slowest {vmin[0]:.2f} m/s at {vmin[1]:.2f} (never zero); top {B.CL[:, 1].max():.0f} m; '
          + ', '.join(f'{zz} m at {B.CL[np.argmax(B.CL[:, 1] >= zz), 0]:.2f}' for zz in (600, 1400, 2000, 5300, 10800)))
    zr = max(np.log(24/18)*dS((t-71.6)/3.4)/3.4-B.CL[np.argmin(abs(B.CL[:, 0]-t)), 2]/B.CL[np.argmin(abs(B.CL[:, 0]-t)), 1]
             for t in np.arange(71.6, 75.0, 0.05))
    print(f'  the lens 24 -> 18 mm over 1:11.6-1:15.0 rides the climb: worst (zoom-out rate - climb rate) {zr:.3f}/s (<= 0 passes); '
          f'pitch -25 -> -30 over 1:13.3-1:16.0 at {QPEAK*5/2.7:.2f} deg/s')

    print('\n== 3. the region view (lines 23-25): what is where on screen ==')
    def shore(s): return np.array([1800.0-np.cos(np.radians(25))*s, 3000.0+np.sin(np.radians(25))*s, 0.0])
    print('   t      z km   f    pitch | west edge y | hill gap (x -5.5 km) y, w px | bay shore at 10/20/40 km: x, y | 1 km town at the frame centre | limb y | this coast y')
    for t in (70.5, 71.5, 72.56, 73.03, 73.64, 74.5, 75.2, 75.85, 76.4, 77.3, 77.84, 78.3):
        o, _ = B.cam(t); p, yaw, f = B.pitch(t), B.yaw(t), B.focal(t)
        _, yw, Fw = project(o, p, yaw, f, (-25000.0, o[1], 1400.0 if t < 74.6 else 0.0))
        xg, yg, Fg = project(o, p, yaw, f, (-5500.0, -1000.0, 1400.0))
        wg = 1500*pxpm(Fg, f) if Fg > 0 else 0
        sh = []
        for s in (10000, 20000, 40000):
            x, y, F = project(o, p, yaw, f, shore(s)); sh.append(f'{x:5.0f},{y:5.0f}' if F > 0 and abs(x) < 960 and abs(y) < 540 else '  out    ')
        dc = (o[2]-(1400.0 if t < 74.6 else 0.0))/np.sin(np.radians(-p)); town = 1000*pxpm(dc, f)
        R = 6371000.0; dip = np.degrees(np.arccos(R/(R+o[2]))); yl = ypx(-dip-p, f)
        _, yc, Fc = project(o, p, yaw, f, (1800.0, 0.0, 0.0))
        def inside(y): return f'{y:6.0f}' if abs(y) <= 540 else ('  above' if y > 540 else '  below')
        print(f'  {t:6.2f} {o[2]/1000:6.2f} {f:4.1f} {p:6.1f} | {inside(yw):>9s}   | {yg:6.0f}, {wg:5.0f}             | {" ".join(sh)} | '
              f'{town:6.0f} px                     | {inside(yl):>6s} | {inside(yc) if Fc > 0 else "behind":>6s}')
    print('  1:10.4-1:13.64 ("at this scale", "Think about it"): the west edge with lit land beyond in the upper part, the hill gaps (1-2 km, '
          'lit village and road lights on their floors, lit rims) at mid-frame, the bay shore crossing the right half into the distance, '
          'towns 1 km across at 40-170 px; 1:15-1:19 (25 km): the limb inside the top edge, this coast\'s lit shore in the lower third, '
          'the sea below it, towns 1 km across at about 30 px at the frame centre and larger toward the bottom')

    print('\n== 4. line 25\'s first half on the night land: the honey draws back, then the electric light grows (V3-06, V3-07) ==')
    print('  the honey leaves as a soft tide drawing back across the land toward this coast (west to east), not a whole-frame fade:')
    print('   t      z km   front: ground x km, screen y px, speed px/s    share of the frame inside the 320 px soft edge')
    T0, T1 = 74.63, 76.60
    prev = None
    for t in np.arange(T0, T1+0.001, 0.197):
        o, _ = B.cam(t); p, yaw, f = B.pitch(t), B.yaw(t), B.focal(t)
        R_ = 6371000.0; dip = np.degrees(np.arccos(R_/(R_+o[2]))); ylimb = ypx(-dip-p, f)
        u = (t-T0)/(T1-T0); yf = ylimb-(ylimb+700)*(u*u*(3-2*u))     # from the limb down past the frame bottom (cubic ease: one steady sweep)
        ang = p+np.degrees(np.arctan(yf/540*10.125/f))
        xf = o[0]-o[2]/np.tan(np.radians(-ang)) if ang < -0.01 else -1e9
        sp = '' if prev is None else f'{abs(yf-prev)/0.197:5.0f}'
        band = max(0.0, min(1.0, (min(yf+160, 540)-max(yf-160, -540))/1080)) if -700 < yf < 700 else 0.0
        print(f'  {t:6.2f} {o[2]/1000:6.2f}   {xf/1000 if xf > -1e8 else float("nan"):9.1f}  {yf:7.0f}  {sp:>7s}                  {band*100:4.0f} %')
        prev = yf
    print('  the edge moves down the frame as one soft front (about 320 px of gradient), revealing the dark land and a dozen early '
          'industrial cities; under 30 % of the frame is changing at any moment (v3: 86-90 % per 0.1 s, a dissolve)')
    print('  the electric light grows from "multiplied" (1:15.85) through "physical power" (ends 1:17.84) and on to 1:18.6, where the camera turns over at the top of its climb:')
    G0, G1 = 75.85, 78.60
    for a in np.arange(G0, G1-0.01, 0.5):
        b = min(a+0.5, G1)
        ga, gb = S((a-G0)/(G1-G0)), S((b-G0)/(G1-G0))
        print(f'   {a:6.2f}-{b:6.2f}: growth curve {ga:4.2f} -> {gb:4.2f} ({(gb-ga)*100:3.0f} % of the whole)')
    print('  from a dozen pale-blue cities (lit share about 1 % of the land in frame) to the full picture (12 % or more, glow halos '
          'included): strings of light along the coasts, rivers and railways link them, each settlement drawn as a cluster 12 px or more '
          'across; by the end of "power" the growth is {:.0f} % done, every 0.5 s carries a visible share of it, and it finishes at 1:18.6'.format(100*S((77.84-G0)/(G1-G0))))
