#!/usr/bin/env python3
"""Authoring tool (provenance only): collect the numbers measured on the review cut for Beats 021-025 into
tools/data_b021_025_measured.json. Inputs are the measurement outputs kept in polish/scratch-b5/t/
(template tracks of the yacht and runabout, the plane homography, the tilt pose fit). Frame numbers are cut
frames at 30 fps (frame 3643 = 121.433 s = start of B021)."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
T = ROOT.parent.parent.parent / 'scratch-b5' / 't'
ld = lambda f: sorted(json.load(open(T / f)))

# tilt pose (ChatGPT pose index fitted to the cut background, every 2nd frame; odd frames interpolate)
poses = [13.87, 17.6, 20.98, 25.55, 29.98, 32.74, 36.2, 38.91, 41.31, 44.62, 46.32, 49.78, 51.23, 54.36, 57.88, 59.98,
         61.51, 63.9, 65.11, 67.94, 70.89, 71.5, 74.26, 74.47, 75.69]
tilt = [[3776, 8.4], [3777, 11.1]] + [[3778 + 2 * i, p] for i, p in enumerate(poses)] + [[3828, 76.0]]

# yacht: tilt track (3780-3830), held, gone 3912-4350, then back (4364-4739)
y1 = {f: (cx, cy, s) for f, n, s, cx, cy, w, h in ld('tr_y1.json')}
y2 = {f: (cx, cy, s) for f, n, s, cx, cy, w, h in ld('tr_y2.json') if n > 0.9}
fr = []
d = [(y1[3782][k] - y1[3780][k]) / 2 for k in range(3)]
for c in (3777, 3778, 3779):
    fr.append([c] + [round(y1[3780][k] + d[k] * (c - 3780), 3) for k in range(3)])
for c in range(3780, 3831):
    if c in y1:
        fr.append([c] + [round(v, 3) for v in y1[c]])
fr.append([3912, 688.0, 444.0, 0.192])
for c in sorted(y2):
    if c >= 4364:
        fr.append([c] + [round(float(v), 3) for v in y2[c]])
yacht = {'frames': fr, 'opacity': [[3777, 1], [3887, 1], [3912, 0], [4350, 0], [4366, 1]],
         'pin': {'ref_scale': 0.192, 'dot_dy': 44.5, 'stick': 13.0, 'dot_r': 3.8, 'stick_w': 2, 'rgb': [45, 95, 63],
                 'shadow_dx': 3, 'shadow_dy': 47, 'shadow_scale': 1.0, 'shadow_opacity': 0.6}}

rb = {f: (cx, cy, s) for f, n, s, cx, cy, w, h in ld('tr_r3.json') if n > 0.9}
rfr = [[4545, 687.5, 450.9, 0.366]] + [[c] + [round(float(v), 3) for v in rb[c]] for c in sorted(rb)]
runabout = {'frames': rfr, 'opacity': [[4546, 0], [4562, 1]],
            'pin': {'ref_scale': 0.366, 'dot_dy': 37.8, 'stick': 11.0, 'dot_r': 3.8, 'stick_w': 2, 'rgb': [45, 95, 63],
                    'shadow_dx': 2, 'shadow_dy': 40, 'shadow_scale': 1.0, 'shadow_opacity': 0.6}}

data = {
    '_about': 'Numbers measured on the review cut (review-cut-2e35928.mp4, 30 fps) for Beats 021-025. Frame numbers are cut frames. '
              'Colours are final screen colours (the scene group that uses them undoes the stage grade).',
    'tilt_start': 3777, 'tilt_pose': tilt,
    'handoff_opacity': [[3776, 1], [3777, 0.92], [3778, 0.84], [3779, 0.61], [3780, 0.39], [3781, 0.18], [3782, 0.1], [3783, 0.06], [3784, 0.03], [3785, 0]],
    'views_grade_affine': [[0.9221, -0.0253, -0.0101], [0.1611, 1.0387, 0.0633], [-0.106, -0.0314, 0.9057], [-13.974, -12.652, -14.849]],
    'plane_homography': json.load(open(T / 'H132.json'))['H'],
    'grid': {'row_u': [-445, 495], 'col_v': [-300, 700], 'minor_rgb': [148, 142, 120], 'minor_w': 2, 'axis_rgb': [110, 118, 94], 'axis_w': 3},
    'plane': {'origin': [687.95, 489.2], 'axis_y': 489.2, 'col_slope': 0.171, 'col_icpt': 904.858,
              'col_top': 286, 'col_bottom': 562, 'yacht_pin_y': 546.7, 'ring_r': 3,
              'dash_rgb': [96, 140, 112], 'dash_w': 2, 'dash': '5 3',
              'col_up_draw': [4033, 4064], 'col_down_draw': [4036, 4056.5], 'col_foot_draw': [4056.5, 4062],
              'col_down_fade': [4160, 4200], 'col_down_a_opacity': [[4160, 1], [4200, 0], [4505, 0], [4524, 1]],
              'axis_ring_off': 4520,
              'hdash_x': [512, 997], 'hdash_rgb': [98, 107, 84], 'hdash_w': 2, 'hdash_dash': '9.5 5', 'hdash_draw': [4666, 4690],
              'highlight_rgb': [44, 101, 74], 'highlight_w': 3, 'highlight_draw': [3940, 3987],
              'vaxis_rgb': [91, 108, 81], 'vaxis_w': 2.5, 'vaxis_up_draw': [4157, 4169], 'vaxis_down_draw': [4274, 4285],
              'grid_fade': [3831, 3872], 'axis_fade': [3833, 3843],
              'tint': {'rgb': [98, 123, 108], 'alpha': 0.2, 'upper_opacity': [[4148, 0], [4180, 1], [4268, 1], [4290, 0.3]],
                       'lower_opacity': [[4268, 0], [4290, 1]]}},
    'labels': {'size': {'fade': [3929, 3940], 'why': 'the horizontal axis is named: size (B022).'},
               'longer-history': {'fade': [4146, 4164], 'why': 'the upper half is named (B023).'},
               'more-recent': {'fade': [4275, 4290], 'why': 'the lower half is named (B023).'}},
    'canoe_fade': [3887, 3912],
    'galleon': {'nudge': [[f, round(cx, 2), round(cy, 2)] for f, n, sc, cx, cy, w, h in ld('tr_g3.json')], 'rise': [4167, 4240], 'offset': 36, 'rest_centre': [990.48, 413.99], 'rect': [913, 320, 155, 188], 'image_from': 3828},
    'yacht': yacht, 'runabout': runabout,
    'badges': {'b1': {'frames': [3632, 3886], 'move': [3759, 3833], 'in': [3632, 3648], 'out': [3863, 3886], 'expand': [3700, 3721], 'ink': [3717, 3733]},
               'b2': {'frames': [4131, 4286], 'offset': 36, 'in': [4131, 4146], 'out': [4265, 4286]}},
}
A = 'assets/opening/'
# cut grade steps: 3x4 colour corrections (0..255) fitted on the static background (top band, left and right strips) between
# the cut and a system render without them (scratch-b5/gradefit.py on render r2, written to t/gradesteps.json)
gs = json.load(open(T / 'gradesteps.json')) if (T / 'gradesteps.json').exists() else []
data['grade_steps'] = gs
data['audio'] = json.load(open(ROOT / 'tools' / 'data_b021_025_audio.json')) if (ROOT / 'tools' / 'data_b021_025_audio.json').exists() else {'assets': [], 'clips': []}
data['editorial'] = json.load(open(ROOT / 'tools' / 'data_b021_025_editorial.json'))
(ROOT / 'tools' / 'data_b021_025_measured.json').write_text(json.dumps(data, indent=1))
print('ok', len(fr), 'yacht keys', len(rfr), 'runabout keys')
