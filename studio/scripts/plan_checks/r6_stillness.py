"""Revision 6: the stillness estimate, rebuilt on the rules reviewer's grid metric and calibrated against the
measured frozen stretch of animatic v2 (review-rules-v2.md R2-01; measured by r6_measure_animatic.py).

Why revision 5's estimate missed R2-01: it added up changed pixels over the whole frame, so a busy strip along
the bottom edge "moved" the frame while 80 % of it sat still. Revision 6 estimates change per cell of a 4 x 4
grid, as the reviewer measured:
  per 0.5 s step and per cell, share changed = 1 - (1 - camera term) x product over moving elements (1 - c x f),
    camera term = texture share of the cell x min(1, image speed x 0.5 s / texture spacing),
    c = the share of the cell the element covers, f = min(1, its speed x 0.5 s / its feature size);
  a cell is ACTIVE above 2 %; the frame is NEAR-STILL (the reviewer's rule) when the mean share is under 4 %
  and at most one grid row is active, and MOSTLY UNCHANGED (revision 6's rule for the client's "no stretch over
  2 s where most of the frame is unchanged") when fewer than 8 of the 16 cells are active.
  The gate: no run of either kind longer than 2.0 s, anywhere in the film.

Calibration: the surface classes' texture shares and the texture spacing were set so that the plan as the v2
animatic DREW it reproduces the reviewer's measurements (part 1 below prints estimate against measurement for the
calibration stretches); in particular 0:16.6-0:26.2 must come out near-still and mostly unchanged, as measured.
The same constants then estimate revision 6 (part 2). The render's frame difference decides.
Run: python3 r6_stillness.py
"""
import os
import numpy as np
import v8_times as V
from common import *
import r6_cams as C

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = {'f': 0.015, 's': 0.22, 'd': 0.55, 'x': 0.0}   # flat gradient / soft painted relief / detailed (windows, text); x = empty
W_TEX = 40.0                                          # px between texture features in the soft painted world
ALL, NONE = [0, 1, 2, 3], []

def grid_share(cam_rows, tex_rows, sources, t):
    """cam_rows: image speed (px/s) per grid row; tex_rows: 4-char surface classes; sources: active elements"""
    share = np.zeros((4, 4))
    for r in range(4):
        cam = TEX[tex_rows[r]]*min(1.0, cam_rows[r]*0.5/W_TEX)
        for c in range(4):
            keep = 1-cam
            for (t0, t1, rows, cols, cov, sp, w, _) in sources:
                if t0 <= t < t1 and r in rows and c in cols:
                    keep *= 1-cov*min(1.0, sp*0.5/w)
            share[r, c] = 1-keep
    return share

def verdict(share):
    act = share > 0.02
    near = share.mean() < 0.04 and act.any(axis=1).sum() <= 1
    most = act.sum() < 8
    return act.sum(), share.mean(), near, most

def runs(ts, mask):
    out, start, n = [], None, 0
    for t, m in zip(ts, mask):
        if m:
            if n == 0: start = t
            n += 1
        else:
            if n: out.append((start, n*0.1)); n = 0
    if n: out.append((start, n*0.1))
    return out

# ======================= part 1: calibration, the plan as animatic v2 drew it =======================
def v2_layout(t):
    """the v2 animatic as drawn (review-rules-v2.md, review-story-v2.md, animatic-notes.md), for the calibration stretches"""
    if 2.9 <= t < 9.2:      # lines 2-3: a flat brown underside (faint lobes) over a city sliver; the camera cranes at 260 px/s
        return [260]*4, 'ffff' if t >= 5.0 else 'ffsd', [
            (2.9, 9.4, [1, 2], [1, 2], 0.10, 40, 8, 'hero line / split beads (tracked; glyph edges reflow)'),
            (2.9, 9.2, ALL, ALL, 0.004, 60, 6, 'rising words as sparse dashes'),
            (6.68, 9.4, [1], [1, 2], 0.12, 60, 10, 'the split and the crack')]
    if 16.6 <= t < 26.2:    # lines 6-8: 80 % flat wall face, the strip and specks along the bottom edge; camera 1 px/s
        return [1]*4, 'fffs', [
            (16.6, 26.2, [3], ALL, 0.01, 40, 4, 'sheets as 3-5 px specks'),
            (18.5, 20.1, [3], ALL, 0.30, 14, 6, 'the strip filling'),
            (16.6, 26.2, [3], ALL, 0.01, 40, 6, 'far words (texture)'),
            (24.95, 26.2, [3], ALL, 0.002, 1536, 25, 'the glint (did not register)')]
    if 29.24 <= t < 35.65:  # line 10: copies of the strip climbing the face, staggered; camera 1 px/s
        return [1]*4, 'ffff', [
            (29.24, 35.65, ALL, ALL, 0.10, 150, 6, 'copies climbing (each travels the whole face)')]
    if 43.11 <= t < 51.84:  # lines 14-17: the truck along the top floor (230 px/s), two rooms in frame
        return [230]*4, 'fddf', [
            (43.11, 51.84, [1, 2], ALL, 0.05, 80, 8, 'answers forming, inputs lifting, figures')]
    if 98.07 <= t < 110.82: # lines 30-32: the drift north along a white board (120 px/s), sparse marker
        return [120]*4, 'fdds', [
            (98.07, 110.82, [1, 2], [1, 2], 0.03, 120, 6, 'marker drawing on, arcs, "cup"')]
    return None

CAL = [('lines 2-3 underside, 0:05.9-0:09.7', 5.9, 9.7), ('lines 6-8 wall, 0:16.6-0:26.2', 16.6, 26.2),
       ('line 10 copies, 0:29.24-0:35.65', 29.24, 35.65), ('lines 14-17 rooms, 0:43.11-0:51.84', 43.11, 51.84),
       ('lines 30-32 board, 1:38.07-1:50.82', 98.07, 110.82)]

# ======================= part 2: revision 6 =======================
def c3_rows(t):
    """C3 (revision 6): image speed per grid row; rows 0-1 hold the face, rows 2-3 the coast and the city under the
    deck (1.2-3.3 km: translation at 0.55 of the face's rate) while the camera is tilted down"""
    o, p, _, f = C.cam_c3(t); D = o[0]-1850.0; k = pxpm(D, f)
    lat, vert = abs(C.c3_vy(t))*k, abs(C.c3_vz(t))*k
    dp = abs(C.c3_pitch(t+0.01)-C.c3_pitch(t))/0.01*540/halfv(f)
    face = np.hypot(np.hypot(lat, vert), dp)
    city = np.hypot(np.hypot(0.55*lat, 0.55*vert), dp)
    return [face, face, city, city]

def cam_img5(t):
    """revision 5's per-segment image speed at the frame's outer third (r5_stillness.py), for unchanged segments"""
    K = [(0.0, 2.4, 40), (2.4, 9.0, 260), (9.0, 13.1, 420), (13.1, 35.4, 1), (35.4, 36.0, 60), (36.0, 43.0, 600),
         (43.0, 52.5, 230), (52.5, 53.45, 60), (53.45, 60.6, 380), (60.6, 61.0, 60), (61.0, 67.3, 240), (67.3, 74.0, 420),
         (74.0, 79.4, 300), (79.4, 90.6, 500), (90.6, 92.15, 70), (92.15, 97.0, 700), (97.0, 111.5, 120),
         (111.5, 114.5, 150), (114.5, 126.5, 450), (126.5, 127.3, 40), (127.3, 134.0, 500), (134.0, 136.3, 55),
         (136.3, 138.6, 110), (138.6, 139.7, 40), (139.7, 144.4, 200), (144.4, 145.4, 60)]
    for a, b, v in K:
        if a <= t < b: return v
    return 0

def r6_layout(t):
    """(camera px/s per row, surface classes per row, moving elements) for revision 6 at time t"""
    S6 = []   # (t0, t1, rows, cols, cov, speed px/s, feature px, label)
    if t < 2.4:
        return [cam_img5(t)]*4, 'sdds', [(0.9, 2.6, [1, 2], [1, 2], 0.25, 120, 8, 'her line lifting off and re-flowing')]
    if t < 9.2:   # lines 1-3: the crane; the underside drawn as lobes with glow pockets and wisps (class s), city below early
        tex = 'ssds' if t < 5.0 else 'ssss'
        S6 = [(2.4, 9.4, [1, 2], [1, 2], 0.10, 40, 8, 'the hero line (tracked), its rise and rest'),
              (2.9, 13.1, ALL, [0, 1, 2, 3], 0.03, 60, 6, 'rising words, glyph-texture lines, clear of the hero line'),
              (5.0, 9.4, [0, 1], ALL, 0.06, 30, 20, 'glow pockets brightening where words enter the base'),
              (6.68, 9.4, [1], [1, 2], 0.12, 60, 10, 'the split, the crack, the beads sinking in')]
        return [cam_img5(t)]*4, tex, S6
    if t < 13.1:
        return [cam_img5(t)]*4, 'sssd', [(9.0, 13.1, ALL, ALL, 0.03, 60, 6, 'rising words over the city')]
    if t < 16.9:  # line 5: the sink, the film as a sheet with its glint, the swell (r6_act1.py part 1)
        S6 = [(12.5, 13.7, ALL, ALL, 0.40, 900, 40, 'the deck sinking (face edge and top surface)'),
              (13.7, 14.21, [2, 3], ALL, 0.02, 1500, 20, 'the glint crossing the film sheet'),
              (13.7, 14.21, [2, 3], ALL, 0.06, 40, 20, 'the film sheet\'s churn and the coast lights'),
              (14.21, 16.71, ALL, ALL, 0.40, 370, 40, 'the swell'),
              (13.1, 36.0, [0], ALL, 0.06, 20, 20, 'ambient: the billowed top rolling')]
        return [1, 1, 1, 1], 'sssd', S6
    if t < 35.4:  # lines 6-10: C3 revision 6
        cam = c3_rows(t)
        tex = 'ssdd' if 18.0 <= t < 26.5 else 'sssd'
        S6 = [(16.9, 24.4, [2, 3], ALL, 0.05, 70, 30, 'sheets lifting from the windows (20-75 px), converging on the foot'),
              (17.4, 24.3, [1, 2], ALL, 0.10, 14, 6, 'the strip filling at the frame centre'),
              (24.95, 26.2, [1, 2], ALL, 0.02, 1536, 25, 'the glint, warm-white 14 px core'),
              (25.9, 27.5, ALL, ALL, 0.22, 500, 60, 'the band of light climbing the face'),
              (27.5, 28.11, [2, 3], ALL, 0.05, 30, 6, 'the strip\'s top edge brightening'),
              (28.11, 34.9, ALL, ALL, 0.10, 150, 6, 'copies climbing the face'),
              (13.1, 36.0, [0, 1], ALL, 0.06, 20, 20, 'ambient: the face\'s cumulus columns boiling, the top rolling')]
        return cam, tex, S6
    if 83.61 <= t < 84.6:   # the slow phase of the rewind: camera 0.45/s (about 300 px/s at the frame's outer third)
        return [300]*4, 'sddd', [(83.61, 85.0, [1, 2, 3], ALL, 0.10, 300, 10, 'beads lifting off the roofs and climbing (12-40 px)'),
                                 (83.61, 84.75, [0], ALL, 0.30, 400, 40, 'the far wall slumping into the base; the town\'s light turning'),
                                 (84.75, 85.6, ALL, ALL, 0.30, 600, 80, 'the film clearing outward: shade to open dusk light')]
    if 134.4 <= t < 136.3:  # line 38: two windows, the push 11 -> 9.5 m (about 60 px/s at the edges), figures acting
        return [60]*4, 'dddd', [(134.4, 136.3, [1, 2], ALL, 0.06, 80, 10, 'the son\'s reply forming, the dish passing, her typing')]
    if 139.66 <= t < 145.4:  # line 40: C1's own curve (r6_act4.py)
        return [max(200, cam_img5(t))]*4, 'sddd', [(139.66, 145.4, [1], [1, 2], 0.05, 40, 8, '"river" rising (tracked)')]
    return None

def r6_generic(t):
    """unchanged stretches: revision 5's moving elements, spread over the rows they occupy"""
    G = [(39.87, 43.4, [0, 1, 2], ALL, 0.05, 300, 8, 'the first rain'), (41.0, 54.0, [1, 2], ALL, 0.05, 120, 8, 'rooms warming, answers, inputs'),
         (43.4, 61.0, ALL, ALL, 0.04, 200, 6, 'rain on every roof'), (53.66, 59.0, [1, 2, 3], ALL, 0.06, 80, 20, 'ring wave / answer sweep'),
         (61.64, 66.6, [1, 2, 3], ALL, 0.08, 400, 10, 'current and warming waves'), (67.6, 74.0, ALL, ALL, 0.20, 60, 30, 'break walls, deck top churn'),
         (74.63, 79.4, ALL, ALL, 0.15, 80, 6, 'night lights spreading'), (79.36, 83.61, ALL, ALL, 0.10, 40, 6, 'honey points blooming'),
         (84.6, 90.6, ALL, ALL, 0.10, 200, 20, 'the trail, the building growing'), (90.6, 92.15, [1, 2], [1, 2], 0.02, 20, 10, 'the lamp, the page'),
         (92.15, 97.0, ALL, ALL, 0.10, 100, 10, 'dictionaries and the board passing'),
         (98.0, 111.0, [1, 2], [1, 2], 0.03, 120, 6, 'marker drawing on'), (102.5, 105.52, [1, 2], [1, 2], 0.04, 35, 6, 'line 31 drawn round the motif'),
         (111.5, 119.0, ALL, ALL, 0.08, 200, 8, 'the drawing alight; the town\'s text streaming (150+ lines)'),
         (116.8, 123.0, [0, 1], [1, 2], 0.08, 120, 20, 'the column and the seed'),
         (120.4, 125.3, ALL, ALL, 0.08, 300, 20, 'showers, the film spreading'), (125.3, 127.6, ALL, ALL, 0.40, 380, 40, 'the swell'),
         (127.6, 134.4, ALL, ALL, 0.04, 200, 6, 'rain on every roof'), (136.3, 139.7, [1, 2], ALL, 0.05, 80, 8, 'her message, the push')]
    TEXG = 'fddf'           # conservative: as v2 drew these scenes (flat top and bottom rows)
    return [cam_img5(t)]*4, TEXG, G

def estimate(layout_fn, ts):
    out = []
    for t in ts:
        L = layout_fn(t)
        if L is None: L = r6_generic(t)
        cam, tex, src = L
        out.append(verdict(grid_share(cam, tex, src, t)))
    return out

if __name__ == '__main__':
    M = np.load(os.path.join(HERE, 'out_rev6', 'animatic_v2_grid.npz'))['R']    # t, whole, cells, rows
    print('== part 1: calibration against animatic v2 (the plan as drawn), the reviewer\'s grid metric ==')
    print('  stretch                                  estimate: mean cells  near-still  mostly-unch.   measured: mean cells  near-still  mostly-unch.')
    for name, a, b in CAL:
        ts = np.arange(a, b, 0.1)
        E = estimate(lambda t: v2_layout(t), ts)
        m = (M[:, 0] >= a) & (M[:, 0] < b)
        mnear = ((M[m, 1] < 0.04) & (M[m, 3] <= 1)).mean(); mmost = (M[m, 2] < 8).mean()
        print(f'  {name:40s}  {np.mean([e[0] for e in E]):6.1f}       {np.mean([e[2] for e in E])*100:5.0f} %     {np.mean([e[3] for e in E])*100:5.0f} %'
              f'            {M[m,2].mean():6.1f}       {mnear*100:5.0f} %     {mmost*100:5.0f} %')
    print('  -> the estimate calls 0:16.6-0:26.2 near-still and mostly unchanged, as measured (the reviewer\'s 9.6 s frozen wall);')
    print('     revision 5\'s whole-frame estimate called the same stretch moving (1.1-2.4 %, no run over 2 s).')

    print('\n== part 2: revision 6, every line (scenes revision 6 does not restage use the conservative v2-like classes "fddf") ==')
    ts = np.arange(0.0, 145.4, 0.1)
    E = estimate(r6_layout, ts)
    near = [e[2] for e in E]; most = [e[3] for e in E]; cells = np.array([e[0] for e in E]); mean = np.array([e[1] for e in E])
    print(' line  time             min cells  mean cells  longest near-still  longest mostly-unchanged')
    worst = 0.0
    for n, s, e, txt in V.lines():
        m = (ts >= s-0.3) & (ts <= e+0.3)
        rn = max((d for a, d in runs(ts[m], np.array(near)[m])), default=0.0)
        rm = max((d for a, d in runs(ts[m], np.array(most)[m])), default=0.0)
        worst = max(worst, rn, rm)
        mm = (M[:, 0] >= s-0.3) & (M[:, 0] <= e+0.3)
        vn = max((d for a, d in runs(M[mm, 0], (M[mm, 1] < 0.04) & (M[mm, 3] <= 1))), default=0.0)
        vm = max((d for a, d in runs(M[mm, 0], M[mm, 2] < 8)), default=0.0)
        print(f' {n:3d}  {V.mmss2(s)}-{V.mmss2(e)}  {cells[m].min():6.0f}     {cells[m].mean():6.1f}        {rn:4.1f} s              {rm:4.1f} s'
              f'        (v2 measured: {M[mm,2].mean():4.1f} cells, runs {vn:.1f} / {vm:.1f} s)')
    allr = [(a, d) for a, d in runs(ts, np.array(near) | np.array(most)) if d > 0.5]
    print('\n stretches of either kind over 0.5 s, whole film:', ', '.join(f'{V.mmss(a)} ({d:.1f} s)' for a, d in allr) or 'none')
    print(f' longest: {max((d for _, d in allr), default=0):.1f} s (the gate fails any over 2.0 s)')
    print(' lines 6-8 (0:16.9-0:27.6) in detail: cells active per 0.5 s step')
    for t in np.arange(16.9, 27.7, 0.7):
        i = int(round(t*10)); print(f'   {V.mmss2(t)}: {cells[i]:2.0f} of 16 cells, mean change {mean[i]*100:4.1f} %')
    print('\n sensitivity: lines 6-8 if the face were drawn as v2 drew it (a flat gradient, class f) instead of with its cumulus columns:')
    def flat_face(t):
        L = r6_layout(t)
        if L is None or not (16.9 <= t < 27.6): return L
        cam, tex, src = L
        return cam, 'ff' + tex[2:], [x for x in src if 'cumulus' not in x[7]]
    Ef = estimate(flat_face, np.arange(16.9, 27.6, 0.1))
    cf = [e[0] for e in Ef]
    print(f'   cells active {min(cf):.0f}-{max(cf):.0f} of 16 (mean {np.mean(cf):.1f}); mostly-unchanged steps {sum(e[3] for e in Ef)} of {len(Ef)}: '
          'so the plan requires the columns (face luminance varying 6 % or more at 40-120 px): with them every cell moves')
