#!/usr/bin/env python3
"""Authoring tool (run once, locally; provenance only): measure Beats 026-030 on the review cut and write
tools/data_b026_030_measured.json. Every number here is read off the cut (frames at 30 fps, frame N = N/30 s).
Inputs (polish/scratch-b6/, made by the scripts beside them):
  cut.npy                      cut frames 4734-5822 (RGB)
  t/tr_run.json                runabout track (template match, ceramic speedboat art), 4739-4790
  t/tr_canoe.json, tr_kayak.json, tr_yacht.json   canoe hull / kayak / yacht tracks
  t/ext_b027.json, ext_b029.json, ext_emph.json   arrow tip distance from the origin per frame (extent.py)
  t/alphas.json, arrow_dim.json                    opacity fits (alphas.py: least squares against before/after frames)
  t/gsteps.json                                    whole-picture brightness steps (gsteps.py)
  afit_b6.json                                     voice placement and gains (afit_b6.py)
"""
import json, pathlib
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
S6 = ROOT.parent.parent.parent / 'scratch-b6'
J = lambda p: json.loads((S6 / p).read_text())
mm = np.load(S6 / 'cut.npy', mmap_mode='r')
F = lambda f: mm[f - 4734].astype(np.float32)


def size_line_extent():
    """right end of the brown line drawn over the size axis (rows 486-492), 4778-4840"""
    bg = F(4775); out = []
    for f in range(4778, 4841):
        row = (bg[486:493] - F(f)[486:493]).sum(2).max(0)
        on = np.nonzero(row > 60)[0]
        out.append([f, int(on.max()) if len(on) else None])
    return out


def column_extent():
    """solid green column on the galleon's size column: top end of the upper part, bottom end of the lower part"""
    cx = lambda y: 0.171 * y + 904.858
    bg = F(4860); up, lo = [], []
    for f in range(4866, 4912):
        im = F(f); ys = []
        for y in range(290, 547):
            xi = int(round(cx(y)))
            if max((bg[y, xi + k] - im[y, xi + k]).sum() for k in (-1, 0, 1)) > 45: ys.append(y)
        ys = np.array(ys)
        u = ys[ys < 474]; l = ys[ys > 520]
        up.append([f, int(u.min()) if len(u) else None]); lo.append([f, int(l.max()) if len(l) else None])
    return up, lo


def row_extent():
    bg = F(4915); out = []
    for f in range(4915, 4952):
        seg = np.abs(bg[544:549, 390:1010] - F(f)[544:549, 390:1010]).sum(2).max(0) > 40
        xs = np.nonzero(seg)[0] + 390
        out.append([f, int(xs.min()) if len(xs) else None])
    return out


up, lo = column_extent()
tr = lambda p: [[r[0], round(r[3], 3), round(r[4], 3), round(r[2], 4)] for r in J(p)]   # [frame, cx, cy, scale]
ext = {**J('t/ext_b027.json'), **J('t/ext_b029.json'), **J('t/ext_emph.json')}
D = {
    '_about': 'Beats 026-030 measured on review-cut-2e35928.mp4 (frames at 30 fps). Screen px at 1280x720.',
    'origin': [687.95, 489.2],
    'runabout_track': tr('t/tr_run.json'),
    'size_line': {'x0': 285, 'x1': 1090, 'y': 489.5, 'rgb': [98, 80, 46], 'w': 4, 'extent': size_line_extent(),
                  'hidden_x': [939, 1059], 'opacity': J('t/alphas.json')['size_line_fade']},
    'runabout_ring': {'c': [408.0, 488.6], 'r': [11.8, 5.1], 'rgb': [98, 80, 46], 'w': 1.6, 'opacity': J('t/alphas.json')['runabout_ring']},
    'axis_highlight_dim': None,
    'column': {'rgb': [53, 99, 70], 'w': 3.5, 'top': 333, 'bottom': 542, 'up_extent': up, 'low_extent': lo,
               'opacity': J('t/alphas.json')['column_fade']},
    'row': {'rgb': [53, 99, 70], 'w': 3.5, 'y': 546.6, 'x0': 400, 'x1': 991, 'extent': row_extent(),
            'opacity': J('t/alphas.json')['row_fade']},
    'arrows': {'rgb_dark': [100, 66, 28], 'rgb_light': [160, 131, 83], 'w': 5.5, 'light_w': 1.4, 'light_off': 1.2,
               'head': {'len': 16, 'half': 6.5, 'rgb': [122, 84, 44]},
               'rays': {'galleon': [-30.6, 313], 'yacht': [10.82, 299], 'runabout': [168.68, 284],
                        'kayak': [-157.86, 307], 'canoe': [-153.3, 247]},
               'extent': ext, 'dim': J('t/arrow_dim.json')},
    'rings': {'origin': {'c': [687.4, 488.6], 'r': [15.3, 7.8], 'rgb': [116, 95, 65], 'opacity': J('t/alphas.json')['origin_ring']},
              'yacht': {'c': [999.0, 547.1], 'r': [16.2, 8.3], 'rgb': [104, 92, 70], 'opacity': J('t/alphas.json')['yacht_ring']},
              'kayak-pin': {'c': [398.5, 370.1], 'r': [12.0, 6.3], 'rgb': [122, 111, 83], 'opacity': J('t/alphas.json')['kayak_pin_ring']},
              'canoe-pin': {'c': [463.8, 374.5], 'r': [12.0, 6.3], 'rgb': [122, 111, 83], 'opacity': J('t/alphas.json')['kayak_pin_ring']},
              'pair': {'c': [432.2, 368.1], 'r': [49.5, 27.4], 'rgb': [96, 140, 112], 'dash': '6 4', 'opacity': J('t/alphas.json')['group_ellipse']}},
    'kayak': {'track': tr('t/tr_kayak.json'), 'scale': 0.335, 'opacity': J('t/alphas.json')['kayak_fade'],
              'pin_off': [45.0, 30.8], 'leader_off': [5.25, 16.1], 'shadow_off': [5, 29], 'shadow_opacity': 0.5},
    'canoe': {'track': tr('t/tr_canoe.json'), 'scale': 0.94, 'opacity': J('t/alphas.json')['canoe_fade'],
              'pin_off': [-45.0, 39.8], 'leader_off': [-6.4, 23.9], 'shadow_off': [5, 33], 'shadow_opacity': 0.5},
    'pin_style': {'rgb': [55, 68, 46], 'r': [5.5, 2.6], 'w': 2, 'leader_rgb': [85, 80, 60], 'leader_w': 1.6, 'leader_dash': '3 3'},
    'yacht_pulse': tr('t/tr_yacht.json'),
    'labels_dim': {'frame': 5724, 'longer-history': 0.28, 'more-recent': 0.28},
    'grade_steps_rel': [[5368, '5377-5616'], [5617, '5617-5636'], [5637, '5637-5723'], [5724, '5724-5724'],
                        [5725, '5725-5725'], [5726, '5726-5812']],
    'grade_fits': J('t/gsteps.json'),
    'audio_fit': J('afit_b6.json'),
}
(ROOT / 'tools' / 'data_b026_030_measured.json').write_text(json.dumps(D, indent=0))
print('size line', D['size_line']['extent'][::6]); print('col up', up[::4]); print('col low', lo[::4]); print('row', D['row']['extent'][::4])
