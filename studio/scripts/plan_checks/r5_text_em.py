"""Revision 5: the client's text-size measure, applied to every must-read and recognition item.

THE MEASURE (stated once in the shot plan, §2.3 rule 2): must-read text is measured as its
font size (em) on the 1080p frame, and must be at least 63 px (BBC Subtitle Guidelines
§9.2.1: line height about 7 % of the frame height; the client's gate uses the font size).
For text on a plane seen at an angle, the em is the effective (foreshortened) height on
screen. Whiteboard handwriting counts as must-read when the narration relies on it.
Recognition text keeps the same size floor (§2.3 rule 7). Line heights from earlier
revisions convert to em by the font's line spacing: Lora 1.28 em, the handwriting face
(Nothing You Could Do) 1.334 em, the title's 1.15 em.
Run: python3 r5_text_em.py
"""
import numpy as np
import c1_c2 as A
from common import *
from text import lora, hand

LAW = 45.0                    # word line height = height / 45 (was / 48.9)
SPAN = 1.28                   # Lora line spacing in em
MIN = 63.0

def hero_px(t):
    """the hero line's line height in px (revision 4's word_px with the revision 5 law)"""
    H = A.h(t); L = H/LAW
    xc, zc = (A.cam1(t)[:2] if t < 9.0 else (A.camx(t), A.camz(t)))
    zc_w = H if t < 7.3 else A.BASE-0.575*L
    _, yt, _ = project((xc, 0, zc), A.pitch(t), 0, A.fcl(t), (A.XW, 0, zc_w+L/2))
    _, yb, _ = project((xc, 0, zc), A.pitch(t), 0, A.fcl(t), (A.XW, 0, zc_w-L/2))
    return yt-yb

rows = []
def item(name, kind, em_px, when, note=''):
    rows.append((name, kind, em_px, when, note))

if __name__ == '__main__':
    # hero line, from the window to the split; its must-read span ends 0.3 s after line 3 (8.97)
    ts = np.arange(0.9, 8.98, 1/30)
    ems = [hero_px(t)/SPAN for t in ts]
    i = int(np.argmin(ems))
    item('hero line "hamburger" / "near me?" (window to rest) and its six capsules to 8.97',
         'must-read', min(ems), f'0:00.9-0:08.97 (smallest at {ts[i]:.2f})',
         f'window {hero_px(1.0)/SPAN:.0f}, at rest {hero_px(7.3)/SPAN:.0f}, 8.4 s {hero_px(8.4)/SPAN:.0f}, 9.0 s {hero_px(9.0)/SPAN:.0f}')
    item('the strip of public text (lines 7-10)', 'recognition', 58.0*pxpm(1150, 24), '0:19.85-0:35.65 (1,100-1,150 m)', 'em 58 m on the face')
    item('the strip passing in line 11', 'recognition', 58.0*pxpm(1150, 24), '0:35.4-0:36.2 (then passes as motion)', 'grows as the camera pushes in')
    em22 = 22/LAW/SPAN*pxpm(13.5, 45)
    for n, w in (('"Quay Diner" / "400 m" (her answer, line 14)', '0:44.2-0:45.7'), ('"Running late." (line 15)', '0:47.0-0:48.2'),
                 ('"12-month lease" / "60 days\' notice" (line 16)', '0:48.45-0:49.95'), ('"I arrive" / "on Tuesday." (line 17)', '0:52.25-0:53.45')):
        item(n, 'must-read', em22, w, '22 m windows, 13.5 m, 45 mm')
    item('"Llego el martes." (line 17)', 'recognition', 22/LAW/1.334*pxpm(13.5, 45), '0:49.95-0:50.75', 'handwriting face at the word size')
    item('"Attention Is All You Need" (line 28)', 'must-read', 17.28*25.4/72*np.sin(np.radians(45))*1080*135/20.25/1000/0.48,
         '1:30.65-1:32.15', '17.28 pt Times Bold, 45 deg down, 0.48 m, 135 mm (r5_c10.py)')
    EM_B = 0.11
    item('the board: English, German, French (line 29)', 'recognition', EM_B*pxpm(6.05, 65), '1:36.4-1:37.5 at full size (r5_c11.py)', 'marker em 11 cm')
    item('"She poured coffee into her ___" and "cup" (line 30)', 'must-read (handwriting the line relies on)', EM_B*pxpm(5.5, 65), '1:38.1-1:40.6', '5.5 m, 65 mm')
    item('the callout sentence, arcs and "cup" (line 32)', 'must-read (handwriting the line relies on)', EM_B*pxpm(5.5, 65), '1:46.1-1:50.8', '5.5 m, 65 mm')
    em8 = 22/LAW/SPAN*pxpm(8, 35)
    item('"Meet me by the river" / "at six." (line 39)', 'must-read', MIN, '2:17.11-2:19.66 (em 63 at 11.3 m, 89 at 8 m)', 'r5_act4.py')
    item('"river" (line 40)', 'must-read', em8, '2:19.66-2:25.4', 'held at window scale by the crane')
    print(f'{"item":72s} {"kind":44s} {"em px":>6s}  result  when')
    for n, k, e, w, note in rows:
        print(f'{n:72s} {k:44s} {e:6.1f}  {"pass" if e >= MIN-0.05 else "FAIL"}    {w}; {note}')
    # widths that the new sizes change
    print('\nwidths at the new sizes (Lora SemiBold unless noted):')
    LHwin = 22/LAW*pxpm(8, 35)
    for s in ('hamburger', 'near me?', 'hamburger near me?'):
        print(f'  {s!r:24s} {lora.width(s, LHwin):5.0f} px at the window (opening 2.8 m = {2.8*pxpm(8,35):.0f} px; title-safe 1,728)')
    for s in ('The cat sat on the mat.', 'Die Katze saß auf der Matte.', 'Le chat était assis sur le tapis.', 'She poured coffee into her ___'):
        w_m = hand.width(s, 1.0)*hand.spacing/hand.upm*EM_B
        print(f'  {s!r:36s} {w_m:4.2f} m on the board = {w_m*pxpm(5.5,65):4.0f} px at 5.5 m and 65 mm (handwriting face)')
    print(f'  the bead row at rest (capsules, glyph line height {hero_px(7.3):.0f} px): '
          f'{sum(max(1.15*hero_px(7.3), lora.width(t, hero_px(7.3))+0.35*hero_px(7.3)) for t in ("ham","bur","ger","near","me","?"))+0.3*1.15*hero_px(7.3)*5:.0f} px wide')
