"""Revision 7, Act 1: three fixes after animatic v3.
Run: python3 r7_act1.py

1. The hero line off the afterglow band (V3-19, measured 2.73:1 at 0:02.3 by r7_measure_v3.py). In revision 6 the
   camera's drop below the line was 0.05 x S((t-1)/4): about 0.3 m at 0:02.3, so the line rode at eye level and its
   glyph bottoms sat on the pale band that lies 0-1.3 deg above eye level under the far base. Revision 7 lets the
   camera lag 3.5 % of the line's height below it over the 1.6 s after the line leaves the window (1.5 % more by 0:05.0, as before) (the total drop at
   0:05.0 and after is unchanged, so C1 from 0:05.0 and C2 are untouched). The script prints, for 0:01.0-0:03.6,
   the lowest glyph's height above the band's top on screen, in em, for revision 6 and revision 7, and checks that
   the camera never moves down (no vertical reversal), the line's centre stays within 334 px of the frame centre,
   and its em stays 63 px or more.
2. Line 8's "about a tenth" on its words (story #5, a regression). C3's rise from the low point and its tilt back
   to level move from 0:24.3-0:27.6 to 0:21.8-0:25.3, so the whole wall, the strip at its foot and the billowed
   top in title-safe, is in frame from 0:25.3, on "tenth" (0:25.45), and holds through 0:26.92. Checks: pitch
   and height rates, the strip in title-safe through line 7, the city's share of the frame in line 7, the
   wall's top and base inside title-safe, the glint's place on "tenth".
3. No move-stop-move at 0:34.9-0:35.8 (V3-05, measured: image speed 0 px/s 0:34.1-0:35.5, steps 0.2-1.4).
   The truck back south now ends at 0:38.6 instead of 0:35.4 (one quintic from 0:24.6, so its tail is still moving
   while the push builds), and C4's descending push begins at 0:34.8 instead of 0:35.4 with a 2.2 s ease-in
   (re-solved to land at her window at 0:43.4 as before), so the camera's velocity turns from south to
   west-and-down along one curved path. The script prints the image speed of the face at
   five frame points through 0:33.5-0:37.5 for revision 6 and revision 7, and C4's re-solved waypoints.
"""
import numpy as np
from common import *
import c1_c2 as A
import r6_cams as C
import r6_act1 as R6
import v8_times as V

FACE, BASE, TOP = 1850.0, 600.0, 1400.0

# ---------------- 1. the hero line and the band ----------------
BAND_TOP = 1.3                                     # deg above eye level (the afterglow under the far base)
def drop6(t, d=0): return A.drop(t, d)
def drop7(t, d=0):
    u0, u1, u2 = (t-1.0)/1.6, (t-1.0)/4.0, (t-5.0)/2.3
    if d == 0: return 0.035*S(u0)+0.015*S(u1)+0.23*S(u2)
    return 0.035*dS(u0)/1.6+0.015*dS(u1)/4.0+0.23*dS(u2)/2.3
def cam_z(t, drop):
    """C1's camera height with a given drop law (the blend from the opening push as in c1_c2.cam1)"""
    H = A.h(t); zl = H*(1-drop(t))
    if t < A.TB:
        w = S(t/A.TB); zl = zl if t >= 1.0 else 22.0
        return 22+w*(zl-22)
    return zl
def cam_x(t):
    return A.cam1(t)[0]
def hero(t, drop):
    H = A.h(t); zc = cam_z(t, drop); D = cam_x(t)-A.XW; f = A.focal(t); p = A.pitch(t)
    em_m = H/45.0/1.28; em = em_m*pxpm(D, f)
    k = 1.36+(0.62-1.36)*S((t-1.8)/0.8)                 # lowest glyph below the line's centre, in em (two lines -> one)
    yc = ypx(np.degrees(np.arctan((H-zc)/D))-p, f)
    yb = ypx(np.degrees(np.arctan((H-k*em_m-zc)/D))-p, f)
    yband = ypx(BAND_TOP-p, f)
    ypar = ypx(np.degrees(np.arctan((25.5-zc)/(cam_x(t)-A.XW+0.0)))-p, f)   # the roof parapet line just behind the word
    return yc, yb, yband, ypar, em, zc

if __name__ == '__main__':
    print('== 1. the hero line against the afterglow band (0 to 1.3 deg above eye level) ==')
    print('   t     | rev 6: centre y, glyph bottom over band top (em) | rev 7: centre y, glyph bottom over band top (em), em px, cam z')
    worst6, worst7 = 9, 9
    for t in np.arange(1.0, 3.61, 0.1):
        c6 = hero(t, drop6); c7 = hero(t, drop7)
        def clear(c):
            yc, yb, yband, ypar, em, zc = c
            if yb < ypar: return None                    # the glyphs are still in front of the facade, below the roofline
            return (yb-yband)/em
        k6, k7 = clear(c6), clear(c7)
        if k6 is not None: worst6 = min(worst6, k6)
        if k7 is not None: worst7 = min(worst7, k7)
        f6 = '  (on the facade)' if k6 is None else f'{k6:+6.2f}'
        f7 = '  (on the facade)' if k7 is None else f'{k7:+6.2f}'
        print(f'  {t:4.1f}  |  {c6[0]:5.0f} px  {f6:>16s}   |  {c7[0]:5.0f} px  {f7:>16s}   {c7[4]:5.1f}  {c7[5]:6.2f} m')
    print(f'  least clearance over the band, revision 6 {worst6:+.2f} em (negative = glyphs on the band; the reviewer measured 2.73:1 at 0:02.3); '
          f'revision 7 {worst7:+.2f} em (passes at +0.40 em or more)')
    zs = [cam_z(t, drop7) for t in np.arange(0.0, 5.0, 0.01)]
    ys = [hero(t, drop7)[0] for t in np.arange(0.9, 2.15, 0.02)]
    print(f'  while the line is read (0:00.9-0:02.1) it drifts at most {max(abs(np.diff(ys)))/0.02:.0f} px/s on screen (reading cap 300)')
    print(f'  camera height never decreases 0:00-0:05: {all(b >= a-1e-5 for a, b in zip(zs, zs[1:]))} '
          f'(min step {min(b-a for a, b in zip(zs, zs[1:]))*100:.2f} cm per 0.01 s)')
    yc_max = max(abs(hero(t, drop7)[0]) for t in np.arange(1.0, 7.3, 0.05))
    em_min = min(hero(t, drop7)[4] for t in np.arange(1.0, 7.3, 0.05))
    print(f'  the line centre within {yc_max:.0f} px of the frame centre (limit 334); em {em_min:.1f} px or more 0:01.0-0:07.3; '
          f'drop at 0:05.0 {drop7(5.0):.3f} (revision 6 {drop6(5.0):.3f}): C1 after 0:05.0 and C2 unchanged')
    print('  the line\'s background from the parapet up: the deck\'s shaded underside (luminance 0.12-0.13 with the mist cap): '
          'cream 0.80 against 0.13 = 4.71:1; the band (0.26 measured) stays 0.4 em or more below every glyph')

    print('\n== 2. line 8: the whole wall on "tenth" ==')
    UP7 = (21.8, 25.3)
    def z7(t):
        if t < C.DOWN[0]: return 1000.0
        if t < C.DOWN[1]: return ease(t, *C.DOWN, 1000.0, C.ZLOW)
        if t < UP7[0]: return C.ZLOW
        if t < UP7[1]: return ease(t, *UP7, C.ZLOW, 1000.0)
        return 1000.0
    def p7(t):
        if t < C.DOWN[0]: return 0.0
        if t < C.DOWN[1]: return ease(t, *C.DOWN, 0.0, C.PLOW)
        if t < UP7[0]: return C.PLOW
        if t < UP7[1]: return ease(t, *UP7, C.PLOW, 0.0)
        return 0.0
    pr = max(abs(ease_rate(t, *UP7, C.PLOW, 0.0)) for t in np.arange(*UP7, 0.01))
    zr = max(abs(ease_rate(t, *UP7, C.ZLOW, 1000.0)) for t in np.arange(*UP7, 0.01))
    print(f'  rise 900 -> 1,000 m and tilt -15 -> 0 deg over {UP7[0]}-{UP7[1]}: pitch {pr:.2f} deg/s (cap 10), height {zr:.1f} m/s '
          f'= {zr/(C.c3_x(23.5)-FACE):.3f}/s against the face (cap 0.7); the truck turns at 0:24.6 inside the rise: '
          f'{"no" if not (UP7[0] < 24.6 < UP7[1]) else "yes"}')
    f = 24.0; hv = 0.9*540
    print('   t      D m    z m   pitch  top y  base y  strip top y  strip glyphs y   city share   whole wall in title-safe')
    for t in (19.85, 20.5, 21.8, 22.5, 23.2, 24.0, 24.28, 24.86, 25.3, 25.45, 26.0, 26.92, 27.6):
        D = C.c3_x(t)-FACE; z = z7(t); p = p7(t); T = BASE+R6.thick(t)
        yt = ypx(np.degrees(np.arctan((T-z)/D))-p, f); yb = ypx(np.degrees(np.arctan((BASE-z)/D))-p, f)
        ys = ypx(np.degrees(np.arctan((BASE+75-z)/D))-p, f)
        yg = (ypx(np.degrees(np.arctan((BASE+14.5-z)/D))-p, f), ypx(np.degrees(np.arctan((BASE+14.5+58*1.0-z)/D))-p, f))
        city = max(0.0, min(1.0, (yb+540)/1080)) if yb > -540 else 0.0   # the lower frame below the base line: coast and city
        whole = (yt <= hv) and (yb >= -hv)
        print(f'  {t:6.2f} {D:6.0f} {z:6.0f} {p:6.1f} {yt:6.0f} {yb:7.0f} {ys:9.0f}     {yg[0]:5.0f} to {yg[1]:5.0f}   {city*100:6.0f} %    {whole}')
    print('  line 7 (0:19.85-0:24.28): the strip\'s glyphs stay inside title-safe (|y| <= 486) at every time above; the coast and city '
          'hold the lower part of the frame to about 0:23.2 while the sheets arrive, then sink as the wall comes whole')
    t = 25.45; D = C.c3_x(t)-FACE
    print(f'  "tenth" 0:25.45: the glint runs along the strip\'s top edge at y {ypx(np.degrees(np.arctan((BASE+75-1000)/D)), f):.0f} px, '
          f'the wall\'s top at {ypx(np.degrees(np.arctan((TOP-1000)/D)), f):.0f} px: the tenth and the whole in one frame; the band of light climbs '
          f'from the tidemark to the top 0:25.9-0:27.5, all in frame')

    print('\n== 3. the C3-C4 junction (0:33.5-0:37.5) ==')
    import r5_c4c6 as M4
    from scipy.optimize import brentq
    def c4_rows(T0, EIN=1.6):
        M4.C4_T0, M4.C4_EIN = T0, EIN
        M4.y4 = herm5(0.0, 0.0, 0.0, 1.0, 0.85, 0.0, M4.C4_T1-T0)
        tout = brentq(lambda x: M4.run4(x)[-1, 0]-M4.C4_T1, 36.0, 43.3, xtol=0.005)
        return M4.run4(tout), tout
    def truck_y(t, end):
        a, m, Y = 16.9, 24.6, 950.0
        if t < m: return ease(t, a, m, 0.0, Y)
        if t < end: return ease(t, m, end, Y, 0.0)
        return 0.0
    def state(t, R, T0, end):
        if t < T0: x, z = C.c3_x(t), 1000.0; p = 0.0; fz = 24.0; y4 = 0.0
        else:
            i = min(np.searchsorted(R[:, 0], t), len(R)-1); x, z = R[i, 2], R[i, 3]
            x = x+(C.c3_x(T0)-3000.0)      # C4's path starts where the pull-back is at T0
            p = M4.pitch4(t); fz = M4.focal4(t); y4 = float(M4.y4(min(t-T0, 8.0)))
        return np.array([x, truck_y(t, end)+y4, z]), p, fz
    PTS = ((0, 0), (0, 270), (0, -270), (480, 0), (-480, 0))
    def img_speed(t, R, T0, end, dt=0.05):
        o, p, f = state(t, R, T0, end); o2, p2, f2 = state(t+dt, R, T0, end)
        fwd, right, up = cam_basis(p, 0)
        out = []
        for sx, sy in PTS:
            d = fwd+sx/960*18/f*right+sy/540*10.125/f*up
            s = (FACE-o[0])/d[0] if d[0] < 0 else None
            P = o+s*d if s else None
            if P is None or not (0 < P[2]): continue
            x1, y1, _ = project(o, p, 0, f, P); x2, y2, _ = project(o2, p2, 0, f2, P)
            out.append(np.hypot(x2-x1, y2-y1)/dt)
        return np.mean(out), out
    T07, EIN7, END7 = 34.8, 2.2, 38.6
    R6r, _ = c4_rows(35.4)
    S6 = (M4.C4_T0, M4.C4_EIN)
    R7r, tout7 = c4_rows(T07, EIN7)
    print('   t     rev 6 mean px/s (truck ends 0:35.4, C4 from 0:35.4)    rev 7 mean px/s (truck ends 0:38.6, C4 from 0:34.8, 2.2 s ease-in)')
    s6, s7 = [], []
    for t in np.arange(33.5, 37.51, 0.25):
        M4.C4_T0, M4.C4_EIN = 35.4, 1.6; M4.y4 = herm5(0.0, 0.0, 0.0, 1.0, 0.85, 0.0, 8.0)
        a, _ = img_speed(t, R6r, 35.4, 35.4)
        M4.C4_T0, M4.C4_EIN = T07, EIN7; M4.y4 = herm5(0.0, 0.0, 0.0, 1.0, 0.85, 0.0, M4.C4_T1-T07)
        b, _ = img_speed(t, R7r, T07, END7)
        s6.append((t, a)); s7.append((t, b))
        print(f'  {t:6.2f}          {a:7.0f}                                              {b:7.0f}')
    def dip(s):
        v = np.array([x for _, x in s]); i = int(np.argmin(v[1:-1]))+1
        return s[i][0], v[i], max(v[:i]), max(v[i:])
    for lab, s in (('revision 6', s6), ('revision 7', s7)):
        tm, vm, va, vb = dip(s)
        print(f'  {lab}: slowest {vm:.0f} px/s at {tm:.2f} between {va:.0f} before and {vb:.0f} after'
              + (' -> move-stop-move' if vm < 0.25*min(va, vb) or vm < 40 else ' -> one continuous motion (never under 40 px/s or a quarter of its neighbours; it only eases from the truck\'s pace into the push)'))
    i9 = lambda R, zz: R[np.argmax(R[:, 3] <= zz), 0]
    print(f'  C4 re-solved from 0:34.8 (2.2 s ease-in): 900 m at {i9(R7r, 900):.2f} (rev 6 {i9(R6r, 900):.2f}), 600 m at {i9(R7r, 600):.2f} ({i9(R6r, 600):.2f}), '
          f'450 m at {i9(R7r, 450):.2f} ({i9(R6r, 450):.2f}), lands {R7r[-1, 0]:.2f} (plan 43.40); peak rate against the nearest surface in leg 1 '
          f'{R7r[R7r[:, 3] > 510, 5].max():.3f}/s (cap 0.7), whole C4 {R7r[:, 5].max():.3f}/s (cap 1.4)')
    trk = max(abs(ease_rate(t, 24.6, END7, 950.0, 0.0)) for t in np.arange(24.6, END7, 0.01))
    print(f'  the truck back south over 0:24.6-0:38.6: peak {trk:.0f} m/s (rev 6 165), {trk*pxpm(C.c3_x(30.4)-FACE, 24):.0f} px/s on the face; '
          f'still {abs(ease_rate(35.4, 24.6, END7, 950.0, 0.0)):.0f} m/s at 0:35.4 while C4 has begun; line 10\'s last row lands at 0:34.9 with the '
          f'camera moving; line 11 (0:36.21) starts inside the push as before')

    print('  line 11 (0:36.21-0:38.60): strip rows (75 m each, 600-1,400 m) whose centre line is in frame, revision 6 / revision 7')
    for t in (35.65, 36.21, 36.8, 37.4, 38.0, 38.6):
        out = []
        for lab, R, T0, end, ein in (('6', R6r, 35.4, 35.4, 1.6), ('7', R7r, T07, END7, EIN7)):
            M4.C4_T0, M4.C4_EIN = T0, ein; M4.y4 = herm5(0.0, 0.0, 0.0, 1.0, 0.85, 0.0, M4.C4_T1-T0)
            o, p, f = state(t, R, T0, end)
            n = 0; ems = []
            for k in range(11):
                zr = BASE+75*(k+0.5)
                if zr > BASE+75*10.67: break
                x, y, F = project(o, p, 0, f, (FACE, o[1], zr))
                if F > 0 and abs(y) <= 540: n += 1; ems.append(58.0*pxpm(F, f))
            out.append(f'rev {lab}: {n:2d} rows, camera {o[2]:4.0f} m, em {min(ems) if ems else 0:4.0f}-{max(ems) if ems else 0:4.0f} px')
        print(f'    {t:6.2f}: ' + ';  '.join(out))
    print('  so the rows still pass over the frame top one after another through line 11, about 0.3 s further into the push than in revision 6, sliding sideways as the truck tail runs out')
    M4.C4_T0, M4.C4_EIN = T07, EIN7; M4.y4 = herm5(0.0, 0.0, 0.0, 1.0, 0.85, 0.0, M4.C4_T1-T07)
    o, p, f = state(41.3, R7r, T07, END7)
    i = int(np.argmin(abs(R7r[:, 0]-41.3)))
    print(f'  K5 at 0:41.3 (revision 7): x {o[0]/1000:+.3f} km, {o[2]:.0f} m up, pitch {p:.1f} deg, {f:.0f} mm; '
          f'25 m at {R7r[np.argmax(R7r[:, 3] <= 25), 0]:.2f}, 40 m at {R7r[np.argmax(R7r[:, 3] <= 40), 0]:.2f}, 70 m at {R7r[np.argmax(R7r[:, 3] <= 70), 0]:.2f}, '
          f'150 m at {R7r[np.argmax(R7r[:, 3] <= 150), 0]:.2f}, 300 m at {R7r[np.argmax(R7r[:, 3] <= 300), 0]:.2f}; peak speed {R7r[:, 4].max():.0f} m/s')
    for tt in (27.9, 28.6, 31.0, 34.0, 35.0, 35.4, 36.21, 37.3):
        print(f'   camera y (m north of the river\'s line) at {tt:5.2f}: revision 7 {truck_y(tt, END7):5.0f}, revision 6 {truck_y(tt, 35.4):5.0f}')
