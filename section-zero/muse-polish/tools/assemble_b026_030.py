#!/usr/bin/env python3
"""Authoring tool (run once, locally; provenance only): extend the Beats 001-025 scene with Beats 026-030
(2:37.967-3:13.733). Writes JSON only - no pixels.

Inputs (all data):
  system/scenes/section-zero-b001-025.json   batch-5 scene (unchanged up to 157.967 s)
  tools/data_b026_030_measured.json          every number measured on the review cut (frames at 30 fps)
  tools/data_b021_025_measured.json          batch-5 measurements (plane homography, runabout pin, grade steps)
  tools/assets_b026_030.meta.json            sizes of the assets gathered by assets_b026_030.py
Output: system/scenes/section-zero-b001-030.json. After this runs, the JSON is the source of truth.
Rule kept: nothing before 157.967 s changes (new keys are appended after the old last keys, new layers start
at or after 157.967 s).
"""
import json, pathlib, hashlib, copy
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
SC = ROOT / 'system' / 'scenes'
S = json.loads((SC / 'section-zero-b001-025.json').read_text())
M = json.loads((ROOT / 'tools' / 'data_b026_030_measured.json').read_text())
M5 = json.loads((ROOT / 'tools' / 'data_b021_025_measured.json').read_text())
META = json.loads((ROOT / 'tools' / 'assets_b026_030.meta.json').read_text())
FPS = 30.0
T0, END = 157.9667, 193.7333
F0 = 4739


def tc(c, d=0.0):
    return round((c + d) / FPS, 6)


def r(x, n=3):
    return round(float(x), n)


def lin_keys(fr_vals, n=3):
    out = []
    for c, v in fr_vals:
        out.append([tc(c), r(v, n)] if not out else [tc(c), r(v, n), 'linear'])
    return out


def hold_keys(fr_vals, n=3):  # value switches exactly on its frame
    out, last = [], None
    for c, v in fr_vals:
        v = r(v, n)
        if v != last:
            out.append([tc(c, -0.25), v, 'hold'] if out else [tc(c, -0.25), v])
            last = v
    return out


def thin(fr_vals, tol):
    """drop samples a straight line through their kept neighbours already gives"""
    if len(fr_vals) < 3:
        return fr_vals
    out = [fr_vals[0]]
    for i in range(1, len(fr_vals) - 1):
        a, b, c = out[-1], fr_vals[i], fr_vals[i + 1]
        k = (b[0] - a[0]) / (c[0] - a[0])
        if abs(a[1] + (c[1] - a[1]) * k - b[1]) > tol:
            out.append(b)
    out.append(fr_vals[-1])
    return out


def color(rgb):
    return 'rgb(%d,%d,%d)' % tuple(int(round(v)) for v in rgb)


def ell(cx, cy, rx, ry):
    return 'M %.2f %.2f a %.2f %.2f 0 1 0 %.2f 0 a %.2f %.2f 0 1 0 %.2f 0' % (cx - rx, cy, rx, ry, 2 * rx, rx, ry, -2 * rx)


def find(n, id_):
    if n.get('id') == id_:
        return n
    for c in n.get('children', []):
        x = find(c, id_)
        if x:
            return x


def add_asset(aid, rel):
    S['assets'][aid] = {'src': rel, 'sha256': hashlib.sha256((SC / rel).read_bytes()).hexdigest()}


def append(track_owner, key, new_keys):
    """append keys after an existing track's last key (earlier keys untouched); a constant becomes keys"""
    tr = track_owner.setdefault('tracks', {})
    old = tr.get(key)
    if old is None:
        tr[key] = new_keys
        return
    if not isinstance(old, list):
        old = [[tc(F0 - 1), old]]
    assert new_keys[0][0] > old[-1][0], (track_owner['id'], key)
    tr[key] = old + new_keys


def series(s, f0=None, f1=None, lo=0.0, hi=1.0):
    return [(f, min(hi, max(lo, a))) for f, a in s if (f0 is None or f >= f0) and (f1 is None or f <= f1)]


for aid, rel in META['copied'].items():
    add_asset('cer-' + aid, rel)
add_asset('canoe-hull', META['canoe_hull']['src'])

two = find(S['root'], 'two-numbers')
plane = find(two, 'plane-marks')
vessels = find(two, 'vessels')
H5 = M5['plane']
O = M['origin']

# ------------------------------------------------------------------ the runabout finishes its slide left (B026)
RB = M5['runabout']; pin = RB['pin']; sref = pin['ref_scale']
fr = [row for row in M['runabout_track'] if row[0] > F0]
fr = [fr[i] for i in range(len(fr)) if i == len(fr) - 1 or i < 12 or fr[i][1] != fr[i - 1][1]][:13] + [fr[-1]]
img = find(vessels, 'runabout'); shd = find(vessels, 'runabout-shadow'); pn = find(vessels, 'runabout-pin')
w0, h0 = img['box'][2], img['box'][3]
sw, sh = shd['box'][2], shd['box'][3]
append(img, 'x', [[tc(f), r(cx - w0 / 2, 2), 'linear'] for f, cx, cy, s in fr])
append(img, 'y', [[tc(f), r(cy - h0 / 2, 2), 'linear'] for f, cx, cy, s in fr])
append(shd, 'x', [[tc(f), r(cx + pin['shadow_dx'] * s / sref - sw / 2, 2), 'linear'] for f, cx, cy, s in fr])
append(shd, 'y', [[tc(f), r(cy + pin['shadow_dy'] * s / sref - sh / 2, 2), 'linear'] for f, cx, cy, s in fr])
append(pn, 'x', [[tc(f), r(cx - 10, 2), 'linear'] for f, cx, cy, s in fr])
append(pn, 'y', [[tc(f), r(cy + pin['dot_dy'] * s / sref - 60, 2), 'linear'] for f, cx, cy, s in fr])
run_end = fr[-1]
img['why'] += ' It finishes its slide left at the start of B026 (keys after 157.967 s).'

# ------------------------------------------------------------------ the yacht swells once: "It's larger" (B029)
Y = find(vessels, 'motor-yacht'); yw, yh = Y['box'][2], Y['box'][3]
yp = [row for row in M['yacht_pulse']]
yp = [[5403, yp[0][1], yp[-1][2], yp[-1][3]]] + yp + []
append(Y, 'x', [[tc(f), r(cx - yw / 2, 2), 'linear'] for f, cx, cy, s in yp])
append(Y, 'y', [[tc(f), r(cy - yh / 2, 2), 'linear'] for f, cx, cy, s in yp])
append(Y, 'scale', [[tc(f), r(s, 4), 'linear'] for f, cx, cy, s in yp])
Y['why'] += ' In B029 it swells by 14% and settles back ("It\'s larger"), anchored near its pin.'

# ------------------------------------------------------------------ the size-axis highlight is dimmed when B026 starts
hl = find(plane, 'size-axis-galleon')
dimk = M['axis_highlight_dim']
append(hl, 'opacity', [[tc(F0, -0.25), 1], [tc(F0, -0.2), dimk[0][1], 'hold']] + [[tc(f), a, 'linear'] for f, a in dimk[1:]] + [[tc(4752), 0, 'linear']])

# ------------------------------------------------------------------ B026 projections: size line, column, row
SL = M['size_line']
ext = [(f, x) for f, x in SL['extent'] if x is not None]
hx0, hx1 = SL['hidden_x']
fa = max(f for f, x in ext if x <= hx0 and f < 4826); fb = min(f for f, x in ext if x >= hx1)
ext = [(f, x) for f, x in ext if f <= fa or f >= fb]          # behind the yacht the end is hidden: interpolate through
L = SL['x1'] - SL['x0']
draw = thin([(f, (x - SL['x0']) / L) for f, x in ext], 0.004)
op = thin(series(SL['opacity'], 4855, 4884) + [(4885, 0)], 0.01)
size_line = {'id': 'size-line', 'type': 'path', 'time': [tc(ext[0][0] - 1.5), tc(4886)],
             'path': {'d': 'M %.2f %.2f L %.2f %.2f' % (SL['x0'], SL['y'], SL['x1'], SL['y']),
                      'strokes': [{'color': color(SL['rgb']), 'width': SL['w'], 'cap': 'butt'}]},
             'tracks': {'draw': [[tc(ext[0][0] - 1), 0]] + [[tc(f), r(v, 4), 'linear'] for f, v in draw], 'opacity': lin_keys(op, 3)},
             'why': '"On the line, we could arrange these boats by size": the old size line is drawn again over the axis (B026)'}
RR = M['runabout_ring']
ring_run = {'id': 'runabout-size-ring', 'type': 'path', 'time': [tc(4789), tc(4886)],
            'path': {'d': ell(*RR['c'], *RR['r']), 'strokes': [{'color': color(RR['rgb']), 'width': RR['w']}]},
            'tracks': {'opacity': lin_keys(thin(series(RR['opacity'], 4789, 4885), 0.02), 3)},
            'why': 'a ring marks where the runabout sits on that line: its size alone (B026)'}
C = M['column']
def col_x(y):
    return H5['col_slope'] * y + H5['col_icpt']
axis_y = H5['axis_y']
up = [(f, y) for f, y in C['up_extent'] if y is not None]
f_first = up[0][0]
up_draw = thin([(f, (axis_y - y) / (axis_y - C['top'])) for f, y in up], 0.004)
lo = [(f, y) for f, y in C['low_extent'] if y is not None]
col_op = thin(series(C['opacity'], 4960, 4981) + [(4982, 0)], 0.01)
column = {'id': 'size-column-solid', 'type': 'group', 'time': [tc(f_first - 3), tc(4983)], 'tracks': {'opacity': lin_keys(col_op, 3)},
          'why': 'the galleon and the yacht are joined by a solid line: the same size, different histories (B026)', 'children': [
    {'id': 'size-column-solid-up', 'type': 'path', 'path': {'d': 'M %.2f %.2f L %.2f %.2f' % (col_x(axis_y), axis_y, col_x(C['top']), C['top']),
                                                       'strokes': [{'color': color(C['rgb']), 'width': C['w'], 'cap': 'butt'}]},
     'tracks': {'draw': [[tc(f_first - 2.5), 0]] + [[tc(f), r(v, 4), 'linear'] for f, v in up_draw]},
     'why': 'drawn up from the axis to the galleon'},
    {'id': 'size-column-solid-down', 'type': 'path', 'path': {'d': 'M %.2f %.2f L %.2f %.2f' % (col_x(axis_y), axis_y, col_x(C['bottom']), C['bottom']),
                                                         'strokes': [{'color': color(C['rgb']), 'width': C['w'], 'cap': 'butt'}]},
     'tracks': {'draw': [[tc(4901), 0], [tc(lo[-1][0]), 1, 'linear']]},
     'why': 'then down from the axis to the yacht (mostly behind the yacht\'s hull)'}]}
RW = M['row']
rex = [(f, x) for f, x in RW['extent'] if x is not None]
x0r = min(x for f, x in rex)
row_draw = thin([(f, (RW['x1'] - x) / (RW['x1'] - x0r)) for f, x in rex], 0.004)
row_op = thin(series(RW['opacity'], 4962, 4990), 0.01)
row = {'id': 'recent-row-solid', 'type': 'path', 'time': [tc(rex[0][0] - 2), 1e9],
       'path': {'d': 'M %.2f %.2f L %.2f %.2f' % (RW['x1'], RW['y'], x0r, RW['y']), 'strokes': [{'color': color(RW['rgb']), 'width': RW['w'], 'cap': 'butt'}]},
       'tracks': {'draw': [[tc(rex[0][0] - 1), 0]] + [[tc(f), r(v, 4), 'linear'] for f, v in row_draw], 'opacity': lin_keys(row_op, 3)},
       'why': 'the yacht and the runabout are joined along their row: the same history, different sizes (B026). '
              'It fades to a faint trace that stays (the cut keeps it at about a fifth).'}

# ------------------------------------------------------------------ arrows from the origin (B027-B030)
AR = M['arrows']; hd = AR['head']


def arrow(name, ext_key, why, opacity=None, time_end=1e9, up_side=-1, solid=False, perp_key=None, late_stripe=False):
    ang, Lfull = AR['rays'][name]
    e = [(f, x) for f, x in M['arrows']['extent'][ext_key] if x > 0]
    # drop the few frames where the tip was masked by another arrow (tip distance must not go backwards)
    clean = []
    for f, x in e:
        if not clean or x >= clean[-1][1]:
            clean.append((f, x))
    e = thin(clean, 0.6)
    Ls = Lfull - hd['len'] + 2
    shaft_draw = [[tc(e[0][0] - 1), 0]] + [[tc(f), r(min(1, max(0, (x - hd['len'] + 2) / Ls)), 4), 'linear'] for f, x in e]
    head_x = [[tc(e[0][0] - 1), -hd['len']]] + [[tc(f), r(x - hd['len'], 2), 'linear'] for f, x in e]
    dy = up_side * AR['light_off']
    pp = AR.get('perp', {}).get(perp_key or name, 0)   # shaft centre offset across the ray (px), measured
    g = {'id': 'arrow-' + name, 'type': 'group', 'box': [O[0], O[1], 0, 0], 'origin': [0, 0],
         'time': [tc(e[0][0] - 1.5), time_end], 'tracks': {'angle': ang},
         'why': why, 'children': [
             {'id': 'arrow-' + name + '-shaft', 'type': 'path', 'box': [0, r(-10 + pp, 2), Ls, 20],
              'path': {'d': 'M 0 10 L %.2f 10' % Ls, 'strokes': [
                  {'color': color(AR['solid']['rgb']), 'width': AR['solid']['w'], 'cap': 'butt'}] if solid else [
                  {'color': color(AR['rgb_dark']), 'width': AR['w'], 'cap': 'butt'},
                  {'color': color(AR['rgb_light']), 'width': AR['light_w'], 'cap': 'butt', 'dy': dy}]},
              'tracks': {'draw': shaft_draw}, 'why': 'shaft: solid dark brown' if solid else 'shaft: dark brown with a light stripe on its upper side'},
             {'id': 'arrow-' + name + '-head', 'type': 'path', 'box': [0, r(-10 + pp, 2), hd['len'], 20],
              'path': {'d': 'M %.2f 10 L 0 %.2f L 0 %.2f Z' % (hd['len'], 10 - hd['half'], 10 + hd['half']),
                       'strokes': [{'color': color(AR['rgb_dark']), 'width': 1}], 'fill': {'color': color(hd['rgb'])}},
              'tracks': {'x': head_x, 'y': r(-10 + pp, 2)}, 'why': 'the head rides the growing tip'}]}
    if late_stripe:
        LS = AR['late_stripe']
        g['children'].insert(1, {'id': 'arrow-' + name + '-stripe', 'type': 'path', 'box': [0, r(-10 + pp, 2), Ls, 20],
            'path': {'d': 'M 0 10 L %.2f 10' % Ls, 'strokes': [{'color': color(LS['rgb']), 'width': LS['w'], 'cap': 'butt', 'dy': up_side * LS['dy']}]},
            'tracks': {'draw': shaft_draw, 'opacity': lin_keys(LS['opacity'], 3)}, 'why': 'a light centre stripe fades in on the shaft late in B029'})
    if opacity:
        g['tracks']['opacity'] = opacity
    return g


def dim_keys(name):
    s = thin([(f, a) for f, a in M['arrows']['dim'][name] if f >= 5310], 0.012)
    return [[tc(5309), 1]] + [[tc(f), r(min(1, a), 3), 'linear'] for f, a in s]


arrows = {'id': 'arrows', 'type': 'group', 'time': [tc(5024), 1e9],
          'why': 'directions: an arrow from the centre to each boat (B027-B030); under the vessels, over the plane lines', 'children': [
    arrow('galleon', 'galleon', 'first arrow: from the centre to the galleon (B027); dims when the canoe and kayak are asked about (B029)', dim_keys('galleon')),
    arrow('yacht', 'yacht', 'second arrow, to the yacht (B027); dims in B029', dim_keys('yacht')),
    arrow('runabout', 'runabout', 'third arrow, to the runabout (B027); dims in B029', dim_keys('runabout'), up_side=1),
    arrow('kayak', 'kayak', 'the kayak\'s arrow (B029): it points almost the same way as the canoe\'s', None, up_side=1, solid=True, late_stripe=True),
    arrow('canoe', 'canoe', 'the canoe\'s arrow (B029)', None, up_side=1, solid=True, late_stripe=True),
    arrow('yacht', 'yacht_emph', '"Its arrow points a different way": the yacht\'s arrow is drawn again over its dimmed copy (B029)',
          None, solid=True, perp_key='yacht-again'),
]}
OD = M['origin_dot']
arrows['children'].append({'id': 'origin-dot', 'type': 'path', 'box': [OD['c'][0] - 10, OD['c'][1] - 8, 20, 16], 'origin': [0.5, 0.5],
    'time': [tc(OD['opacity'][0][0]), 1e9],
    'path': {'d': ell(10, 8, *OD['r']), 'strokes': [{'color': color(OD['rim']), 'width': OD['rim_w']}], 'fill': {'color': color(OD['fill'])}},
    'tracks': {'scale': lin_keys(OD['scale'], 3), 'opacity': lin_keys(OD['opacity'], 3)},
    'why': 'the centre is marked just before the arrows leave it (B027)'})
arrows['time'][0] = tc(OD['opacity'][0][0] - 1)
arrows['children'][-2]['id'] = 'arrow-yacht-again'
for ch in arrows['children'][-2]['children']:
    ch['id'] = ch['id'].replace('arrow-yacht', 'arrow-yacht-again')

# ------------------------------------------------------------------ rings (ripples) and the pair ellipse
RG = M['rings']


def ring_node(key, id_, why, f0, f1, tail=None, width=2):
    g = RG[key]
    width = g.get('w', width)
    s = [(f, min(1, max(0, a))) for f, a in g['opacity'] if f0 <= f <= f1]
    if tail:
        s += tail
    st = {'color': color(g['rgb']), 'width': width}
    if g.get('dash'):
        st['dash'] = g['dash']; st['cap'] = 'butt'
    return {'id': id_, 'type': 'path', 'time': [tc(f0), tc(s[-1][0] + 1)],
            'path': {'d': ell(*g['c'], *g['r']), 'strokes': [st]},
            'tracks': {'opacity': hold_keys(s, 2)}, 'why': why}


rings = {'id': 'pulses', 'type': 'group', 'time': [tc(5240), 1e9], 'why': 'rings that pulse on a point the narration asks about', 'children': [
    ring_node('origin', 'pulse-origin', '"Which way would their arrows point?": the centre pulses (B028)', 5246, 5289, [(5290, 0)]),
    ring_node('yacht', 'pulse-yacht', '"Now look at the yacht": its point pulses (B029)', 5390, 5417, [(5418, 0)]),
    ring_node('kayak-pin', 'pulse-kayak', 'the kayak\'s point pulses before the two are grouped (B030)', 5623, 5710,
              [(5711 + i, 0.42 * (1 - i / 13)) for i in range(14)]),
    ring_node('canoe-pin', 'pulse-canoe', 'and the canoe\'s point (B030)', 5623, 5710, [(5711 + i, 0.42 * (1 - i / 13)) for i in range(14)]),
    ring_node('pair', 'pair-ellipse', '"alike in more than one way": a dashed ring gathers the kayak and canoe (B030); it stays faint after the cut at 5724',
              5652, 5812),
]}
for k in ('pulse-kayak', 'pulse-canoe'):  # the pin pulses read 0.42 once the pair ring arrives; flat from there
    n = find(rings, k)
    n['tracks']['opacity'] = hold_keys([(f, min(1, max(0, a))) for f, a in RG['kayak-pin']['opacity'] if 5623 <= f < 5637] + M['pin_pulse_tail'], 2)
    n['time'] = [tc(5623), tc(M['pin_pulse_tail'][-1][0] + 1)]

# ------------------------------------------------------------------ kayak and canoe (B028)
PS = M['pin_style']


def floating(name, asset, size, d, why):
    tr = d['track']; s = d['scale']
    w, h = size
    keys = thin([(f, cx) for f, cx, cy, sc in tr], 0.3)
    fx = [f for f, _ in keys]
    keys_y = thin([(f, cy) for f, cx, cy, sc in tr], 0.3)
    frames = sorted(set(fx) | set(f for f, _ in keys_y))
    byf = {row[0]: row for row in tr}
    pos = [(f, byf[f][1], byf[f][2]) for f in frames]
    X = lambda dx: lin_keys([(f, cx + dx) for f, cx, cy in pos], 2)
    Yk = lambda dy: lin_keys([(f, cy + dy) for f, cx, cy in pos], 2)
    po, lo_, so = d['pin_off'], d['leader_off'], d['shadow_off']
    shw, shh = META['shadow_size']
    op = thin([(f, min(1, max(0, a))) for f, a in d['opacity']], 0.01) + [(d['opacity'][-1][0] + 1, 1)]
    return {'id': name + '-set', 'type': 'group', 'time': [tc(op[0][0] - 1), 1e9], 'tracks': {'opacity': lin_keys(op, 3)}, 'why': why, 'children': [
        {'id': name + '-shadow', 'type': 'image', 'asset': 'cer-atlas-%s-shadow' % name, 'box': [0, 0, shw, shh],
         'tracks': {'x': X(so[0] - shw / 2), 'y': Yk(so[1] - shh / 2), 'opacity': d['shadow_opacity']},
         'why': 'soft contact shadow on the plane (package shadow art)'},
        {'id': name + '-leader', 'type': 'path', 'box': [0, 0, 1, 1],
         'path': {'d': 'M %.2f %.2f L %.2f %.2f' % (lo_[0], lo_[1], po[0], po[1]),
                  'strokes': [{'color': color(PS['leader_rgb']), 'width': PS['leader_w'], 'dash': PS['leader_dash'], 'cap': 'butt'}]},
         'tracks': {'x': X(0), 'y': Yk(0)}, 'why': 'a dashed leader from the hull down to its point on the plane'},
        {'id': name + '-pin', 'type': 'path', 'box': [0, 0, 1, 1],
         'path': {'d': ell(po[0], po[1], *PS['r']), 'strokes': [{'color': color(PS['rgb']), 'width': PS['w']}]},
         'tracks': {'x': X(0), 'y': Yk(0)}, 'why': 'its point: a small ring on the plane'},
        {'id': name, 'type': 'image', 'asset': asset, 'box': [0, 0, w, h], 'origin': [0.5, 0.5],
         'tracks': {'x': X(-w / 2), 'y': Yk(-h / 2), 'scale': s}, 'why': why},
    ]}


kw, kh = META['kayak_size']; cw, ch_ = META['canoe_hull']['size']
canoe = floating('canoe', 'canoe-hull', [cw, ch_], M['canoe'],
                 'the canoe: a small boat with a long history; it appears on the size line, then rises into the longer-history half (B028)')
kayak = floating('kayak', 'cer-atlas-kayak', [kw, kh], M['kayak'],
                 'the kayak: small, long history; it appears beside the canoe and rises with it (B028)')
vessels['children'] += [kayak, canoe]

plane['children'] += [size_line, ring_run, column, row]
# the dashed recent row is carried on to the runabout's new place as the solid row fades (B026)
plane['children'].append({'id': 'recent-row-extension', 'type': 'path', 'time': [tc(4962), 1e9],
                          'path': {'d': 'M %.2f %.2f L %.2f %.2f' % (H5['hdash_x'][0], H5['yacht_pin_y'], x0r, H5['yacht_pin_y']),
                                   'strokes': [{'color': color(H5['hdash_rgb']), 'width': H5['hdash_w'], 'dash': H5['hdash_dash'], 'cap': 'butt'}]},
                          'tracks': {'opacity': [[tc(4963), 0], [tc(4985), 1, 'linear']]},
                          'why': 'the dashed row now reaches the runabout (it slid left in B026)'})
ti = two['children'].index(vessels)
two['children'].insert(ti, arrows)
two['children'].insert(ti + 1, rings)

# ------------------------------------------------------------------ labels dim at the splice into B031's lead-in
LBd = M['labels_dim']
for k in ('size', 'longer-history', 'more-recent'):
    n = find(two, 'label-' + k)
    append(n, 'opacity', [[tc(LBd['frame'], -0.5), 1], [tc(LBd['frame'], -0.25), LBd[k], 'hold']])

# ------------------------------------------------------------------ cut grade steps (B029-B030)
def compose(Cm, Sg):
    Sm = np.array([Sg[0:5], Sg[5:10], Sg[10:15]], float)
    A = np.array(Cm)[:, :3]; b = np.array(Cm)[:, 3] / 255
    Mx = A @ Sm; Mx[:, 4] += b
    return [r(float(v), 5) for v in Mx.ravel()] + [0, 0, 0, 1, 0]
SG = S['grade']['keys'][0][1] if False else None
# the stage grade before the batch-5 steps: recover it the same way batch 5 did (last key before its steps)
SG = M5_SG = json.loads((SC / 'section-zero-b001-020.json').read_text())['grade']['keys'][-1][1]
C_last = np.array(M5['grade_steps'][-1][1], float)              # cut-vs-system fit of the last batch-5 pass
for f, key in M['grade_steps_rel']:
    Cn = np.array(M['grade_fits'][key], float)                   # this pass vs. the pass before 5368 (cut vs cut)
    A = Cn[:, :3] @ C_last[:, :3]; b = Cn[:, :3] @ C_last[:, 3] + Cn[:, 3]
    S['grade']['keys'].append([tc(f - 0.5), compose(np.c_[A, b], SG), 'hold'])

# ------------------------------------------------------------------ audio
AF = {it['name']: it for it in M['audio_fit']['items']}
add_asset('take-30', META['take30'])
add_asset('score-bed-6', META['bed'])
K = 0.70711   # the fit read both mono sources through an ffmpeg mono->stereo upmix (x 1/sqrt 2); the player pans at x 1
def g(n):
    return r(sum(AF[n]['gain']) / 2 * K, 4)
S['audio'] += [
    {'id': 'dialogue-b026-027', 'asset': 'dialogue-stem-b021', 'time': [T0, 169.6], 'sourceStart': 161.4667, 'gain': g('stem-b026-027'),
     'why': 'B026-B027 lines: ChatGPT\'s clean dialogue stem, same 3.5 s offset as B023-B025.'},
    {'id': 'dialogue-b028', 'asset': 'dialogue-stem-b021', 'time': [169.6, 176.5], 'sourceStart': 173.5, 'gain': g('stem-b028'),
     'why': 'B028 line, same stem; the cut closes 0.4 s of pause before it.'},
    {'id': 'dialogue-b029', 'asset': 'dialogue-stem-b021', 'time': [176.5, 186.1], 'sourceStart': 180.9, 'gain': g('stem-b029'),
     'why': 'B029 lines, same stem; the cut closes another 0.5 s.'},
    {'id': 'take-30', 'asset': 'take-30', 'time': [186.37, 192.69], 'sourceStart': 0, 'gain': g('take-30'),
     'why': 'B030 line: the cut uses ChatGPT\'s separate take 30 (Cost-and-Phrase-Source), not the stem\'s older line.'},
    {'id': 'score-bed-6', 'asset': 'score-bed-6', 'time': [T0, END], 'gain': 1.0,
     'why': 'STAND-IN music bed for Beats 026-030: the review cut minus the placed voice, until the real score is placed (pending Hadi).'},
]

# ------------------------------------------------------------------ editorial
ED = json.loads((ROOT / 'tools' / 'data_b026_030_editorial.json').read_text())
beats = {b['id']: b for b in S['beats']}
for bid, ed in ED.items():
    b = beats[bid]
    b['visual']['layers'] = ed['layers']
    b['audio'] = ed['audio']
    b['written']['on_screen_text'] = ed['on_screen_text']
    b['written']['on_screen_text_note'] = 'draft: needs Hadi - read from the cut frames'
    b['status'] = 'built in system (batch 6, section-zero-b001-030.json; awaiting Hadi review)'

S['duration'] = END
S['title'] = 'Section Zero - Beats 001-030 (0:00.000-3:13.733), faithful rebuild of the current cut'
S['_readme'][0] = 'Section Zero, Beats 001-030 (0:00.000-3:13.733). This one file is the directorial/editorial layer: every decision about the video lives here.'
S['provenance'] += (' Batch 6 (B026-B030, 2026-12-10): kayak and shadows from the ceramic atlas, canoe = ChatGPT\'s tilt-end canoe still '
                    'cropped to the hull, take 30 from Cost-and-Phrase-Source; arrows, rings, projection lines, moves and every time '
                    'measured on the review cut (tools/measure_b026_030.py -> tools/data_b026_030_measured.json, tools/assemble_b026_030.py).')
(SC / 'section-zero-b001-030.json').write_text(json.dumps(S, indent=1, ensure_ascii=False))
print('wrote', len(json.dumps(S)), 'bytes; two-numbers:', [c['id'] for c in two['children']])
