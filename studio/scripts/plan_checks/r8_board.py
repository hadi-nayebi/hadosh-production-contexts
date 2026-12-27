"""Revision 8: the board passage (V4-18, editor's problem 1) and the window entry (V4-09).

Run: python3 r8_board.py              (output: out_rev8/r8_board.txt)

1. The board. In revision 7 the drift north (r5_c11.p11) carried the board's first sentences across the frame's left
   edge for six seconds (1:41-1:47), cut and low in contrast where the desk corner entered the ring. Revision 8: after
   "cup" (1:40.6) the four old sentences (the three translations and line 30's sentence) are erased on screen, south to
   north, in three overlapping eraser strokes (1:40.7-1:42.4), leaving smears (ghosting), while the drift keeps them
   wholly inside title-safe; then line 31's motif is drawn on the erased patch's north end as before (the board's
   grammar already erased a patch first). The drift north is re-keyed so every item is wholly inside title-safe from
   its first stroke to its last read, and nothing is cut by the frame edge at any time:
     keys (time, metres from the south wall, m/s): 1:36.4 1.00 0; 1:37.0 1.01 0.03; 1:38.1 1.10 0.08; 1:40.6 1.40 0.15;
     1:42.4 1.66 0.22; 1:43.6 2.15 0.55; 1:45.0 2.95 0.55; 1:46.1 3.45 0.30; 1:49.0 3.80 0.10; 1:50.4 3.93 0.08; 1:51.5 4.00 0
   (C2 through the keys, zero acceleration at each; R8-C12's back-out east carries the speed from 1:50.6).
   Printed: each item's span in frame against title-safe while it is on the board, and the drift's speed.
2. The window entry. The south east window's casements are open (§3); revision 8 draws the room through the opening at
   every distance (the lamp's pool, the desk, the paper, the dictionaries), never a flat honey fill, so the room grows in
   the opening as the camera comes in: printed, the opening's size on screen 1:26.3-1:28.9 (C10 as revision 7).
"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'boards'))
from common import herm5, project
import r5_c11 as R
import campath as CP

OUT = os.path.join(HERE, 'out_rev8', 'r8_board.txt')
LOG = []
def say(s=''): print(s); LOG.append(s)
def mmss(t): m = int(t//60); return f'{m}:{t-60*m:05.2f}'

K = [(96.4, 1.00, 0.0), (97.0, 1.01, 0.03), (98.1, 1.10, 0.08), (100.6, 1.40, 0.15), (102.4, 1.66, 0.22), (103.6, 2.15, 0.55),
     (105.0, 2.95, 0.55), (106.1, 3.45, 0.30), (109.0, 3.80, 0.10), (110.4, 3.93, 0.08), (111.5, 4.00, 0.0)]
_s = [herm5(K[i][1], K[i][2], 0.0, K[i+1][1], K[i+1][2], 0.0, K[i+1][0]-K[i][0]) for i in range(len(K)-1)]
def y8(t, d=0):
    i = min(max([j for j in range(len(K)-1) if K[j][0] <= t] or [0]), len(_s)-1)
    return float(_s[i](min(t, K[-1][0])-K[i][0], d))
HALF = 18.0/65.0*5.5            # the frame's half-width on the board at 5.5 m, 65 mm
TS = 0.9*HALF                   # title-safe half-width
PXM = 960/HALF                  # px per metre on the board

ITEMS = [('"The cat sat on the mat." and the German and French (recognition)', 0.30, 2.14, 96.90, 102.40, 'erased 1:40.7-1:42.4'),
         ('"She poured coffee into her ___" (read 1:38.1-1:39.6) and "cup" (to 1:40.6)', 0.45, 2.08, 97.60, 102.40, 'erased 1:40.7-1:42.4'),
         ('line 31: the motif and the two stacks (2.22-2.92 m along; drawn 1:42.5-1:44.8, glint 1:44.79)', 2.22, 2.92, 102.50, 105.52, ''),
         ('line 32: the callout\'s sentence (3.13-4.76 m; read from 1:46.1) and its arcs and "cup" (to 1:50.8)', 3.13, 4.76, 106.10, 110.82, '')]

def main():
    say('Revision 8: the board passage and the window entry (r8_board.py)\n')
    say(f'1. the drift north (frame half-width on the board {HALF:.3f} m, title-safe {TS:.3f} m, {PXM:.0f} px per metre)')
    for name, a, b, t0, t1, note in ITEMS:
        worst_l, worst_r = 9, 9
        for t in np.arange(t0, t1+1e-9, 0.02):
            c = y8(t)
            worst_l = min(worst_l, a-(c-TS)); worst_r = min(worst_r, (c+TS)-b)
        ok = worst_l >= 0 and worst_r >= 0
        say(f'  {name}: {mmss(t0)}-{mmss(t1)}: margin inside title-safe at its south end {worst_l*PXM:+.0f} px, at its north end {worst_r*PXM:+.0f} px: '
            f'{"inside throughout" if ok else "CUT"}{"; " + note if note else ""}')
    # rev 7 for comparison: the old sentences until 1:47.3 (the reviewer's cut)
    cut7 = [t for t in np.arange(100.0, 108.0, 0.02) if R.p11(t)-HALF > 0.30 and R.p11(t)-HALF < 2.14]
    say(f'  revision 7 for comparison: the old sentences crossed the frame\'s left edge {mmss(cut7[0])}-{mmss(cut7[-1])} ({cut7[-1]-cut7[0]:.1f} s)')
    tt = np.arange(96.4, 111.5, 0.01); vv = np.array([y8(t, 1) for t in tt])
    k = int(vv.argmax())
    say(f'  the drift: peak {vv[k]:.2f} m/s ({vv[k]*PXM:.0f} px/s) at {mmss(tt[k])} (line 31: no text read; revision 7 0.42 m/s, 263 px/s); '
        f'while a text is read (1:38.1-1:40.6, 1:46.1-1:50.8) at most {max(abs(y8(t, 1)) for t in list(np.arange(98.1, 100.6, 0.01))+list(np.arange(106.1, 110.82, 0.01)))*PXM:.0f} px/s (cap 300); '
        f'never under {min(vv[(tt > 97.2) & (tt < 111.0)])*PXM:.0f} px/s from 1:37.2 to 1:51.0 (rule 10)')
    say('  the erasure: three overlapping strokes, each 0.6 s, south to north (1:40.7-1:41.3, 1:41.2-1:41.8, 1:41.8-1:42.4), each a soft')
    say('  smear 0.35 m tall that leaves ghosting at 6-10 % luminance where the writing was; the first stroke begins after "cup" (1:40.6)')
    say('\n2. the window entry (the south east window, 1.0 x 1.3 m, sill 7.9 m, centre y +80.0 m; C10 as revision 7)')
    for t in (86.28, 86.8, 87.3, 87.8, 88.2, 88.5, 88.7, 88.9, 89.1):
        o, p, y, f = CP.cam_at(t)
        c = [project(o, p, y, f, (-700.0, 80.0+dy, z)) for dy in (-0.5, 0.5) for z in (7.9, 9.2)]
        if min(cc[2] for cc in c) <= 0:
            say(f'  {mmss(t)}: the camera is through the opening'); continue
        w = max(cc[0] for cc in c)-min(cc[0] for cc in c); h = max(cc[1] for cc in c)-min(cc[1] for cc in c)
        say(f'  {mmss(t)}: the opening {w:5.0f} x {h:5.0f} px ({min(w*h/(1920*1080), 1.0)*100:5.1f} % of the frame); the room drawn through it')
    say('  the casements open flat against the brick (§3); inside, the lamp\'s pool, the desk, the paper and the dictionaries at room')
    say('  luminance (0.20-0.45, the window\'s warmth from the lamp and a faint honey on the sill where the thread enters), so the room')
    say('  is seen through the opening as it grows to fill the frame; nothing is cross-faded in (§2.5: no dissolve).')
    with open(OUT, 'w') as fh:
        fh.write('\n'.join(LOG)+'\n')

if __name__ == '__main__':
    main()
