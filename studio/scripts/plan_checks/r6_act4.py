"""Revision 6, lines 34-40: the newborn cloud tied to the 2017 roof (story L34, R2-20), the film spreading
as a sheet with the power station hidden (story L35-37, R2-22), the swell grown from the film (R2-03),
two windows for line 38 (R2-25, story L38), the push to her window and "river" lifting on C1's own curve
(R2-14, R2-27).
Run: python3 r6_act4.py
"""
import numpy as np
from common import *
import r6_cams as C
import c1_c2 as A
from r6_act1 import thick, SWELL as SW1

PLANT, STACK = (-500.0, -1100.0), 220.0
XW, YW, ZW = -700.0, 83.0, 8.5          # the 2017 north east window (outer face centre)
ROOF = 12.0

# the pull-back before 2:00.41 (section 3: 2.8 m at 1:56.84, 56 m at 1:59.56, 144 m at 2:00.41), then C13
_T12 = [116.84, 119.56, 120.41]; _D12 = [2.8, 56.0, 144.0]
def dcam(t):
    if t < 120.41: return float(np.exp(np.interp(t, _T12, np.log(_D12))))
    return C.c13_d(t)
def campos(t):
    d = dcam(t)
    if t < 120.41:
        z = ZW+(d-15.0)*np.tan(np.radians(25))*S((d-15.0)/80.0) if d > 15.0 else ZW
        return np.array([XW+d, YW, z])
    return C.c13_pos(t)
def pitch12(t):
    if t < 119.0: return -4.0
    return C.c13_pitch(t)
def focal12(t):
    if t < 117.5: return log_ease(t, 114.5, 117.5, 65.0, 28.0)
    return C.c13_focal(t)
SEED_Y = 330.0                           # the seed's centre on screen (px above centre): the upper third, always
FILM0, FILM1 = 122.83, 125.2
def film_edge(t):
    if t < FILM0: return None
    u = min((t-FILM0)/(FILM1-FILM0), 1.0); return XW+(1850.0-XW)*(1-(1-u)**5)

if __name__ == '__main__':
    print('== line 34-35: the column off the 2017 roof and the seed held in the upper third, straight above the building ==')
    prev = 0.0; first600 = None; SEED_T0 = 118.4       # the seed is born when the roof enters the frame
    print('   t      cam d m  cam z m  pitch  f mm   roof y px   seed height m   seed x px   column on screen px')
    print('  1:56.84-1:58.4: the camera is 2.8-15 m out; the light climbs the room and the facade and leaves the frame top above the window')
    for t in np.arange(117.4, 123.01, 0.2):
        o = campos(t); p = pitch12(t); f = focal12(t)
        _, yr, _ = project(o, p, 0, f, (XW-4.0, YW, ROOF))
        # the seed's height so that it sits at SEED_Y on screen, straight above the building
        ang = np.degrees(np.arctan(SEED_Y/540*np.tan(np.radians(halfv(f)))))+p
        dx = o[0]-(XW-4.0)
        if t < SEED_T0: continue
        hs = max(o[2]+dx*np.tan(np.radians(ang)), prev, ROOF+6.0)
        hs = min(hs, 600.0); prev = hs
        if first600 is None and hs >= 599.9: first600 = t
        sx, sy, _ = project(o, p, 0, f, (XW-4.0, YW, hs))
        if True:
            print(f'  {t:6.2f} {dcam(t):8.1f} {o[2]:7.0f} {p:6.1f} {f:5.1f} {yr:9.0f} {hs:12.0f} {sx:10.0f} {sy-yr:10.0f}')
    print(f'  the seed reaches 600 m at {first600:.2f} (revision 5 2:02.83): from there it spreads east as the film')
    print('  the column: honey light 1/3 of the roof wide (1.7 m) rising from the roof to the seed\'s base, at 0.8 of the board\'s glow, '
          'unbroken in every frame from 1:57.5; the seed a billowed cumulus (3-5 heads, width 1.6 x height), its base at least 150 px above the horizon line')

    print('\n== line 35-36: the film as a sheet at 600 m, the station hidden ==')
    for t in (122.83, 122.9, 123.0, 123.3, 123.6, 124.0, 124.5, 125.2):
        e = film_edge(t); o = campos(t); p = pitch12(t); f = focal12(t)
        x, y, F = project(o, p, 0, f, (PLANT[0], PLANT[1], STACK))
        inf = F > 0 and abs(x) <= 960 and abs(y) <= 540
        cov = e is not None and e >= PLANT[0]+65
        print(f'  {t:6.2f}: film front x {e:7.0f} m; camera {o[2]:5.0f} m up at x {o[0]:6.0f}; station '
              + ('under the film, hidden from above' if (cov and o[2] > 600) else ('in frame' if inf else 'out of frame')))
    print('  the film: opaque (0.85 or more) honey sheet with a warm-white lit leading edge 6-10 px, rain threads hanging from it to the roofs it has reached '
          '(proof it is aloft), never translucent over the ground; the front is one ease-out curve, fastest as it leaves the old town')
    print('  the swell (2:05.3-2:07.6) grows from that film by line 5\'s own curve and drawing model (r6_act1.py, part 1): '
          f'largest per-frame step of a deck edge {max(abs(thick(t+1/30)-thick(t)) for t in np.arange(SW1[0], SW1[1], 1/30))*pxpm(1076, 24):.0f} px; no jump')

    print('\n== the station outside line 22, Act 4 (C13, C14 with the yaw to -15 deg over 2:07.0-2:10.6, back by 2:14.4) ==')
    def c14_yaw(t):
        if t < 130.6: return ease(t, 127.0, 130.6, 0.0, -15.0)
        return ease(t, 130.6, 134.4, -15.0, 0.0)
    shown = []
    for t in np.arange(127.0, 134.4, 0.1):
        o = C.c14_pos(t); p = C.c14_pitch(t); f = C.c14_focal(t); yaw = c14_yaw(t)
        best = None
        for zz in (0.0, STACK/2, STACK):
            x, y, F = project(o, p, yaw, f, (PLANT[0], PLANT[1], zz))
            if F > 0 and abs(x) <= 960 and abs(y) <= 540: best = (x, y, F)
        # hidden behind the cliff face while the camera is east of it and above the base
        if best is not None and o[0] > 1850:
            d = np.array([PLANT[0], PLANT[1], STACK])-o; s = (1850-o[0])/d[0]; zc = o[2]+s*d[2]
            if 600 <= zc <= 1400: best = None
        if best is not None: shown.append((t, best))
    if shown:
        x, y, F = shown[0][1]
        area = (130*pxpm(F, C.c14_focal(shown[0][0])))*(60*pxpm(F, C.c14_focal(shown[0][0])))+4*(10*pxpm(F, 24))*(STACK*pxpm(F, 24))
        print(f'  in frame {shown[0][0]:.1f}-{shown[-1][0]:.1f} s (after the swell), at {x:.0f} px, {F:.0f} m away: hall and stacks about '
              f'{area:.0f} px^2 = {area/(1920*1080)*100:.2f} % of the frame; plume off, windows dark (far level of detail)')
    else:
        print('  never in frame')

    print('\n== line 38 (2:14.40-2:16.26): two windows, the family\'s and hers, 42 mm ==')
    def dist38(t): return ease(t, 134.4, 136.26, 11.0, 9.5) if t < 136.26 else ease(t, 136.26, 138.6, 9.5, 8.0)
    TR = (135.9, 137.9)
    def ycen(t): return ease(t, TR[0], TR[1], 2.25, 0.0)
    for t, what in ((134.81, '"use it": the son\'s phone writes back'), (135.77, '"live through it": his mother passes a dish'), (136.26, 'line end')):
        d = dist38(t); k = pxpm(d, 42)
        print(f'  {t:6.2f} {what:44s}: {d:4.1f} m out, seated figures {0.9*k:4.0f} px, standing {1.7*k:4.0f} px; '
              f'family window centre {(4.5-ycen(t))*k:+5.0f} px, hers {(0-ycen(t))*k:+5.0f} px, outer edges {(4.5+1.4-ycen(t))*k:4.0f} / {(-1.4-ycen(t))*k:5.0f} px')
    print('\n== line 39: the message read 2:17.50-2:19.66 (7 words need 2.1 s) while the push and the truck finish ==')
    worst = 0
    for t in np.arange(137.50, 139.66, 0.01):
        d = dist38(t) if t < 138.6 else 8.0; k = pxpm(d, 42)
        vx = abs(ease_rate(t, TR[0], TR[1], 2.25, 0.0))*k if t < TR[1] else 0.0
        vz = abs(ease_rate(t, 136.26, 138.6, 9.5, 8.0))/d*(884/2) if t < 138.6 else 0.0
        worst = max(worst, vx+vz)
    em = 0.489/1.28*pxpm(dist38(137.50), 42)
    print(f'  drift at the message\'s ends <= {worst:.0f} px/s (cap 300); its em {em:.0f} px at 2:17.50 (>= 63), '
          f'{0.489/1.28*pxpm(8.0, 42):.0f} px at 8 m')

    print('\n== line 40: "river" lifts on "turn" (2:19.66) and rises on C1\'s own curve (no whip) ==')
    LIFT = 139.66
    T300 = LIFT-1.0+A.T300
    _end = herm5(300.0, A.h(A.T300, 1), 0.0, 430.0, 0.0, 0.0, 145.4-T300)
    def hr(t): return A.h(t-LIFT+1.0) if t <= T300 else float(_end(t-T300))
    def hr1(t): return A.h(t-LIFT+1.0, 1) if t <= T300 else float(_end(t-T300, 1))
    for t in (139.66, 140.2, 140.66, 141.2, 141.66, 142.4, 143.0, 143.66, 144.22, 144.4, 145.4):
        print(f'  {t:6.2f}: the word {hr(t):6.1f} m up, rising {hr1(t):6.1f} m/s', end=';')
    print()
    # the facade's image speed behind the word: the camera rises with the word at C1's law, so the facade scrolls down at
    def facade_speed(t, f=35.0):
        H1 = A.h(t-LIFT+1.0, 1); d = 8.0+A.east(t-LIFT+1.0)*A.h(t-LIFT+1.0)
        return H1*pxpm(d, f)
    pk = max(facade_speed(t) for t in np.arange(LIFT, LIFT+1.5, 0.01))
    pk1 = max(A.h(t, 1)*pxpm(8.0+A.east(t)*A.h(t), 35.0) for t in np.arange(1.0, 2.5, 0.01))
    print(f'  the facade behind it scrolls at most {pk:.0f} px/s in the first 1.5 s (C1 at the opening: {pk1:.0f} px/s): the same curve, so the same rate; '
          f'the animatic rose two frame heights in 0.25 s (about 8,600 px/s)')
    t300 = next(t for t in np.arange(LIFT, 146, 0.01) if hr(t) >= 300)
    print(f'  300 m at {t300:.2f}; then one ease to rest at {hr(145.4):.0f} m at 2:25.4 (fade from 2:24.4), {600-hr(145.4):.0f} m under the base, never rising back or overshooting; '
          f'K13 moves to 2:23.0, the word {hr(143.0):.0f} m up')
    print('  contrast: "river" sits right of the opening, over the shaded facade (cream 4.99:1), and rises up the facade above it (no lit window above: '
          'the roof parapet), then against the shaded underside (4.71:1); no rain bead within one em of its letters; the lamp stays left of its path')
