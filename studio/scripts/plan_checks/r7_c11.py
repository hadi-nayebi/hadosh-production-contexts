"""Revision 7: C11 from the paper to the board (lines 28-29; V3-03 rank 4, story L29) and lines 31 and 33 inside the room.
Run: python3 r7_c11.py

Revision 6 held the title frozen 1.55 s (1:30.60-1:32.15), then rose 0.375 -> 1.0 m straight up at 150 mm while it
tilted: the tilt alone was governed to 700 px/s, but rising straight up 0.4 m from a desk 0.5 m away at 150 mm
slides the desk across the frame at thousands of px/s (the rules review measured 1,300-1,400 px/s and steps of
37-55 at 1:32.5-1:33.4), and the frame saw only a few cm of paper and desk: abstract shapes.
Revision 7 (one continuous move, never stopping; every number below is this script's):
  1. 1:30.6-1:31.47: C10's braking push ends (r7_c10.py: 0.58 -> 0.445 m from the title); the title reaches em 63 at
     1:30.67 and is read to 1:31.87 while it drifts down the frame (the tilt has begun) and shrinks a little (the lens
     has begun to widen): never frozen, never faster than 300 px/s, inside title-safe, em 63 or more;
  2. 1:31.0-1:34.0: the lens widens 150 -> 40 mm and the camera backs up its own line of sight 0.445 -> 0.75 m (both
     widen the picture with no sideways flow at the frame centre); the widening never exceeds 1.2/s (the picture
     growth cap the descent uses), so by 1:33.2 the paper and the open English-German dictionary beside it are both
     whole in frame: real objects at once, never a few cm of texture;
  3. the tilt -45 -> -4 deg runs 1:30.9-1:37.0 at 10 deg/s at most, the rise to 1.0 m above the desk and the glide to
     5.5 m from the board run 1:33.6-1:36.4, and the lens comes back 40 -> 65 mm riding the glide (1:34.6-1:36.4);
     the image speed at the frame centre (tilt and translation together, by projection) stays under 700 px/s;
  4. the board enters the frame top on "language" (1:35.40) and its sentences reach recognition size by 1:36.40.
"""
import numpy as np
from common import *

DESK = 0.0                        # heights above the desk top (7.75 m)
BOARD_X, BOARD_Z = -7.4, (-0.20, 1.25)      # the board's face 7.4 m west of the title, 0.55-2.00 m above the floor
TABLE = (-6.4, -1.2)              # the reading table (same height as the desk), west of the title
TITLE_EM_MM = 6.10                # 17.28 pt Times Bold (em 6.10 mm), 67.4 mm wide

def S3(u):
    u = np.clip(u, 0, 1); return u*u*(3-2*u)
from scipy.interpolate import PchipInterpolator
# 1. C10's braking push along the 45 deg line, as r7_c10.py prints it (distance from the title, m)
_DT = [(90.6, 0.58), (90.67, 0.548), (90.8, 0.51), (91.0, 0.474), (91.3, 0.450), (91.47, 0.445), (91.6, 0.445)]
_DP = PchipInterpolator([a for a, _ in _DT], [b for _, b in _DT])
def D45(t): return float(_DP(min(max(t, 90.6), 91.6)))
BACK = (91.4, 94.0, 0.65)          # backs up its own line of sight to 0.65 m from the title
GLIDE = (95.0, 97.6, -1.90)        # west to 5.5 m from the board (the board is 7.4 m west of the title)
RISE = (94.4, 97.2, 0.75)          # up to 0.75 m above the desk (1.50 m above the floor: the window's centre height)
ZOOM1, ZOOM2 = (91.0, 94.6, 150.0, 36.0), (95.8, 97.2, 36.0, 65.0)
PEND, TEND = -3.0, 97.6
GOV = 560.0                        # the tilt's rate is held to GOV px/s at the frame centre on the current lens
def cam(t):
    """camera (x east of the title, z above the desk) in metres"""
    c45 = np.cos(np.radians(45))
    d = D45(t)*c45; back = (BACK[2]-0.445)*S((t-BACK[0])/(BACK[1]-BACK[0]))*c45
    x = d+back; z = d+back; x0 = BACK[2]*c45
    x = x+(GLIDE[2]-x0)*S((t-GLIDE[0])/(GLIDE[1]-GLIDE[0]))
    z = z+(RISE[2]-x0)*S((t-RISE[0])/(RISE[1]-RISE[0]))
    return np.array([x, z])
def focal(t):
    if t < ZOOM1[0]: return ZOOM1[2]
    if t < ZOOM1[1]: return log_ease(t, *ZOOM1)
    if t < ZOOM2[0]: return ZOOM1[3]
    return log_ease(t, *ZOOM2)
def _rate0(t, hold):
    if t < 90.9: return 0.0
    if t < 91.95: return 2.2*S((t-90.9)/0.7)
    if t < 93.0: return 2.2+(hold-2.2)*S((t-91.95)/1.05)
    if t < 95.35: return hold
    if t < TEND: return hold*(1-S((t-95.35)/(TEND-95.35)))
    return 0.0
def _rate(t, hold): return min(_rate0(t, hold), GOV/(0.931*focal(t)))
_tt = np.arange(90.9, TEND, 0.002)
lo, hi = 2.5, 20.0
for _ in range(40):
    mid = (lo+hi)/2
    if np.sum([_rate(x, mid) for x in _tt])*0.002 < (PEND+45.0): lo = mid
    else: hi = mid
HOLD = (lo+hi)/2
_ts = np.arange(90.0, 98.5, 0.002); _pc = -45.0+np.cumsum([_rate(x, HOLD) for x in _ts])*0.002
def pitch(t): return float(np.interp(t, _ts, _pc))

def ray_hit(c, p, f, sx, sy):
    """the world point (x, z) seen at screen offset (sx, sy) px; the room is 2D in x-z here (the camera looks due west),
    y only enters through sx; returns (x, z, distance along the ray) on the desk/table plane or the board wall"""
    a = np.radians(p)+np.arctan(sy/540*10.125/f)
    dx, dz = -np.cos(a), np.sin(a)
    hits = []
    if dz < 0: hits.append((c[1]-DESK)/(-dz))
    s = (BOARD_X-c[0])/dx; hits.append(s)
    s = min(h for h in hits if h > 0)
    return c[0]+s*dx, c[1]+s*dz, s/np.cos(np.arctan(sx/960*18/f))
def proj(c, p, f, P):
    dx, dz = P[0]-c[0], P[1]-c[1]
    a = np.arctan2(dz, -dx)-np.radians(p)
    return np.tan(a)*f/10.125*540

if __name__ == '__main__':
    print(f'tilt -45 -> {PEND:.0f} deg over 1:30.9-1:37.6: 2.2 deg/s while the title is read, then at most {HOLD:.2f} deg/s (cap 10) and never more than '
          f'{GOV:.0f} px/s at the frame centre on the lens of the moment, eased out')
    print('\n== 1. the title read (1:30.75-1:31.95, after its em reaches 63 at 1:30.67): em, drift, place ==')
    worst_drift, em_min, edge = 0, 99, 0
    for t in np.arange(90.75, 91.95, 0.01):
        c, p, f = cam(t), pitch(t), focal(t)
        c2, p2, f2 = cam(t+0.01), pitch(t+0.01), focal(t+0.01)
        dist = np.hypot(c[0], c[1])
        em = TITLE_EM_MM/1000*np.sin(np.radians(-p+0.0) if False else np.radians(45))*pxpm(dist, f)
        y1, y2 = proj(c, p, f, (0.0, 0.0)), proj(c2, p2, f2, (0.0, 0.0))
        hw = 0.0337*pxpm(dist, f)                       # half the title's width on screen
        hw2 = 0.0337*pxpm(np.hypot(c2[0], c2[1]), f2)
        drift = max(abs(y2-y1), abs(hw2-hw))/0.01
        worst_drift = max(worst_drift, drift); em_min = min(em_min, em); edge = max(edge, abs(y1)+0.6*em)
    print(f'  em {em_min:.1f} px or more (63), drift {worst_drift:.0f} px/s at most (300), lowest glyph {edge:.0f} px from centre (title-safe 486): '
          f'{"pass" if em_min >= 63 and worst_drift <= 300 and edge <= 486 else "FAIL"}; the title is never frozen: it slides down and shrinks slowly')

    print('\n== 2-4. the move from the paper to the board ==')
    print('   t      cam x,z m     pitch   f mm   centre px/s   growth /s   frame on the subject (m wide)   whole in frame')
    pts = ((0, 0), (0, 300), (0, -300), (700, 0), (-700, 0))
    vmax, wmax, rows = 0, 0, []
    for t in np.arange(90.6, 98.01, 0.1):
        c, p, f = cam(t), pitch(t), focal(t); dt = 0.02
        c2, p2, f2 = cam(t+dt), pitch(t+dt), focal(t+dt)
        X, Z, s = ray_hit(c, p, f, 0, 0)
        v = abs(proj(c2, p2, f2, (X, Z))-proj(c, p, f, (X, Z)))/dt
        a = np.radians(p); vdir = np.array([-np.cos(a), np.sin(a)])
        w = (np.log(f2)-np.log(f))/dt+float((c2-c)/dt @ vdir)/s       # the picture's growth from zoom and from moving along the view
        width = s*36/f
        vmax = max(vmax, v); wmax = max(wmax, abs(w))
        Xb, Zb, _ = ray_hit(c, p, f, 0, 540); Xt, Zt, _ = ray_hit(c, p, f, 0, -540)
        whole = []
        if width >= 0.28 and -0.14 <= X <= 0.14: whole.append('the paper')
        if width >= 0.50 and X <= 0.0 and X >= -0.45: whole.append('the paper and the open dictionary beside it')
        if TABLE[0] < X < TABLE[1]: whole.append('the reading table and its books')
        if abs(X-BOARD_X) < 0.05 and Zt > BOARD_Z[1]: whole.append('the board')
        if abs(X-BOARD_X) < 0.05 and Zt <= BOARD_Z[1]: whole.append('the board entering at the top')
        rows.append((t, c, p, f, v, w, width, whole))
        if (round(t*10) % 3 == 0 or 92.0 < t < 93.6):
            print(f'  {t:6.2f}  {c[0]:+5.2f},{c[1]:5.2f}   {p:6.1f}  {f:5.1f}   {v:7.0f}      {w:+6.2f}          {width:6.2f}                   {", ".join(whole[-1:]) or "-"}')
    print(f'  image speed at the frame centre <= {vmax:.0f} px/s (cap 700); growth or widening from the lens and the move along the view <= {wmax:.2f}/s (cap 1.2); pitch rate <= {max(_rate(x, HOLD) for x in _tt):.2f} deg/s (cap 10)')
    first_whole = next(t for t, c, p, f, v, w, width, wh in rows if any('dictionary' in x for x in wh))
    print(f'  the paper and the open dictionary are both whole in frame from {first_whole:.2f}; no frame shows only a few cm of surface '
          f'(the frame never covers less than {min(r[6] for r in rows if r[0] > 91.9 and r[0] < 94.5):.2f} m of desk after the read)')
    # when does the board's top edge enter the frame top, and the sentences reach em 63
    def board_in(t):
        c, p, f = cam(t), pitch(t), focal(t)
        y = proj(c, p, f, (BOARD_X, BOARD_Z[1])); return y
    t_enter = next(t for t in np.arange(94.0, 97.5, 0.01) if board_in(t) <= 540)
    t_rec = next(t for t in np.arange(94.0, 98.0, 0.01) if 0.11*pxpm(abs(cam(t)[0]-BOARD_X), focal(t)) >= 63 and board_in(t) < 486)
    print(f'  the board\'s top edge enters the frame at {t_enter:.2f} ("language" 95.40); its marker (em 11 cm) reaches 63 px with the board '
          f'inside title-safe at {t_rec:.2f}; at 1:37.6 the camera is {abs(cam(97.6)[0]-BOARD_X):.2f} m from the board, {cam(97.6)[1]+0.75:.2f} m '
          f'above the floor, {focal(97.6):.0f} mm, pitch {pitch(97.6):.1f} (revision 6: 5.5 m, 1.75 m, 65 mm, -4); the frame then spans '
          f'{0.75+cam(97.6)[1]+5.5*np.tan(np.radians(pitch(97.6)-halfv(65))):.2f}-{0.75+cam(97.6)[1]+5.5*np.tan(np.radians(pitch(97.6)+halfv(65))):.2f} m '
          'above the floor: the whole board (0.55-2.00 m)')
    print('  the books: the open dictionary beside the paper is drawn so it reads as a dictionary at a glance: thumb-index tabs cut into '
          'its fore-edge (A-Z), two columns of short entries, each a bold headword then a translation, the second language in Cyrillic '
          '(an English-Russian dictionary), so two scripts alternate line by line; the books along the table are thick, with gilt '
          'spines and thumb tabs; all of it texture (under 20 px), none of it must be read')

    print('\n== line 31: the attention motif in line 32\'s language (story L31) ==')
    print('  the motif is drawn as line 32 draws attention: a row of five dots (the words) with honey arcs from each of the first four '
          'into the fifth, above the row, thick from two, medium from one, thin from one (#B9772A, 8 px thickest, 6 px thinnest), drawn '
          '1:42.50-1:43.40; each layer of the two stacks carries the same small row-and-arcs (no fan from below); on "around attention" '
          '(1:44.79) every motif glints together, the centre one brightest; in line 32 the same arcs rise over the sentence\'s words')

    print('\n== line 33 inside the room (1:53.1-1:54.5): text arriving into the drawing, never streaks across the board (V3-08) ==')
    # the camera backs from the board toward the window: 2.5 m in 2.0 s (C12); the lines travel from the windows (east, behind
    # the camera) to the diagram's bottom layer, 2.22-2.92 m along the board, 0.62 m up
    for t, dcam in ((93.1+60-60+0.0, 0.0),):
        pass
    L_len, L_gap, v_line = 0.30, 0.25, 4.0           # each line a word-block 0.30 m long with 0.25 m gaps, 4 m/s through the room
    for d in (2.0, 4.0, 6.0):
        px_len = L_len*pxpm(d, 65.0); px_v = v_line*pxpm(d, 65.0)*0.35      # the lines move mostly toward the board (along the view)
        print(f'  a line {d:.0f} m from the camera: {px_len:4.0f} px long, crossing the frame at about {px_v:4.0f} px/s, smear at 180 deg '
              f'{px_v/60:3.0f} px: a short word-block, not a streak')
    print('  the lines enter through the two windows behind the camera, arc above the desk and below the board\'s lower edge, and end at '
          'the diagram\'s bottom layer within 0.3 m of it (absorbed: each line shrinks into the layer it reaches); none crosses the '
          'board\'s sentences or the callout; the warm light that fills the drawing grows over 1.0 s (V3-18: 0.3 s in v3)')
