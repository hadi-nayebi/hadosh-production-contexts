"""Revision 5, Act 1 (lines 1-11): the hero line's contrast background, the deck with no
visible end, C2-C3 without the yaw and the north drift, the held wide that never stops,
the strip of public text, the copy front and the tidemark glint.
Run: python3 r5_act1.py

What changed from revision 4 (r5 table, R5-1..R5-6):
- the deck has no visible end: its edges lie beyond the horizon haze (west edge 25 km
  inland, the coast both ways past the frame), so C2 needs no yaw and C3 no north drift;
- C3 is one slow pull-back, 1,100 -> 1,150 m from the face (it never stops and never
  reverses; character motion carries every 2 s, r5_stillness.py);
- the ribbon is a strip of many kinds of real public text in several scripts, one row
  high, repeated row on row; its font size (em) is 58 m;
- the word law is line height = height / 45.0 (was / 48.9), so every must-read word
  keeps at least 63 px of em (r5_text_em.py).
"""
import numpy as np
from common import *
from text import Face

FACE, BASE, TOP = 1850.0, 600.0, 1400.0
WEST_EDGE = -25000.0          # the deck's west edge, beyond the horizon haze from the city
LAW = 45.0                    # word line height = height / LAW (revision 5)
EM_STRIP = 58.0               # the strip's font size (em) in metres; row height 75 m
ROW = 75.0
C3 = (13.1, 35.4, 1100.0, 1150.0)   # the held wide: distance from the face, a steady 2.24 m/s
ZW = 1000.0                   # camera height through C2's end and C3 (mid-deck: the face seen side-on)

V3 = (C3[3]-C3[2])/(C3[1]-C3[0])   # a steady pull-back (like revision 4's steady drift), never zero
def d3(t):
    return C3[2]+V3*(t-C3[0])
def v3(t):
    return V3

def afterglow_band(z_cam):
    """elevation (deg) of the deck base at its west edge seen from the hero line's camera:
    the afterglow shows only below it"""
    return np.degrees(np.arctan((BASE-z_cam)/(1659.0-WEST_EDGE)))

# ---- the strip (recognition text): real public text in several scripts ----
FS = '/usr/share/fonts/truetype/freefont/'
SNIPPETS = [('Call me Ishmael.', FS+'FreeSerifItalic.ttf', 'a novel (Moby-Dick, 1851)'),
            ('The Nile is a major river in Africa.', FS+'FreeSerif.ttf', 'an encyclopedia line'),
            ('CITY COUNCIL APPROVES NEW BRIDGE', FS+'FreeSansBold.ttf', 'a news headline'),
            ('Has anyone fixed this error?', FS+'FreeSans.ttf', 'a forum post'),
            ('2 cups flour, 1 tsp salt', FS+'FreeSans.ttf', 'a recipe'),
            ('for i in range(10):', FS+'FreeMono.ttf', 'code'),
            ('\u0627\u0644\u0639\u0644\u0645 \u0646\u0648\u0631', FS+'FreeSerif.ttf', 'Arabic: "knowledge is light" (a proverb)'),
            ('\u5b66\u800c\u65f6\u4e60\u4e4b', '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc', 'Chinese: the Analects 1.1'),
            ('\u0938\u0924\u094d\u092f\u092e\u0947\u0935 \u091c\u092f\u0924\u0947', FS+'FreeSerif.ttf', 'Devanagari: "truth alone triumphs"'),
            ('\u0412\u043e\u0439\u043d\u0430 \u0438 \u043c\u0438\u0440', FS+'FreeSerif.ttf', 'Cyrillic: War and Peace'),
            ('\u0393\u03bd\u1ff6\u03b8\u03b9 \u03c3\u03b5\u03b1\u03c5\u03c4\u03cc\u03bd', FS+'FreeSerif.ttf', 'Greek: "know thyself"')]

def em_width(s, path):
    """width in em (advance sum / unitsPerEm); unshaped, so an estimate for Arabic and Devanagari"""
    from fontTools.ttLib import TTFont
    f = TTFont(path, fontNumber=0) if path.endswith('.ttc') else TTFont(path)
    cm, hm, upm = f.getBestCmap(), f['hmtx'], f['head'].unitsPerEm
    w = 0
    for c in s:
        g = cm.get(ord(c))
        w += hm[g][0] if g else upm*0.5
    return w/upm

# ---- the copy front: rows filled above the strip, one curve from "again" ----
T_AGAIN, T_FULL, ROWS = 28.11, 34.9, 10.67
V0 = 1.6                      # rows/s at launch: the first copy is visibly rising on "again"
front = herm5(0.0, V0, 0.0, ROWS, 0.0, 0.0, T_FULL-T_AGAIN)

if __name__ == '__main__':
    print('== the hero line against the deck underside (no visible end) ==')
    for z in (22, 40, 200, 432):
        print(f' camera at {z:4d} m: the afterglow band (under the far west edge) reaches {afterglow_band(z):.2f} deg up')
    # the line sits 0.05 h above the camera and 8/22 h east of it until 0:05.0 (A1): its glyph bottom
    lh = 1/LAW; up = 0.05; east = 8/22
    print(f' line centre {np.degrees(np.arctan(up/east)):.1f} deg up; glyph bottom '
          f'{np.degrees(np.arctan((up-0.5*lh/1.28*0.75)/east)):.1f} deg up (x-height to baseline): '
          f'always above the band, so the line is backed by the shaded underside (luminance <= 0.13)')
    print('\n== C2-C3: the wall seen side-on from mid-deck height (no yaw) ==')
    for t in (13.1, 20.0, 28.0, 35.4):
        d = d3(t); a_top = np.degrees(np.arctan((TOP-ZW)/d)); a_base = np.degrees(np.arctan((ZW-BASE)/d))
        print(f' t={t:5.1f}: {d:6.0f} m out; top {a_top:5.2f} deg, base {a_base:5.2f} deg (title-safe {tsv(24):.2f}); '
              f'wall {ypx(a_top, 24)+ypx(a_base, 24):4.0f} px; pull-back {v3(t):4.2f} m/s '
              f'= {v3(t)/d:.4f}/s; the face moves {ypx(a_top,24)*v3(t)/d:4.1f} px/s at the top edge')
    pk = max(v3(t)/d3(t) for t in np.arange(13.1, 35.4, 0.01))
    print(f' peak rate {pk:.4f}/s (cap 0.7); speed never zero inside C3: min {min(v3(t) for t in np.arange(13.2, 35.3, 0.01)):.2f} m/s '
          f'(C2 eases into it at 13.1; C4 begins its descent before the east speed reaches zero)')
    print('\n== the strip: font size and the row ==')
    for d in (1100, 1150):
        print(f' at {d} m, 24 mm: em {EM_STRIP*pxpm(d, 24):.1f} px (>= 63), row {ROW*pxpm(d, 24):.0f} px, '
              f'wall {800*pxpm(d, 24):.0f} px')
    tot = 0
    for s, p, what in SNIPPETS:
        w = em_width(s, p); tot += w + 1.5
        print(f'  {what:42s} {w:5.1f} em = {w*EM_STRIP:5.0f} m = {w*EM_STRIP*pxpm(1100, 24):5.0f} px at the wide')
    print(f' one repeat of the strip (11 snippets, 1.5 em gaps): {tot:.0f} em = {tot*EM_STRIP/1000:.2f} km along the face '
          f'({tot*EM_STRIP*pxpm(1100,24):.0f} px at the wide; the frame shows {1100*36/24/1000:.2f} km)')
    print('\n== the copy front ==')
    for t in (28.11, 28.4, 28.9, 29.24, 30.0, 32.04, 33.5, 34.0, 34.5, 34.9):
        print(f' t={t:5.2f}: {float(front(t-T_AGAIN)):5.2f} rows, {float(front(t-T_AGAIN,1)):4.2f} rows/s '
              f'= {float(front(t-T_AGAIN,1))*ROW*pxpm(1150,24):4.0f} px/s')
    vs = [float(front(t-T_AGAIN, 1)) for t in np.arange(T_AGAIN, T_FULL, 0.01)]
    fs = [float(front(t-T_AGAIN)) for t in np.arange(T_AGAIN, T_FULL, 0.01)]
    print(f' monotonic: {min(vs) >= -1e-9}; never overshoots: {max(fs) <= ROWS+1e-6}; first row complete at '
          f'{T_AGAIN+np.argmax(np.array(fs) >= 1)*0.01:.2f}; row 10 at {T_AGAIN+np.argmax(np.array(fs) >= 10)*0.01:.2f}')
    print('\n== the tidemark glint (line 8) ==')
    W = 1150*36/24
    print(f' the glint crosses the {W:.0f} m of face in frame over 24.95-26.20 s ({W/1.25:.0f} m/s, '
          f'{1920/1.25:.0f} px/s): a visible event on "a tenth" (25.45), and its trail fades by 27.3')
    print('\n== the shrink and swell (line 5) ==')
    print(' shrink 12.65-13.55 (0.90 s, after line 4 ends at 12.46); the 2024 film alone 13.55-14.21 (0.66 s, its glint '
          'travelling along it); swell 14.21-16.71 on "grew" (2.5 s). Film core '
          f'{800/330*pxpm(1100,24):.1f} px, glow to 12 px')
