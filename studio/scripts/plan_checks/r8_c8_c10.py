"""Revision 8: lines 23-25 (story #1 and #4, V4-08, V4-12): the region view, the night land and the cognitive half.

Run: python3 r8_c8_c10.py            (output: out_rev8/r8_c8_c10.txt)

Revision 8's pitch from the break to the 2017 window is one curve that never holds (r8_camstop R8-C9):
  -25 deg held through the break to 1:10.0 -> -20 deg at 1:11.8 (it lifts toward the horizon as the camera clears the
  deck top, so the lit land beyond the west edge comes down into the upper frame) -> -31 deg at 1:17.6, still turning
  at -0.9 deg/s (K9) -> -42 deg at 1:22.6;
and the second widening, 24 -> 18 mm, rides the climb over 1:11.6-1:13.3 (was 1:11.6-1:15.0).
Printed:
1. the region view 1:10.4-1:14.6: where the horizon, the deck's west edge (25 km inland), the hill gap (x -5.5 km),
   the bay's south shore at 10, 20 and 40 km and this coast sit on screen; a 1 km town at the frame centre; the share
   of the frame below the horizon (all of it lit land or the deck's translucent glow over lit land, revision 8);
2. the cognitive half 1:19.36-1:22.65 with revision 8's schedule: the deck top's cover, the break's place and size on
   screen (its centre below the frame centre, never a point the frame is centred on), a 1 km town's size;
3. the camera-stop check of the new pitch (as r8_camstop: image speed from the camera's rotation and climb).
"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'boards'))
from common import S, herm5, project, log_ease
import campath as CP

OUT = os.path.join(HERE, 'out_rev8', 'r8_c8_c10.txt')
LOG = []
def say(s=''): print(s); LOG.append(s)
def mmss(t): m = int(t//60); return f'{m}:{t-60*m:05.2f}'

_a = herm5(-25.0, 0.0, 0.0, -20.0, 0.0, 0.0, 71.8-70.0)
_b = herm5(-20.0, 0.0, 0.0, -31.0, -0.9, 0.0, 77.6-71.8)
_c = herm5(-31.0, -0.9, 0.0, -42.0, 0.0, 0.0, 82.6-77.6)
def pitch8(t):
    if t < 70.0: return None
    if t < 71.8: return float(_a(t-70.0))
    if t < 77.6: return float(_b(t-71.8))
    if t < 82.6: return float(_c(t-77.6))
    return None
def focal8(t):
    if 71.6 <= t < 73.3: return float(log_ease(t, 71.6, 73.3, 24.0, 18.0))
    if 73.3 <= t < 80.2: return 18.0
    return None
def cam8(t):
    o, p, y, f = CP.cam_at(t)
    q = pitch8(t); g = focal8(t)
    return o, (p if q is None else q), y, (f if g is None else g)

def shore(s): return np.array([1800.0-np.cos(np.radians(25))*s, 3000.0+np.sin(np.radians(25))*s, 0.0])
def ang_y(o, p, f, P):
    x, y, F = project(o, p, 0.0, f, P)
    return (x, y) if F > 0 else (np.nan, np.nan)

def main():
    say('Revision 8: lines 23-25 (r8_c8_c10.py)\n')
    say('1. the region view (C8-C9)')
    say('   t       z km   f mm  pitch | horizon y | west edge y | hill gap y | bay shore 10/20/40 km (x, y) | this coast y | 1 km town px | sky share')
    for t in (70.4, 71.0, 71.6, 72.0, 72.56, 73.03, 73.64, 74.0, 74.41, 74.63, 75.0):
        for camf, tag in ((CP.cam_at, 'r7'), (cam8, 'r8')):
            o, p, _, f = camf(t)
            z = o[2]
            dip = np.degrees(np.sqrt(2*z/6371000.0))
            hz = np.tan(np.radians(-dip-p))*f/10.125*540
            we = ang_y(o, p, f, (-25000.0, o[1], 1400.0))[1]
            hg = ang_y(o, p, f, (-5500.0, o[1], 1400.0))[1]
            sh = []
            for s in (10000.0, 20000.0, 40000.0):
                x, y = ang_y(o, p, f, shore(s))
                sh.append(f'{x:5.0f},{y:5.0f}' if abs(x) < 960 and abs(y) < 540 else '   out   ')
            co = ang_y(o, p, f, (1850.0, o[1], 0.0))[1]
            d = np.linalg.norm(np.array([o[0], o[1], o[2]]) - np.array([o[0] - (z/np.tan(np.radians(-p))), o[1], 0.0]))
            town = 1000.0*f/20.25*1080/max(d, 1.0)
            below = min(max((540 - hz)/1080, 0), 1)*100 if np.isfinite(hz) else 0
            say(f'   {tag} {mmss(t)} {z/1000:5.1f} {f:5.1f} {p:6.1f} | {hz:+6.0f}   | {we:+6.0f}     | {hg:+6.0f}    | {" / ".join(sh)} | {co:+6.0f} | {town:6.0f} | {below:3.0f} %')
    say('   (y is px above the frame centre; title-safe +-486; the frame edge 540)')
    say('\n2. the cognitive half (C10), revision 8\'s schedule')
    cover = lambda t: 0.6*S((t-81.0)/1.4) if t > 81.0 else 0.0
    say('   honey_strength (the points inside the town lights): from "cognitive" (1:19.36), every lit place at once, densest first, '
        'growing to 1:22.4; honey_cover (the deck top building in place from them): 0 until 1:21.0, then one ease to 0.6 at 1:22.4')
    say('   t       z km  f mm  pitch | cover | break centre x, y px | rim width px | 1 km town at the break px')
    for t in (79.36, 79.8, 80.3, 80.8, 81.0, 81.4, 81.8, 82.2, 82.4, 82.65):
        o, p, _, f = cam8(t)
        bx, by, F = project(o, p, 0.0, f, (300.0, 0.0, 1400.0))
        e1 = project(o, p, 0.0, f, (300.0, -1050.0, 1400.0))[0]; e2 = project(o, p, 0.0, f, (300.0, 1050.0, 1400.0))[0]
        t1 = project(o, p, 0.0, f, (-700.0, -500.0, 0.0))[0]; t2 = project(o, p, 0.0, f, (-700.0, 500.0, 0.0))[0]
        say(f'   {mmss(t)} {o[2]/1000:5.1f} {f:5.1f} {p:6.1f} | {cover(t):4.2f} | {bx:+6.0f}, {by:+6.0f}          | {abs(e2-e1):7.0f}      | {abs(t2-t1):6.0f}')
    say('   the night land with honey growing inside its lights holds from 1:19.36 to 1:21.4 (2.0 s) with cover 0.15 or less;')
    say('   the deck top thickens in place 1:21.0-1:22.4 out of those lights; the break shows as a soft valley from about 1:21.6,')
    say('   below the frame centre, the old town lit under its far (upper) wall and the meadows and river dark on its floor.')
    with open(OUT, 'w') as fh:
        fh.write('\n'.join(LOG)+'\n')

if __name__ == '__main__':
    main()
