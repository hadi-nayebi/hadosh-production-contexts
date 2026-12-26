"""Revision 6, Act 1 (lines 4-11): the fixes for rules faults R2-01 (rank 5), R2-02 (rank 4), R2-05,
R2-06 (rank 3) and story problems 3, 4 and the line 4-5 notes.
Run: python3 r6_act1.py

1. The deck's thickness as one curve (R2-02): T(t) is a single C2 curve, 800 -> 2.4 m (sink, 0:12.50-
   0:13.70), held, 2.4 -> 800 m (swell, 0:14.21-0:16.71). From line 5's camera (1,000 m up, 1,100 m
   off the face, pitch 0) the deck is drawn at every T by the same model: the face from the base line
   to the top edge and, while the top is below eye level, the top surface seen from above out to the
   west edge 25 km inland. So the 2024 film is a bright SHEET filling the lower part of the frame, not
   a hairline; the script prints its screen band and the largest per-frame step of every edge.
2. C3 (R2-01): after the swell the camera trucks north along the coast (950 m, 0:16.9-0:24.6) while it
   comes down to 900 m and tilts to -15 deg (0:16.9-0:20.0), so the lower half of the frame is the coast
   and the city under the deck with the sheets rising out of its windows, the strip builds at the frame
   centre, and the face above it slides sideways; on "tenth" it rises and tilts back (0:24.3-0:27.6)
   with the band of light to the full wall side-on, and drifts back south over the ruler (to 0:35.4).
   Rates against the nearest surface in view, turn rates, speed never zero.
3. The sheets (story 3): sizes on screen by the word law (a sheet is 6 line heights tall: height / 7.5).
4. The strip (R2-06): eleven kinds in an order that puts a mix of familiar Latin-script kinds and other
   scripts in every frame; widths measured from the fonts; which snippets are wholly inside title-safe
   at each moment of the truck, and the union by the end of line 7.
5. The glint on "tenth" (R2-05) and the band of light; the full wall in title-safe from 0:27.6.
"""
import numpy as np
from common import *
import r6_cams as C
from r5_act1 import em_width

FACE, BASE, TOP, WEST = 1850.0, 600.0, 1400.0, -25000.0
LAW = 45.0
EM_STRIP, ROW = 58.0, 75.0

# ---------------- 1. thickness ----------------
SINK, SWELL = (12.50, 13.70), (14.21, 16.71)
def thick(t):
    if t < SINK[0]: return 800.0
    if t < SINK[1]: return ease(t, *SINK, 800.0, 2.4)
    if t < SWELL[0]: return 2.4
    if t < SWELL[1]: return ease(t, *SWELL, 2.4, 800.0)
    return 800.0

def deck_edges(t, zc=1000.0, D=None, f=24.0, pitch=0.0):
    """screen y (px, + up) of the base line, the top edge of the face, and the far edge of the top
    surface (None while the top is above eye level), for a camera D m off the face at height zc"""
    if D is None: D = C.c3_x(t)-FACE if t >= 13.1 else 1100.0
    top = BASE+thick(t)
    yb = ypx(np.degrees(np.arctan((BASE-zc)/D))-pitch, f)
    yt = ypx(np.degrees(np.arctan((top-zc)/D))-pitch, f)
    yfar = ypx(np.degrees(np.arctan((top-zc)/(D+FACE-WEST)))-pitch, f) if top < zc else None
    return yb, yt, yfar

# ---------------- 4. the strip ----------------
LS = '/usr/share/fonts/truetype/liberation/'
FS = '/usr/share/fonts/truetype/freefont/'
WQY = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
# left (south) to right (north); 'L' = a familiar Latin-script kind
ROWTEXT = [('\u0646\u0648\u0631', FS+'FreeSerif.ttf', 'Arabic ("light")', 'S'),
           ('Call me Ishmael.', FS+'FreeSerifItalic.ttf', 'a novel\'s first line', 'L'),
           ('\u65b0\u95fb', WQY, 'Chinese ("news")', 'S'),
           ('2 cups flour', FS+'FreeSans.ttf', 'a recipe', 'L'),
           ('\u043c\u0438\u0440', FS+'FreeSerif.ttf', 'Cyrillic ("world")', 'S'),
           ('x = 42;', FS+'FreeMono.ttf', 'code', 'L'),
           ('\u03bb\u03cc\u03b3\u03bf\u03c2', FS+'FreeSerif.ttf', 'Greek ("word")', 'S'),
           ('STORM HITS', LS+'LiberationSans-Bold.ttf', 'a headline', 'L'),
           ('+1 same bug', FS+'FreeSans.ttf', 'a forum post', 'L'),
           ('\u0938\u0924\u094d\u092f', FS+'FreeSerif.ttf', 'Devanagari ("truth")', 'S'),
           ('The Nile flows north.', FS+'FreeSerif.ttf', 'an encyclopedia line', 'L')]
GAP = 0.7                      # em between snippets
Y0 = -742.0                    # the row's first snippet starts here (m north of the river's line)
def layout():
    out, y = [], Y0
    for s, path, name, kind in ROWTEXT:
        w = em_width(s, path)*EM_STRIP
        out.append((y, y+w, s, name, kind)); y += w+GAP*EM_STRIP
    return out, y-Y0

def title_safe_half(D, f=24.0): return D*0.9*18.0/f

if __name__ == '__main__':
    print('== 1. the deck thickness as one curve (line 5; Act 4 uses the same curve and model) ==')
    ts = np.arange(12.3, 16.9, 1/30)
    prev = None; worst = (0, 0, '')
    for t in ts:
        yb, yt, yfar = deck_edges(t)
        cur = (yt, yfar if yfar is not None else 0.0)
        if prev is not None:
            for k, name in ((0, 'top edge of the face'), (1, 'far edge of the top surface')):
                st = abs(cur[k]-prev[k])
                if st > worst[0]: worst = (st, t, name)
        prev = cur
    print(f' sink {SINK}, film held {SINK[1]}-{SWELL[0]}, swell {SWELL} (both quintic, C2 at both ends)')
    print(f' largest per-frame step of any deck edge: {worst[0]:.1f} px at {worst[1]:.2f} ({worst[2]}); '
          f'every edge moves continuously: no one-frame jump (the animatic jumped 45 % of the frame in 0.1 s)')
    for t in (12.5, 12.9, 13.1, 13.3, 13.7, 14.0, 14.21, 14.8, 15.3, 15.6, 16.0, 16.71):
        yb, yt, yfar = deck_edges(t)
        top = BASE+thick(t)
        if yfar is None:
            print(f'  {t:5.2f}: thickness {thick(t):6.1f} m: the face {yb:5.0f} -> {yt:5.0f} px, its billowed top against the sky')
        else:
            print(f'  {t:5.2f}: thickness {thick(t):6.1f} m: the face {yb:5.0f} -> {yt:5.0f} px ({yt-yb:4.1f} px), the top surface seen from above '
                  f'{yt:5.0f} -> {yfar:5.0f} px ({yfar-yt:4.0f} px of sheet, {abs(yfar-yt)/1080*100:4.1f} % of the frame height)')
    yb, yt, yfar = deck_edges(14.0)
    print(f' the 2024 film: a sheet {yfar-yt:.0f} px deep across the whole width (its front edge {yt-yb:.1f} px), '
          f'the brightest field in frame with its glint; it never reads as "gone"')
    tcross = [t for t in ts if abs(BASE+thick(t)-1000) < 8]
    print(f' the top passes eye level (top = 1,000 m) at about {tcross[0]:.2f} (sink) and {tcross[-1]:.2f} (swell): '
          f'drawn as cumulus heads with relief, with 180-degree motion blur, never a flat blotched field')

    print('\n== 2. C3 (revision 6): truck north, down and tilt, up with the band of light, drift back ==')
    ts = np.arange(13.1, 35.4, 1/60)
    worst = {'lateral': (0, 0), 'height': (0, 0), 'axial': (0, 0)}
    vmin = (1e9, 0)
    for t in ts:
        o, pit, yaw, f = C.cam_c3(t)
        vy, vz, vx = C.c3_vy(t), C.c3_vz(t), 2.24
        # nearest surface in view: the face (x = 1850, 600..1400) and the ground/sea (z = 0; roofs 25 m inland)
        dn = 1e18
        for d in frame_rays(pit, 0, f, 15, 11):
            best = []
            if d[0] < 0:
                s = (FACE-o[0])/d[0]; p = o+s*d
                if BASE <= p[2] <= TOP: best.append(s)
            if d[2] < 0:
                s = o[2]/(-d[2]); p = o+s*d
                if not (p[0] < FACE and BASE <= o[2]+((FACE-o[0])/d[0] if d[0] < 0 else 0)*d[2] <= TOP): best.append(s)
            if best: dn = min(dn, min(best))
        for k, v in (('lateral', abs(vy)), ('height', abs(vz)), ('axial', vx)):
            if v/dn > worst[k][0]: worst[k] = (v/dn, t)
        sp = np.sqrt(vx**2+vy**2+vz**2)
        if sp < vmin[0]: vmin = (sp, t)
    print(f' peaks against the nearest surface in view: lateral {worst["lateral"][0]:.3f}/s at {worst["lateral"][1]:.2f} (cap 0.5); '
          f'height {worst["height"][0]:.3f}/s at {worst["height"][1]:.2f} (cap 0.7); axial {worst["axial"][0]:.4f}/s (cap 0.7)')
    print(f' slowest camera speed {vmin[0]:.2f} m/s at {vmin[1]:.2f} (never zero: the steady pull-back carries it)')
    print(f' truck: {C.TRUCK[3]:.0f} m north over {C.TRUCK[0]}-{C.TRUCK[1]} (peak {QPEAK*C.TRUCK[3]/(C.TRUCK[1]-C.TRUCK[0]):.0f} m/s), back over '
          f'{C.TRUCK[1]}-{C.TRUCK[2]} (peak {QPEAK*C.TRUCK[3]/(C.TRUCK[2]-C.TRUCK[1]):.0f} m/s); the lateral turn at {C.TRUCK[1]} falls inside the rise '
          f'({C.UP[0]}-{C.UP[1]}), so the vertical move carries the speed through it')
    print(f' pitch 0 -> {C.PLOW} over {C.DOWN} ({QPEAK*15/(C.DOWN[1]-C.DOWN[0]):.2f} deg/s) and back over {C.UP} '
          f'({QPEAK*15/(C.UP[1]-C.UP[0]):.2f} deg/s), cap 10; height 1,000 -> {C.ZLOW:.0f} -> 1,000 m on the same keys')
    print(' image speed of the face at its distance (px/s), the truck:',
          ', '.join(f'{t}: {abs(C.c3_vy(t))*pxpm(C.c3_x(t)-FACE, 24):.0f}' for t in (18.0, 20.8, 22.5, 24.6, 27.0, 30.0, 33.0)))
    print(' the frame at the low point (0:21.0): what fills each part (rows from the top)')
    t = 21.0; o, pit, _, f = C.cam_c3(t); D = o[0]-FACE
    yb = ypx(np.degrees(np.arctan((BASE-o[2])/D))-pit, f); ys = ypx(np.degrees(np.arctan((BASE+ROW-o[2])/D))-pit, f)
    reach = o[2]*D/(o[2]-BASE)
    ybot = -540; gfar = o[2]/np.tan(np.radians(-(pit-halfv(f))))
    print(f'  camera {o[2]:.0f} m up, {D:.0f} m off the face, pitch {pit:.0f}, 24 mm')
    print(f'  {ys:5.0f} -> +540 px: the honey face above the strip ({(540-ys)/1080*100:.0f} % of the frame height), sliding left as the camera trucks')
    print(f'  {yb:5.0f} -> {ys:4.0f} px: the strip, building (centre of frame)')
    print(f'  -540 -> {yb:5.0f} px: under the base line, the coast, the quay and the city under the deck, from {gfar:.0f} m to {reach:.0f} m out '
          f'(x {(o[0]-gfar)/1000:+.2f} to {(o[0]-reach)/1000:+.2f} km): lit windows, streets, the sheets rising ({(yb+540)/1080*100:.0f} % of the frame height)')

    print('\n== 3. the sheets (line 6-7): word law, a sheet is 6 line heights tall = height / 7.5 ==')
    for h in (60, 150, 300, 450, 590):
        for g in (1300, 2000, 2800):
            dist = np.hypot(g, o[2]-h)
            print(f'  at {h:3d} m up, {g:4d} m away: {h/7.5:5.1f} m tall = {h/7.5*pxpm(dist, 24):4.0f} px', end=';')
        print()
    print('  -> sheets read as pages (20 px and more) from about 150 m up and arrive at the foot 50-60 px tall, the height of the row they join')

    print('\n== 4. the strip: the row, measured from the fonts (em 58 m) ==')
    L, length = layout()
    for a, b, s, name, kind in L:
        print(f'  y {a:7.0f} .. {b:7.0f} m  {(b-a)/EM_STRIP:5.2f} em  {kind}  {name}')
    print(f'  one repeat {length:.0f} m ({length/EM_STRIP:.1f} em); it repeats along the whole coast')
    D = C.c3_x(16.9)-FACE
    em = EM_STRIP*pxpm(C.c3_x(35.4)-FACE, 24)
    print(f'  em on screen: {EM_STRIP*pxpm(C.c3_x(13.1)-FACE, 24):.1f} px at 1:13.1 down to {em:.1f} px at 0:35.4 (>= 63)')
    seen = set()
    def whole_in(t):
        yc = C.c3_y(t); hw = title_safe_half(C.c3_x(t)-FACE)
        out = []
        for k in range(-1, 2):
            for a, b, s, name, kind in L:
                a2, b2 = a+k*(length+GAP*EM_STRIP), b+k*(length+GAP*EM_STRIP)
                if a2 >= yc-hw and b2 <= yc+hw: out.append((name, kind))
        return out
    for t in (17.4, 19.0, 19.85, 20.5, 22.0, 23.5, 24.28, 25.45, 27.6, 30.0, 33.0, 35.4):
        w = whole_in(t)
        if t <= 24.3: seen.update(n for n, k in w)
        nl = sum(1 for n, k in w if k == 'L'); ns = sum(1 for n, k in w if k == 'S')
        print(f'  {t:5.2f} (camera y {C.c3_y(t):4.0f} m): {nl} Latin-script kinds + {ns} other scripts wholly in title-safe: '
              + ', '.join(n for n, k in w))
    print(f'  seen by the end of line 7 (0:24.28): {len(seen)} of {len(L)} kinds: ' + ', '.join(sorted(seen)))
    missing = [n for _, _, _, n, _ in L if n not in seen]
    print(f'  not yet seen by then: {", ".join(missing) or "none"}')
    print(f'  descenders: baseline 0.30 of the row (22.5 m) above its foot; the deepest descender 0.25 em = {0.25*EM_STRIP:.1f} m: never clipped')

    print('\n== 5. the glint on "tenth" (0:25.45), the band of light, the full wall ==')
    for t in (24.95, 25.2, 25.45, 25.7, 26.2):
        o, pit, _, f = C.cam_c3(t); D = o[0]-FACE
        y = ypx(np.degrees(np.arctan((BASE+ROW-o[2])/D))-pit, f)
        vy = (ypx(np.degrees(np.arctan((BASE+ROW-o[2]-C.c3_vz(t)*0.01)/D))-C.c3_pitch(t+0.01), f)-y)/0.01
        print(f'  {t:5.2f}: the strip\'s top edge at {y:5.0f} px (moving {vy:5.0f} px/s as the camera rises); the glint at '
              f'{-960+1920*(t-24.95)/1.25:5.0f} px across, 1,536 px/s, a warm-white core 14 px with a 40 px glow')
    for t in (27.6, 30.0, 35.4):
        o, pit, _, f = C.cam_c3(t); D = o[0]-FACE
        a1 = np.degrees(np.arctan((TOP-o[2])/D)); a0 = np.degrees(np.arctan((o[2]-BASE)/D))
        print(f'  {t:5.2f}: wall top {a1:.2f} deg, base {a0:.2f} deg against title-safe {tsv(24):.2f}: '
              f'{"whole wall in title-safe" if max(a0, a1) <= tsv(24) else "NOT inside"}')
