"""Revision 8: Act 4's newborn cloud spreading into the film, grown continuously from the seed (V4-03, V4-06, V4-07,
story #3), and "river"'s contrast without a halo (V4-10, with r8_contrast.py).

Run: python3 r8_act4.py               (output: out_rev8/r8_act4.txt)

Revision 7 (r7_act4.seed / film_front): at 2:02.8 the seed's width jumped from 336 m to 1,200 m in one step
(w = max(W2H h, 1200)) and its height jumped toward 300 m, and the film's front started from the seed's centre as a
straight north-south line (a slab and a straight edge sweeping the city). Revision 8:
- the seed's width and height run on as one C2 curve through 2:02.8 (no max(), no jump): the head keeps its
  2.5-3:1 shape, widening 336 -> 760 m and flattening 112 -> 45 m by 2:05.3 as its base spreads, so its billowed heads
  are still on top of the sheet, thinning, while the film grows;
- the film is the seed's base spreading as a disc round the seed's centre (x -616 m, y +509 m): its radius grows from
  the seed's own half-width (168 m) by one quintic to 2,466 m at 2:05.3 (the cliff line, the coast; the deck's east edge)
  and on north and south along the coast to 4.2 km by 2:06.3 (clipped at the cliff line);
- so its front is an arc, convex toward the camera, whose flanks lie farther west than its nearest point: on screen
  a curved edge, never a straight full-width line; and it is lobed (cumulus heads 20-60 m tall every 60-150 m along it,
  hanging lobes under it), drawn as cloud, never a trapezoid or a band with straight top and bottom;
- from below the thin film is lit honey and translucent (opacity 0.55-0.75, luminance 0.30-0.45, lighter toward its
  front), never the deck's dark underside (#8A5A14 is for the 800 m deck behind text).
Measured here, on revision 7's C12-C13 camera (r7_act4.cam, pitch, focal; unchanged by revision 8 in 2:02-2:05.3):
1. the cloud's screen width (head and sheet) every 0.1 s 2:02.4-2:03.6 and its largest one-drawing growth (rev 7 vs 8);
2. the front's nearest point: its gap to the camera (rule: 800 m or more while the camera is under the film's height,
   revision 7's 814 m), its screen place, and the arc's sag (how much higher in frame its flanks are at the frame's
   side edges than its middle), 2:03.0-2:05.3;
3. the front seen from above (2:04.64-2:05.6): the speed of its middle down the frame and its sag.
"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from common import S, dS, herm5, pxpm
import r7_act4 as A

OUT = os.path.join(HERE, 'out_rev8', 'r8_act4.txt')
LOG = []
def say(s=''): print(s); LOG.append(s)
def mmss(t): m = int(t//60); return f'{m}:{t-60*m:05.2f}'
FILM0, FILM1, CLIFF = A.FILM0, A.FILM1, A.CLIFF

# ---------------------------------------------------------------- revision 8's seed and disc
_H0, _C0, _W0, _h0 = A.seed(FILM0 - 1e-6)
XC, YC = float(_C0[0]), float(_C0[1])
R0 = _W0/2
R_COAST = CLIFF - XC                       # the disc's radius when its nearest (east) point reaches the cliff line
T_NS, R_NS = 126.3, 4200.0                 # then on north and south along the coast
_wrate = (A.seed(FILM0-0.01)[2]-A.seed(FILM0-0.03)[2])/0.02
def head8(t):
    """the seed's head: width and height, one C2 curve through 2:02.8"""
    if t < FILM0:
        s = A.seed(t); return s[2], s[3]
    u = min((t-FILM0)/(FILM1-FILM0), 1.0)
    w = _W0 + _wrate*(t-FILM0)*(1-u)**2 + (760.0-_W0)*S(u)
    h = _h0 + (45.0-_h0)*S(u)
    return w, h
_r1 = herm5(R0, _wrate/2, 0.0, R_COAST, 0.0, 0.0, FILM1-FILM0)
def radius8(t):
    if t < FILM0: return None
    if t < FILM1: return max(float(_r1(t-FILM0)), R0)
    return R_COAST + (R_NS-R_COAST)*S(min((t-FILM1)/(T_NS-FILM1), 1.0))

def screen_width(t, rev):
    o, p, f = A.cam(t), A.pitch(t), A.focal(t)
    if rev == 7:
        s = A.seed(t)
        if s is None: return 0.0
        H, c, w, h = s
        xs = []
        for dy in (-w/2, w/2):
            x, y, F = A.project(o, p, 0, f, (c[0], c[1]+dy, H+h/2)); xs.append(x)
        wpx = abs(xs[1]-xs[0])
        ff = A.film_front(t)
        if ff is not None:                 # revision 7's film: a straight front at x = ff across the seed's width
            for dy in (-1500.0, 1500.0):
                x, y, F = A.project(o, p, 0, f, (ff, c[1]+dy, 600.0))
                if F > 0: xs.append(x)
            wpx = max(xs)-min(xs)
        return min(wpx, 1920.0)
    w, h = head8(t)
    xs = []
    for dy in (-w/2, w/2):
        x, y, F = A.project(o, p, 0, f, (XC, YC+dy, 600.0+h/2)); xs.append(x)
    R = radius8(t)
    if R is not None:
        for th in np.linspace(0, 2*np.pi, 73):
            P = (min(XC+R*np.cos(th), CLIFF), YC+R*np.sin(th), 600.0)
            x, y, F = A.project(o, p, 0, f, P)
            if F > 0: xs.append(x)
    return min(max(xs)-min(xs), 1920.0)

def front_view(t):
    """the disc's front as seen: its nearest point's gap and screen place, and the arc's sag at the frame's sides"""
    o, p, f = A.cam(t), A.pitch(t), A.focal(t)
    R = radius8(t)
    pts = []
    for th in np.linspace(-np.pi/2, np.pi/2, 721):
        P = (XC+R*np.cos(th), YC+R*np.sin(th), 600.0)
        if P[0] > CLIFF: P = (CLIFF, P[1], P[2])
        x, y, F = A.project(o, p, 0, f, P)
        if F > 0: pts.append((x, y, P))
    pts = np.array([(x, y) for x, y, _ in pts])
    k = int(np.argmin(np.abs(pts[:, 0])))
    ymid = pts[k, 1]
    side = pts[np.abs(np.abs(pts[:, 0])-900) < 40]
    sag = float(np.mean(side[:, 1]) - ymid) if len(side) else float('nan')
    near = np.array([XC+R, YC]) if XC+R < CLIFF else np.array([CLIFF, o[1]])
    gap = float(np.hypot(o[0]-min(XC+R, CLIFF), o[1]-YC)) if XC+R < CLIFF else float(o[0]-CLIFF)
    return gap, ymid, sag, o[2]

def main():
    say('Revision 8, Act 4: the newborn cloud spreads into the film continuously (r8_act4.py)\n')
    say(f'the seed at 2:02.8: width {_W0:.0f} m, height {_h0:.0f} m, centre x {XC:.0f}, y {YC:.0f} m; widening {_wrate:.0f} m/s')
    say(f'revision 8: head width {_W0:.0f} -> 760 m and height {_h0:.0f} -> 45 m by {mmss(FILM1)}; the disc from r {R0:.0f} m '
        f'(the seed\'s own half-width, at its own widening rate) to {R_COAST:.0f} m at {mmss(FILM1)} (the cliff line), '
        f'{R_NS:.0f} m north and south by {mmss(T_NS)}')
    say('\n1. the cloud\'s screen width (head and sheet), px at 1080p, and its growth per 0.1 s')
    say('   t       rev 7 width  growth   | rev 8 width  growth')
    w7p = w8p = None; g7 = g8 = 1.0
    for t in np.arange(122.4, 123.61, 0.1):
        w7, w8 = screen_width(t, 7), screen_width(t, 8)
        r7 = w7/w7p if w7p else 1.0; r8 = w8/w8p if w8p else 1.0
        if w7p: g7 = max(g7, r7); g8 = max(g8, r8)
        say(f'   {mmss(t)}  {w7:8.0f}  {r7:6.2f}x   | {w8:8.0f}  {r8:6.2f}x')
        w7p, w8p = w7, w8
    say(f'   largest growth in one 0.1 s step: revision 7 {g7:.2f}x (the pop), revision 8 {g8:.2f}x (rule: 1.25x or less, eased)')
    say('\n2. the front from below and at eye level (the camera under or near the film\'s height)')
    say('   t       cam z   gap to the front m   its middle y px   the flanks above the middle at the frame sides (sag) px')
    worst_gap = 1e9; worst_sag = 1e9
    for t in np.arange(123.0, 125.31, 0.2):
        gap, ym, sag, z = front_view(t)
        if z < 600: worst_gap = min(worst_gap, gap)
        if np.isfinite(sag) and abs(ym) < 540: worst_sag = min(worst_sag, abs(sag))
        say(f'   {mmss(t)}  {z:6.0f}   {gap:8.0f}             {ym:+7.0f}             {sag:+7.0f}')
    say(f'   while the camera is under 600 m the front stays {worst_gap:.0f} m or more from it (revision 7 814 m); wherever its middle is in frame '
        f'the arc\'s flanks differ from its middle by {worst_sag:.0f} px or more at the frame sides: a curved edge, not a straight line')
    say('\n3. the front seen from above, arriving at the cliff line (the camera over the sea, above 600 m from 2:04.64)')
    prev = None
    for t in np.arange(124.6, 125.81, 0.1):
        gap, ym, sag, z = front_view(t)
        sp = (ym-prev)/0.1 if prev is not None else float('nan'); prev = ym
        say(f'   {mmss(t)}  cam z {z:5.0f}  middle {ym:+6.0f} px  moving {sp:+7.0f} px/s  sag {sag:+6.0f} px')
    say('   from 2:05.3 the front is the cliff line (the coast), not moving; the sheet keeps spreading north and south out of frame;')
    say('   the frame below it is the sea and the quay, the towns\' lights showing through the sheet over the land (§2.1 deck top).')
    with open(OUT, 'w') as fh:
        fh.write('\n'.join(LOG)+'\n')

if __name__ == '__main__':
    main()
