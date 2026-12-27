"""Revision 8: the five roof crossings (V4-13), slowed by clearance (shot plan §2.5 "Roof crossings", §3 C4, C6, C14).

Run: python3 r8_roofs.py              (output: out_rev8/r8_roofs.txt)

Each crossing is the camera passing the height of her block's parapet (x +1,650.7 m, z 25.5 m): the roof slab and the
facade below it sweep the frame. The sweep's angular rate is the camera's vertical speed over its horizontal distance
from the parapet, so the plan slows it by distance: the camera passes the parapet's height farther out, and makes up
the distance after (or before) the crossing with a push (or pull-back) along its own axis, which only scales the
picture. Measured here on revision 7's camera (campath.cam_at) and on revision 8's:
- the parapet line's peak screen speed (px/s at 1080p) and the time it takes to cross the frame's height;
- revision 8's added push or pull-back: its peak rate against the facade (axial cap 0.7/s) and its timing.
C1 (0:02.2) and C15 (2:20.8) follow the word by C1's law (the word sets the pace and the em rule sets the distance:
13.6 m at most at the crossing for em 63), so those two are calmed by what is drawn, not by speed (§6 drawing rules).
"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'boards'))
from common import S, dS, herm5
import campath as CP

XP, ZP = 1650.7, 25.5
OUT = os.path.join(HERE, 'out_rev8', 'r8_roofs.txt')
LOG = []
def say(s=''): print(s); LOG.append(s)
def mmss(t): m = int(t//60); return f'{m}:{t-60*m:05.2f}'

def edge_y(o, p, f):
    ang = np.degrees(np.arctan2(ZP-o[2], o[0]-XP)) - p
    return np.tan(np.radians(ang))*f/10.125*540

def sweep(camf, t0, t1, dt=1/120):
    ts = np.arange(t0, t1, dt)
    ys = np.array([edge_y(*[camf(t)[k] for k in (0, 1, 3)]) for t in ts])
    v = np.abs(np.gradient(ys, dt))
    inside = np.abs(ys) < 540
    tin = ts[inside]
    span = (tin.max()-tin.min()) if len(tin) else 0.0
    k = int(np.argmax(np.where(inside, v, 0)))
    return float(v[k]), ts[k], span, float(camf(ts[k])[0][0]-XP)

def bump(t, a, b, c, d, D):
    """an offset D east that eases in over [a, b], holds, and eases out over [c, d] (C2-continuous)"""
    if t < a or t > d: return 0.0
    if t < b: return D*S((t-a)/(b-a))
    if t < c: return D
    return D*(1-S((t-c)/(d-c)))
def bump_rate(t, a, b, c, d, D, h=1e-3):
    return (bump(t+h, a, b, c, d, D)-bump(t-h, a, b, c, d, D))/(2*h)

# revision 8's clearances: (name, window, bump keys (a, b, c, d) and extra metres east)
# C6's offset is not eased back: it is taken off the retreat east that follows (215.8 m becomes 209.8 m, eased over
# the retreat's own 0:55.4-0:59.8), so the camera is where revision 7 put it from 0:59.8.
R8 = [('C4 leg 2, the landing at her window (0:41.8-0:42.3)', (41.0, 43.0), (39.9, 41.0, 41.7, 43.4), 10.0),
      ('C6, the rise off her floor (0:53.8-0:54.2)', (53.2, 55.2), (52.95, 53.95, 55.4, 59.8), 6.0),
      ('C14, the descent to the two windows (2:13.4-2:13.9)', (132.8, 134.6), (131.6, 132.9, 133.4, 134.6), 5.0)]

def main():
    say('Revision 8: the roof crossings, slowed by clearance (r8_roofs.py)\n')
    for name, (t0, t1), keys, D in R8:
        v7, tv7, span7, d7 = sweep(CP.cam_at, t0, t1)
        def cam8(t, keys=keys, D=D):
            o, p, y, f = CP.cam_at(t); o = np.array(o, float); o[0] += bump(t, *keys, D); return o, p, y, f
        v8, tv8, span8, d8 = sweep(cam8, t0, t1)
        ts = np.arange(keys[0], keys[3], 0.01)
        rate = max(abs(bump_rate(t, *keys, D))/max(float(cam8(t)[0][0])-XP, 1.0) for t in ts)
        say(f'  {name}')
        say(f'     revision 7: the parapet crosses the frame in {span7:.2f} s, peak {v7:.0f} px/s at {mmss(tv7)}, the camera {d7:.1f} m out')
        say(f'     revision 8: {D:.0f} m farther out at the crossing (eased in {mmss(keys[0])}-{mmss(keys[1])}, out {mmss(keys[2])}-{mmss(keys[3])}): '
            f'{span8:.2f} s, peak {v8:.0f} px/s at {mmss(tv8)}, the camera {d8:.1f} m out; the added move peaks at {rate:.2f}/s against the facade (axial cap 0.7)')
    # C1 and C15: the word's law
    v1, tv1, span1, d1 = sweep(CP.cam_at, 1.8, 3.0)
    v15, tv15, span15, d15 = sweep(CP.cam_at, 140.2, 141.6)
    say('  C1 (0:02.2) and C15 (2:20.8), C1\'s law (not changed):')
    say(f'     C1: {span1:.2f} s, peak {v1:.0f} px/s at {mmss(tv1)}, {d1:.1f} m out; C15: {span15:.2f} s, peak {v15:.0f} px/s at {mmss(tv15)}, {d15:.1f} m out')
    say('     the em rule caps the distance at the crossing (em 63 at 13.6 m for the word at 25.5 m), and the word rises 20 m/s there,')
    say('     so the sweep can\'t be slowed by distance; the drawing calms it (§6): the parapet and the facade column the frame holds')
    say('     are the shaded east face, luminance 0.10-0.14, no lit window above or below hers in that column, the parapet a soft edge.')
    with open(OUT, 'w') as fh:
        fh.write('\n'.join(LOG)+'\n')

if __name__ == '__main__':
    main()
