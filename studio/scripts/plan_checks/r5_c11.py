"""Revision 5: C11's rise and tilt from the paper to the board (line 29), so the board is
in frame while "understand and translate" is spoken (rules fault F10), with the tilt's
image speed tied to the lens (shot plan §7, test 1) and the marker writing measured as
font size (em 11 cm on the board).
Run: python3 r5_c11.py

The English, German and French on the board are all recognition text in revision 5 (a sentence and its
two translations, recognised at a glance); the frame passes over the reading table's open bilingual
dictionaries while "understand and translate" is spoken.

Room (shot plan §3, revision 5): the desk by the east windows (top 7.75 m, floor 7.0 m);
a long reading table runs west from the desk (top 7.75 m, 1.2-3.2 m west of the title)
with bilingual dictionaries open and stacked on it; the whiteboard on the west wall, 7.4 m
from the title, surface 0.55-2.00 m above the floor. The camera arrives 0.48 m from the
title looking 45 deg down at 1:31.00 (r5_c10.py) and reads the title to 1:32.15.
"""
import numpy as np
from common import *

T_READ_END = 92.15            # title readable (em >= 63) 90.65-92.15 (r5_c10.py)
FLOOR, DESK = 7.0, 7.75
EM_BOARD = 0.11               # marker font size (em) on the board, m
TABLE = (1.2, 3.2)            # reading table, m west of the title
BOARD_D0 = 7.4                # title to board
IMG_CAP = 700.0               # px/s at the frame centre for the tilt (§2.5, §7 test 1)
PITCH_CAP = 10.0
RISE = (92.15, 94.65)         # 0.34 -> 1.00 m above the desk (eye height 1.75 m above the floor)
GLIDE = (93.9, 96.4)          # west toward the board: 7.7 -> 5.5 m from it
LET_Z = (1.42+1.55)/2         # the English sentence's centre, m above the floor

def zcam(t): return DESK+ease(t, RISE[0], RISE[1], 0.34, 1.00)
def dboard(t): return ease(t, GLIDE[0], GLIDE[1], BOARD_D0+0.34, 5.5)
def focal(t):
    """135 -> 65 mm riding the rise: the distance to what is framed grows 0.48 -> ~2 m"""
    return log_ease(t, RISE[0], RISE[1]+0.4, 135.0, 65.0)

def simulate(dt=1/240):
    t, p, v, out = T_READ_END, -45.0, 0.0, []
    ramp = 0.5
    while p < -4.0 and t < 100:
        f = focal(t)
        cap = min(PITCH_CAP, IMG_CAP/(f*np.pi/180*540/10.125))
        # target: the board's English sentence centred, but never faster than the cap;
        # approach with a quintic-like ramp at both ends
        target = np.degrees(np.arctan((FLOOR+LET_Z-zcam(t))/dboard(t)))
        need = target-p
        vmax = min(cap, np.sqrt(2*need*cap/ramp) if need > 0 else 0)
        v = min(vmax, v+cap/ramp*dt)
        p += v*dt; t += dt
        out.append((t, p, v, cap, f, target))
        if need < 0.05 and v < 0.2: break
    return np.array(out)

if __name__ == '__main__':
    R = simulate()
    print(f'tilt {T_READ_END:.2f}-{R[-1,0]:.2f}: -45 -> {R[-1,1]:.1f} deg; peak {R[:,2].max():.2f} deg/s; '
          f'image speed at centre <= {max(r[2]*r[4]*np.pi/180*540/10.125 for r in R):.0f} px/s (cap {IMG_CAP:.0f})')
    def frame_lo_hi(t, p):
        hv = halfv(focal(t)); return p-hv, p+hv
    # what the frame centre falls on, by time
    for tt in (92.15, 92.6, 93.0, 93.4, 93.8, 94.06, 94.4, 94.88, 95.2, 95.4, 95.78, 96.2):
        i = np.argmin(abs(R[:, 0]-tt)) if tt <= R[-1, 0] else -1
        p = R[i, 1] if tt <= R[-1, 0] else R[-1, 1]
        z = zcam(tt); f = focal(tt)
        if p < 0:
            hit_desk = (z-DESK)/np.tan(np.radians(-p))
        else: hit_desk = 1e9
        on = ('the desk/page' if hit_desk < TABLE[0] else ('the reading table and its dictionaries' if hit_desk < TABLE[1]
              else ('the floor before the board' if hit_desk < dboard(tt) else 'the board')))
        lo, hi = frame_lo_hi(tt, p)
        a_let = np.degrees(np.arctan((FLOOR+LET_Z-z)/dboard(tt)))
        inframe = lo+0.1*(hi-lo) <= a_let <= hi-0.1*(hi-lo)
        em = EM_BOARD*pxpm(dboard(tt), f)
        print(f'  t={tt:6.2f}: pitch {p:6.1f}, f {f:5.1f} mm, eye {z-FLOOR:4.2f} m above the floor, centre on {on:40s} '
              f'English in title-safe: {inframe}; its em {em:5.1f} px')
    # first time the English is in title-safe and em >= 63
    for tt in np.arange(92.15, 98, 0.01):
        i = min(np.searchsorted(R[:, 0], tt), len(R)-1); p = R[i, 1]
        lo, hi = frame_lo_hi(tt, p); f = focal(tt)
        a = np.degrees(np.arctan((FLOOR+LET_Z-zcam(tt))/dboard(tt)))
        if lo+0.1*(hi-lo) <= a <= hi-0.1*(hi-lo) and EM_BOARD*pxpm(dboard(tt), f) >= 63:
            print(f'the translations at full recognition size (in title-safe, em >= 63 px) from {tt:.2f}, through "had long been a holy grail" '
                  f'(96.19-97.51); they are recognition text (revision 5), so no reading time is owed'); break
    print(f'the board enters the frame top at {next(tt for tt in np.arange(92.15, 98, 0.01) if (lambda i: R[i,1]+halfv(focal(tt)) >= np.degrees(np.arctan((FLOOR+0.55-zcam(tt))/dboard(tt)))) (min(np.searchsorted(R[:,0], tt), len(R)-1))):.2f}')
    for d in (6.05, 5.5):
        print(f'marker em {EM_BOARD*100:.0f} cm at {d} m and 65 mm: {EM_BOARD*pxpm(d, 65):.1f} px')


# ---- the drift north along the board (revision 4's keys, re-set for the em 11 cm writing) ----
T11 = np.array([96.4, 97.0, 98.1, 100.6, 103.6, 106.1, 109.0, 110.4, 111.5])
X11 = np.array([1.00, 1.01, 1.12, 1.55, 2.70, 3.45, 3.80, 3.93, 4.00])
V11 = np.array([0.00, 0.03, 0.08, 0.30, 0.40, 0.20, 0.10, 0.08, 0.00])
A11 = np.gradient(V11, T11); A11[0] = 0; A11[-1] = 0
_s11 = [herm5(X11[i], V11[i], A11[i], X11[i+1], V11[i+1], A11[i+1], T11[i+1]-T11[i]) for i in range(len(T11)-1)]
def p11(t, d=0):
    i = min(max(np.searchsorted(T11, t, side='right')-1, 0), len(_s11)-1); return float(_s11[i](t-T11[i], d))
ITEMS = [('the translations (recognition)', 96.4, 97.5, 0.30, 2.14), ('"She poured coffee into her ___" and "cup"', 98.1, 100.6, 0.45, 2.08),
         ('the diagram (line 31)', 102.5, 105.5, 2.22, 2.92), ('the callout sentence, arcs and "cup" (line 32)', 106.1, 110.8, 3.13, 4.76)]
if __name__ == '__main__':
    print('\nthe drift north (metres from the south wall), 5.5 m from the board, 65 mm:')
    tt = np.arange(T11[0], T11[-1], 0.001); vv = np.array([p11(t, 1) for t in tt])
    print(f' peak {vv.max():.3f} m/s = {vv.max()*pxpm(5.5,65):.0f} px/s at {tt[vv.argmax()]:.2f}; never negative: {vv.min() >= -1e-9}; '
          f'stops at {T11[-1]} where C12 starts backing out')
    half = 0.9*18/65*5.5
    for name, a, b, x0, x1 in ITEMS:
        ts = np.arange(a, b+1e-9, 0.01)
        worst = max(max(abs(x0-p11(t)), abs(x1-p11(t)))-half for t in ts)
        sp = max(abs(p11(t, 1))*pxpm(5.5, 65) for t in ts)
        print(f'  {name:48s} {a}-{b}: camera {p11(a):.2f}->{p11(b):.2f} m; worst edge past title-safe {worst*100:+.1f} cm (<= 0 passes); drift <= {sp:.0f} px/s')
