#!/usr/bin/env python3
"""Authoring tool (run once, locally; provenance only): extend the Beats 001-020 scene with Beats 021-025
(2:01.433-2:37.967). Writes JSON only - no pixels.

Inputs (all data):
  system/scenes/section-zero-b001-020.json   batch-4 scene (unchanged up to 121.433 s, except the "[8" tag)
  tools/data_b021_025_measured.json          every number measured on the review cut (frames at 30 fps)
  tools/assets_b021_025.meta.json            sizes of the assets made by assets_b021_025.py
  polish/src/ceramic-direction/timeline.json ChatGPT's registered tilt views (read as data: rectangles only)
Output: system/scenes/section-zero-b001-025.json. After this runs, the JSON is the source of truth.
"""
import json
import numpy as np, pathlib, copy, hashlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SC = ROOT / 'system' / 'scenes'
S = json.loads((SC / 'section-zero-b001-020.json').read_text())
M = json.loads((ROOT / 'tools' / 'data_b021_025_measured.json').read_text())
META = json.loads((ROOT / 'tools' / 'assets_b021_025.meta.json').read_text())
CER = ROOT.parent.parent.parent / 'src' / 'ceramic-direction'
T = json.loads((CER / 'timeline.json').read_text())
FPS = 30.0
END = 157.9667
P0, P1 = 8, 76


def tc(c, d=0.0):          # frame number of the cut -> scene time (s)
    return round((c + d) / FPS, 6)


def r(x, n=3):
    return round(float(x), n)


def E(x, a, b):
    t = min(1, max(0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def fade(a, b, v0=0, v1=1, ease='smooth'):  # keys for a fade between cut frames a and b
    return [[tc(a), v0], [tc(b), v1, ease]]


def fk(keys):  # keys in cut frames -> seconds
    return [[tc(k[0]), k[1]] + list(k[2:]) for k in keys]


def hold_keys(fr_vals, n=3):  # per-frame values -> 'hold' keys (value changes exactly on its frame)
    out, last = [], None
    for c, v in fr_vals:
        v = r(v, n)
        if v != last:
            out.append([tc(c, -0.25), v, 'hold'] if out else [tc(c, -0.25), v])
            last = v
    return out


def lin_keys(fr_vals, n=3):
    out = []
    for c, v in fr_vals:
        out.append([tc(c), r(v, n)] if not out else [tc(c), r(v, n), 'linear'])
    return out


H = M['plane_homography']


def P(u, v):  # plane (u right, v up, 100 per grid cell, origin at the axis crossing) -> screen
    x = H[0][0] * u + H[0][1] * v + H[0][2]
    y = H[1][0] * u + H[1][1] * v + H[1][2]
    w = H[2][0] * u + H[2][1] * v + H[2][2]
    return (x / w, y / w)


def seg(a, b):
    return 'M %.2f %.2f L %.2f %.2f' % (a[0], a[1], b[0], b[1])


assets = S['assets']
def add_asset(aid, rel):
    p = SC / rel
    assets[aid] = {'src': rel, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()}


MD = 'assets/opening/muse-derived/b021-025/'
CD = 'assets/opening/ceramic-direction/'
for aid, rel in META['copied'].items():
    add_asset('cer-' + aid, rel)
for k in ['motor-yacht', 'badge-plate-body', 'badge-plate-cap', 'badge-open', 'badge-suffix', 'badge-close']:
    add_asset(k, MD + k + '.webp')
for k in META['labels']:
    add_asset('standin-label-' + k, MD + 'standin/label-' + k + '.webp')

# ------------------------------------------------------------------ grades
SG = S['grade']['keys'][-1][1]                       # stage grade after 38.967 s (constant to the end)
INV = [1 / SG[0], 0, 0, 0, -SG[4] / SG[0], 0, 1 / SG[6], 0, 0, -SG[9] / SG[6], 0, 0, 1 / SG[12], 0, -SG[14] / SG[12], 0, 0, 0, 1, 0]
INV = [r(v, 6) for v in INV]
Mg = M['views_grade_affine']                          # out = [r,g,b,1] . M (0..255)
VG = [r(Mg[0][0], 4), r(Mg[1][0], 4), r(Mg[2][0], 4), 0, r(Mg[3][0] / 255, 5),
      r(Mg[0][1], 4), r(Mg[1][1], 4), r(Mg[2][1], 4), 0, r(Mg[3][1] / 255, 5),
      r(Mg[0][2], 4), r(Mg[1][2], 4), r(Mg[2][2], 4), 0, r(Mg[3][2] / 255, 5), 0, 0, 0, 1, 0]

# ------------------------------------------------------------------ camera (tilt) pose
pose = M['tilt_pose']               # [[cut frame, ChatGPT pose], ...]
S['tracks']['tilt-pose'] = lin_keys([(c, p - P0) for c, p in pose], 3)
units = {c['id']: c for c in T['root']['children']}['unit-two-numbers']
VL = {c['id']: c for c in units['children']}


def views_node(lid, why, extra=None):
    n = {'id': lid, 'type': 'views', 'interpolate': 'blend', 'tracks': {'pose': {'use': 'tilt-pose'}},
         'views': [['cer-' + VL[lid]['views'][p][0]] + [r(v, 3) for v in VL[lid]['views'][p][1:5]] for p in range(P0, P1 + 1)],
         'why': why}
    if extra:
        n.update(extra)
    return n


def color(rgb):
    return 'rgb(%d,%d,%d)' % tuple(int(round(v)) for v in rgb)


def path(id_, d, strokes, why, tracks=None, time=None, fill=None):
    n = {'id': id_, 'type': 'path', 'path': {'d': d, 'strokes': strokes}, 'why': why}
    if fill:
        n['path']['fill'] = fill
    if tracks:
        n['tracks'] = tracks
    if time:
        n['time'] = time
    return n


def boxed_path(id_, pts_d, box, strokes, why, tracks=None, time=None):
    n = path(id_, pts_d, strokes, why, tracks, time)
    n['box'] = box
    return n


G = M['grid']
T0 = tc(M['tilt_start'] - 0.5)           # first tilt frame (3777)
gcol = color(G['minor_rgb']); acol = color(G['axis_rgb'])

# grid lines (screen-space, constant width as in the cut)
rows = []
for v in range(-300, 701, 100):
    if v == 0:
        continue
    rows.append(seg(P(G['row_u'][0], v), P(G['row_u'][1], v)))
cols = []
for u in range(-400, 401, 100):
    if u == 0:
        continue
    cols.append(seg(P(u, G['col_v'][0]), P(u, G['col_v'][1])))

# ------------------------------------------------------------------ vessels
def track_keys(tr, key):
    return lin_keys([(f, v) for f, v in tr], 3)


ys = META['yacht_size']
Y = M['yacht']                       # per-frame [frame, cx, cy, s]


def vessel_nodes(prefix, asset, size, frames, shadow_asset, shadow_size, pin, why, opacity, time):
    """one vessel = image + contact shadow + pin (stick and dot), all following the same per-frame centre/scale"""
    w0, h0 = size
    s_ref = pin['ref_scale']
    img = {'id': prefix, 'type': 'image', 'asset': asset, 'box': [0, 0, w0, h0], 'origin': [0.5, 0.5],
           'tracks': {'x': lin_keys([(f, cx - w0 / 2) for f, cx, cy, s in frames], 2),
                      'y': lin_keys([(f, cy - h0 / 2) for f, cx, cy, s in frames], 2),
                      'scale': lin_keys([(f, s) for f, cx, cy, s in frames], 4)},
           'why': why}
    sw, sh = shadow_size
    shd = {'id': prefix + '-shadow', 'type': 'image', 'asset': shadow_asset, 'box': [0, 0, sw, sh], 'origin': [0.5, 0.5],
           'tracks': {'x': lin_keys([(f, cx + pin['shadow_dx'] * s / s_ref - sw / 2) for f, cx, cy, s in frames], 2),
                      'y': lin_keys([(f, cy + pin['shadow_dy'] * s / s_ref - sh / 2) for f, cx, cy, s in frames], 2),
                      'scale': lin_keys([(f, pin['shadow_scale'] * s / s_ref) for f, cx, cy, s in frames], 4),
                      'opacity': pin['shadow_opacity']},
           'why': 'contact shadow under the ' + prefix + ' (package shadow art), rides with it'}
    L = pin['stick'] ; R = pin['dot_r']
    pn = {'id': prefix + '-pin', 'type': 'path', 'box': [0, 0, 20, 60], 'origin': [0.5, 0],
          'path': {'d': 'M 10 %.2f L 10 %.2f' % (60 - L, 60 - R), 'strokes': [{'color': color(pin['rgb']), 'width': pin['stick_w'], 'cap': 'butt'}]},
          'children': [{'id': prefix + '-pin-dot', 'type': 'path', 'box': [0, 0, 20, 60],
                        'path': {'d': 'M %.2f 60 a %.2f %.2f 0 1 0 %.2f 0 a %.2f %.2f 0 1 0 %.2f 0' % (10 - R, R, R, 2 * R, R, R, -2 * R),
                                 'fill': {'color': color(pin['rgb'])}}, 'why': 'pin head on the plane'}],
          'tracks': {'x': lin_keys([(f, cx - 10) for f, cx, cy, s in frames], 2),
                     'y': lin_keys([(f, cy + pin['dot_dy'] * s / s_ref - 60) for f, cx, cy, s in frames], 2),
                     'scale': lin_keys([(f, s / s_ref) for f, cx, cy, s in frames], 4)},
          'why': 'the pin that ties the ' + prefix + ' to its point on the plane'}
    g = {'id': prefix + '-set', 'type': 'group', 'time': time, 'tracks': {'opacity': opacity}, 'children': [shd, pn, img],
         'why': why}
    return g


def compress(frames, tol=0.02):
    """drop per-frame samples that a straight line through their neighbours already gives (keeps keys few)"""
    if len(frames) < 3:
        return frames
    out = [frames[0]]
    for i in range(1, len(frames) - 1):
        a, b, c = out[-1], frames[i], frames[i + 1]
        k = (b[0] - a[0]) / (c[0] - a[0])
        if any(abs(a[j] + (c[j] - a[j]) * k - b[j]) > tol * (1 if j < 3 else 0.01) for j in range(1, 4)):
            out.append(b)
    out.append(frames[-1])
    return out


yacht_frames = compress(Y['frames'])
yacht = vessel_nodes('motor-yacht', 'motor-yacht', ys, yacht_frames, 'cer-atlas-yacht-shadow', [144, 34], Y['pin'],
                     'the modern yacht: on the line it stood at size 4; it leaves with the canoe, then comes back as a large modern '
                     'yacht, slides right to the galleon\'s size and drops below the line (B021-B024)',
                     fk(Y['opacity']), [T0, 1e9])
RB = M['runabout']
run = vessel_nodes('runabout', 'cer-atlas-speedboat', [379, 108], compress(RB['frames']), 'cer-atlas-speedboat-shadow', [137, 34],
                   RB['pin'], 'the runabout: a small modern motorboat placed on the modern side (B025)', fk(RB['opacity']),
                   [tc(RB['frames'][0][0] - 1), 1e9])

GA = M['galleon']
gal_frames = [(f, cx, cy, 1.0) for f, cx, cy in GA['nudge']]   # the galleon nudges as its size is traced (B022)
for c in range(GA['rise'][0] - 1, GA['rise'][1] + 2):
    t = (c + GA['offset'] - 4145) / 30
    s = E(t, 1.95, 4.32); z = 0.72 * s
    py = 489 - 256 * z / (1 + 0.16 * z); k = 1 - (489 - py) * 0.00056
    gal_frames.append((c, 688 + k * 302.48, py + k * (GA['rest_centre'][1] - 489), k))
gx, gy, gw, gh = GA['rect']
galleon = {'id': 'galleon', 'type': 'image', 'asset': 'cer-camera-galleon-76', 'box': [gx, gy, gw, gh], 'origin': [0.5, 0.5],
           'time': [tc(GA['image_from'] - 0.5), 1e9],
           'tracks': {'x': lin_keys([(c, cx - gw / 2) for c, cx, cy, k in gal_frames], 2),
                      'y': lin_keys([(c, cy - gh / 2) for c, cx, cy, k in gal_frames], 2),
                      'scale': lin_keys([(c, k) for c, cx, cy, k in gal_frames], 4)},
           'why': 'the galleon nudges when its size is traced (B022), then keeps its size coordinate but rises into the longer-history half (B022-B023): its x stays on '
                  'the size column while the plane carries it up; scale shrinks with distance'}

# ------------------------------------------------------------------ plane overlays
D = M['plane']
def ring(cx, cy, rr):
    return 'M %.2f %.2f a %.2f %.2f 0 1 0 %.2f 0 a %.2f %.2f 0 1 0 %.2f 0' % (cx - rr, cy, rr, rr, 2 * rr, rr, rr, -2 * rr)


def col_x(y):  # the dashed size column (u = 300) in screen space
    return D['col_slope'] * y + D['col_icpt']


up_top, axis_y, low_bot, pin_y = D['col_top'], D['axis_y'], D['col_bottom'], D['yacht_pin_y']
dcol = color(D['dash_rgb'])
def colpath(y0, y1):
    return 'M %.2f %.2f L %.2f %.2f' % (col_x(y0), y0, col_x(y1), y1)


def boxed(id_, x0, y0, x1, y1, d_abs, strokes, why, tracks=None, time=None, fill=None):
    """a path in screen coordinates inside its own box (so reveal tracks clip along that box)"""
    import re
    nums = re.split(r'(\s+)', d_abs)
    out, k = [], 0
    toks = d_abs.split()
    res = []; i = 0; mode = None
    while i < len(toks):
        tkn = toks[i]
        if tkn.isalpha():
            mode = tkn; res.append(tkn); i += 1
            if mode in 'ML':
                res += ['%.2f' % (float(toks[i]) - x0), '%.2f' % (float(toks[i + 1]) - y0)]; i += 2
            elif mode == 'a':
                res += toks[i:i + 7]; i += 7
            continue
        if mode in 'ML':
            res += ['%.2f' % (float(toks[i]) - x0), '%.2f' % (float(toks[i + 1]) - y0)]; i += 2
        elif mode == 'a':
            res += toks[i:i + 7]; i += 7
    n = {'id': id_, 'type': 'path', 'box': [r(x0, 2), r(y0, 2), r(x1 - x0, 2), r(y1 - y0, 2)], 'path': {'d': ' '.join(res), 'strokes': strokes},
         'why': why}
    if fill:
        n['path']['fill'] = fill
    if tracks:
        n['tracks'] = tracks
    if time:
        n['time'] = time
    return n


def poly(pts):
    return 'M ' + ' L '.join('%.2f %.2f' % p for p in pts) + ' Z'


U0, U1 = G['row_u']
tu = D['tint']
tint_up = path('tint-history', poly([P(U0, 0), P(U1, 0), P(U1, G['col_v'][1]), P(U0, G['col_v'][1])]), [],
               'the longer-history half of the plane is shaded when the narration names it (B023)',
               tracks={'opacity': fk(tu['upper_opacity'])}, fill={'color': color(tu['rgb']), 'opacity': tu['alpha']})
tint_lo = path('tint-recent', poly([P(U0, G['col_v'][0]), P(U1, G['col_v'][0]), P(U1, 0), P(U0, 0)]), [],
               'then the shade moves to the more-recent half (B023)',
               tracks={'opacity': fk(tu['lower_opacity'])}, fill={'color': color(tu['rgb']), 'opacity': tu['alpha']})

o = D['origin']
gal_x_axis = col_x(axis_y)
plane = {'id': 'plane-marks', 'type': 'group', 'why': 'lines drawn on the tilted tray plane (screen-space paths from the measured plane homography)', 'time': [tc(D['grid_fade'][0] - 0.5), 1e9], 'children': [
    path('grid', ' '.join(rows + cols), [{'color': gcol, 'width': G['minor_w'], 'cap': 'butt'}],
         'a square grid lands on the tray: the line becomes a plane (B021)', tracks={'opacity': fade(*D['grid_fade'])}),
    tint_up, tint_lo,
    path('size-axis', seg(P(U0, 0), P(U1, 0)), [{'color': acol, 'width': G['axis_w'], 'cap': 'butt'}],
         'the old size line stays as the horizontal axis', tracks={'opacity': fade(*D['axis_fade'])}),
    path('size-axis-galleon', 'M %.2f %.2f L %.2f %.2f' % (o[0], axis_y, gal_x_axis, axis_y),
         [{'color': color(D['highlight_rgb']), 'width': D['highlight_w'], 'cap': 'butt'}],
         'the galleon\'s size is traced along the axis from the origin (B022)',
         tracks={'draw': [[tc(D['highlight_draw'][0]), 0], [tc(D['highlight_draw'][1]), 1, 'linear']]}, time=[tc(D['highlight_draw'][0] - 0.5), 1e9]),
    boxed('size-column-up', col_x(up_top) - 6, up_top - 6, col_x(axis_y) + 6, axis_y,
          colpath(up_top, axis_y) + ' ' + ring(col_x(up_top), up_top, D['ring_r']),
          [{'color': dcol, 'width': D['dash_w'], 'dash': D['dash'], 'cap': 'butt'}],
          'a dashed column at the galleon\'s size: every point on it has the same size, any history (B022)',
          tracks={'revealUp': [[tc(D['col_up_draw'][0]), 0], [tc(D['col_up_draw'][1]), 1, 'linear']]}, time=[tc(D['col_up_draw'][0] - 0.5), 1e9]),
    boxed('size-column-down', col_x(axis_y) - 6, axis_y, col_x(pin_y) + 6, pin_y,
          colpath(axis_y, pin_y), [{'color': dcol, 'width': D['dash_w'], 'dash': D['dash'], 'cap': 'butt'}],
          'the column continues below the line; it fades while the galleon rises and returns when the yacht drops onto it (B022, B024)',
          tracks={'revealDown': [[tc(D['col_down_draw'][0]), 0], [tc(D['col_down_draw'][1]), 1, 'linear']],
                  'opacity': fk(D['col_down_a_opacity'])}, time=[tc(D['col_down_draw'][0] - 0.5), 1e9]),
    boxed('size-column-foot', col_x(pin_y) - 6, pin_y, col_x(low_bot) + 6, low_bot + 6,
          colpath(pin_y, low_bot) + ' ' + ring(col_x(low_bot), low_bot, D['ring_r']),
          [{'color': dcol, 'width': D['dash_w'], 'dash': D['dash'], 'cap': 'butt'}],
          'the lower end of the column, with its end ring (B022)',
          tracks={'revealDown': [[tc(D['col_foot_draw'][0]), 0], [tc(D['col_foot_draw'][1]), 1, 'linear']],
                  'opacity': fade(D['col_down_fade'][0], D['col_down_fade'][1], 1, 0)},
          time=[tc(D['col_foot_draw'][0] - 0.5), tc(D['col_down_fade'][1] + 1)]),
    path('size-column-ring', ring(gal_x_axis, axis_y, D['ring_r']), [{'color': dcol, 'width': 1.5}],
         'a ring marks where the galleon\'s column crosses the line',
         time=[tc(D['col_up_draw'][0] - 0.5), tc(D['axis_ring_off'])]),
    boxed('recent-row', D['hdash_x'][0], pin_y - 4, D['hdash_x'][1], pin_y + 4,
          'M %.2f %.2f L %.2f %.2f' % (D['hdash_x'][1], pin_y, D['hdash_x'][0], pin_y),
          [{'color': color(D['hdash_rgb']), 'width': D['hdash_w'], 'dash': D['hdash_dash'], 'cap': 'butt'}],
          'a dashed row joins the yacht and the runabout: the same history, different sizes (B025)',
          tracks={'revealLeft': [[tc(D['hdash_draw'][0]), 0], [tc(D['hdash_draw'][1]), 1, 'linear']]}, time=[tc(D['hdash_draw'][0] - 0.5), 1e9]),
]}

vaxis = {'id': 'history-axis', 'type': 'group', 'why': 'the second axis: how long a design\'s history is (B023)', 'time': [tc(D['vaxis_up_draw'][0] - 0.5), 1e9], 'children': [
    path('history-axis-up', 'M %.2f %.2f L %.2f %.2f' % (P(0, 0) + P(0, G['col_v'][1])), [{'color': color(D['vaxis_rgb']), 'width': D['vaxis_w'], 'cap': 'butt'}],
         'a second axis rises from the origin: up means a longer history (B023)',
         tracks={'draw': [[tc(D['vaxis_up_draw'][0]), 0], [tc(D['vaxis_up_draw'][1]), 1, 'linear']]}),
    path('history-axis-down', 'M %.2f %.2f L %.2f %.2f' % (P(0, 0) + P(0, G['col_v'][0])), [{'color': color(D['vaxis_rgb']), 'width': D['vaxis_w'], 'cap': 'butt'}],
         'and runs down: down means a more recent design (B023)',
         tracks={'draw': [[tc(D['vaxis_down_draw'][0]), 0], [tc(D['vaxis_down_draw'][1]), 1, 'linear']]}, time=[tc(D['vaxis_down_draw'][0] - 0.5), 1e9]),
]}

LB = M['labels']
labels = {'id': 'plane-labels', 'type': 'group', 'why': 'axis and half-plane names', 'time': [tc(min(v['fade'][0] for v in LB.values()) - 0.5), 1e9], 'children': [
    {'id': 'label-' + k, 'type': 'image', 'asset': 'standin-label-' + k, 'box': [b[0], b[1], b[2] - b[0], b[3] - b[1]],
     'tracks': {'opacity': fade(*LB[k]['fade'])}, 'why': LB[k]['why'] + ' STAND-IN: decal lifted from the review cut; replace with label art'}
    for k, b in META['labels'].items()]}

vessels_tilt = {'id': 'tilt-vessels', 'type': 'group', 'grade': VG, 'children': [
    views_node('two-canoe', 'the ceramic canoe rides the tilt and stays at size 2, then leaves (B021)',
               {'time': [T0, tc(M['canoe_fade'][1] + 1)], 'tracks': {'pose': {'use': 'tilt-pose'}, 'opacity': fade(M['canoe_fade'][0], M['canoe_fade'][1], 1, 0)}}),
    views_node('two-galleon', 'the ceramic galleon rides the tilt at size 8 (B021)', {'time': [T0, tc(GA['image_from'] - 0.5)]}),
    galleon]}

two = {'id': 'two-numbers', 'type': 'group', 'time': [T0, 1e9], 'grade': INV,
       'why': 'Unit 3 opens: the tray tilts toward the viewer and becomes a plane with two axes, size and history '
              '(B021-B025). Everything in this group is authored in final screen colours: its grade undoes the stage grade.',
       'children': [
           {'id': 'tilt-set', 'type': 'group', 'grade': VG,
            'why': 'ChatGPT\'s registered tilt stills (workshop, books, guide card, tray, size rail, era tag) cross-faded between neighbouring stills along the '
                   'measured camera pose; the grade matches the stills to the cut',
            'children': [views_node(l, w) for l, w in [
                ('two-workshop', 'the workshop behind the table, seen from the lowering camera'),
                ('two-dictionary', 'the dictionary at the left edge'), ('two-cover', 'its cover'),
                ('two-tray-shadow', 'the tray\'s shadow on the table'), ('two-tray', 'the tray, tilting toward the viewer'),
                ('two-guide', 'the leaf and key guide card at the left'),
                ('two-size-rail', 'the size rail from the line, folding away as the plane arrives'),
                ('two-era', 'the "c. 1600" era tag, folding away')]]},
           plane,
           {'id': 'vessels', 'type': 'group', 'grade': VG, 'why': 'the ceramic vessels standing on the plane, each at its coordinates', 'children': [vessels_tilt['children'][0], vessels_tilt['children'][1],
                                                                       galleon, yacht, run]},
           vaxis, labels]}

# ------------------------------------------------------------------ badges ("[8, -5]")
B = META['badge']
BM = M['badges']
def badge(id_, pos_frames, opacity, expand=None, ink=None, time=None, why=''):
    dx = B['adv_suffix']
    open_ = expand or 1
    kids = [
        {'id': id_ + '-body', 'type': 'image', 'asset': 'badge-plate-body', 'box': [0, 0, B['body_w'], 60], 'why': 'the card plate; it widens to the right as the second number arrives',
         'tracks': {'revealRight': expand_track(expand, lambda e: (B['cap_x'] + dx * (e - 1) + 0.5) / B['body_w'])}},
        {'id': id_ + '-cap', 'type': 'image', 'asset': 'badge-plate-cap', 'box': [B['cap_x'], 0, B['cap_w'], 60], 'why': 'the plate\'s right end rides out with the widening',
         'tracks': {'x': expand_track(expand, lambda e: B['cap_x'] + dx * (e - 1))}},
        {'id': id_ + '-open', 'type': 'image', 'asset': 'badge-open', 'box': [0, 0, 238, 60], 'why': 'the first number, unchanged: "[8"'},
        {'id': id_ + '-suffix', 'type': 'image', 'asset': 'badge-suffix', 'box': [0, 0, 238, 60], 'why': 'the new second number ", -5" inks in', 'tracks': {'opacity': ink if ink else 1}},
        {'id': id_ + '-close', 'type': 'image', 'asset': 'badge-close', 'box': [0, 0, 238, 60], 'why': 'the closing bracket slides right to make room',
         'tracks': {'x': expand_track(expand, lambda e: dx * (e - 1))}},
    ]
    return {'id': id_, 'type': 'group', 'box': [0, 0, 238, 60], 'time': time,
            'tracks': {'x': hold_keys([(c, x) for c, x, y in pos_frames], 0), 'y': hold_keys([(c, y) for c, x, y in pos_frames], 0),
                       'opacity': opacity}, 'children': kids, 'why': why}


def expand_track(expand, f):
    if not expand:
        return r(f(1), 4)
    (a, b) = expand
    n = 8
    return [[tc(a + (b - a) * i / n), r(f(E(a + (b - a) * i / n, a, b)), 4)] if i == 0 else
            [tc(a + (b - a) * i / n), r(f(E(a + (b - a) * i / n, a, b)), 4), 'linear'] for i in range(n + 1)]


import math
b1 = BM['b1']
pos1 = []
for c in range(b1['frames'][0], b1['frames'][1] + 1):
    u = E(c, *b1['move'])
    pos1.append((c, math.floor(910 + 28 * u), math.floor(557 - 42 * u)))
pos1 = [p for i, p in enumerate(pos1) if i == 0 or p[1:] != pos1[i - 1][1:]]
badge1 = badge('tag-galleon', pos1, [[tc(b1['in'][0]), 0], [tc(b1['in'][1]), 1], [tc(b1['out'][0]), 1], [tc(b1['out'][1]), 0]],
               expand=b1['expand'], ink=fade(*b1['ink']), time=[tc(b1['frames'][0] - 0.5), tc(b1['frames'][1] + 0.5)],
               why='the galleon\'s address gains a second number: [8] becomes [8, -5] (B021); it rides the tilt, then clears')
b2 = BM['b2']
pos2 = []
for c in range(b2['frames'][0], b2['frames'][1] + 1):
    t = (c + b2['offset'] - 4145) / 30; s = E(t, 1.95, 4.32); z = 0.72 * s
    py = 489 - 256 * z / (1 + 0.16 * z); px = 688 + 302 * (1 - (489 - py) * 0.00056)
    pos2.append((c, math.floor(min(max(px - 62, 8), 1271 - B['right_open'])), math.floor(min(max(py + 23, 5), 658))))
pos2 = [p for i, p in enumerate(pos2) if i == 0 or p[1:] != pos2[i - 1][1:]]
badge2 = badge('tag-galleon-risen', pos2, [[tc(b2['in'][0]), 0], [tc(b2['in'][1]), 1], [tc(b2['out'][0]), 1], [tc(b2['out'][1]), 0]],
               time=[tc(b2['frames'][0] - 0.5), tc(b2['frames'][1] + 0.5)],
               why='the tag returns under the galleon and rides up with it into the longer-history half (B023)')
tags = {'id': 'coordinate-tags', 'type': 'group', 'time': [tc(b1['frames'][0] - 0.5), tc(b2['frames'][1] + 1)], 'grade': INV,
        'why': 'coordinate tags drawn over everything, in final screen colours (the grade undoes the stage grade)',
        'children': [badge1, badge2]}

# ------------------------------------------------------------------ root
root = S['root']['children']
ids = [c['id'] for c in root]
ti = ids.index('teaching')
teach = root[ti]
# the teaching clock ended at 121.433 s (end of batch 4); past its last key a clock runs on at speed 1, which would
# play the 1D timeline past its closing cut. Extend the hold until the handoff is over.
teach['clock'].append([tc(M['handoff_opacity'][-1][0] + 1), teach['clock'][-1][1]])
hand = {'id': 'teaching-handoff', 'type': 'group', 'time': [teach['time'][0], tc(M['handoff_opacity'][-1][0] + 1)],
        'tracks': {'opacity': lin_keys([(c, a) for c, a in M['handoff_opacity']], 4)},
        'why': 'hands the overhead teaching tray over to the tilting camera: it fades exactly as ChatGPT\'s handoff still '
               'fades along the pose (B021)', 'children': [teach]}
root[ti] = hand
root.insert(ti, two)
root.append(tags)

# ------------------------------------------------------------------ audio
AU = M['audio']
for a in AU['assets']:
    add_asset(a['id'], a['src'])
S['audio'] += AU['clips']

# ------------------------------------------------------------------ editorial
beats = {b['id']: b for b in S['beats']}
for bid, ed in M['editorial'].items():
    b = beats[bid]
    b['visual']['layers'] = ed['layers']
    b['audio'] = ed['audio']
    b['written']['on_screen_text'] = ed['on_screen_text']
    b['written']['on_screen_text_note'] = 'draft: needs Hadi - read from the cut frames'
    b['status'] = 'built in system (batch 5, section-zero-b001-025.json; awaiting Hadi review)'


# ------------------------------------------------------------------ cut grade steps (B021-B025)
# The cut was spliced from separately graded passes: its whole picture steps in brightness at a few frames.
# Each step is a stage-grade key ("hold" = switch on that frame); a "ramp" key blends linearly from the previous one.
def compose(C, Sg):            # C: 3x4 in 0..255 units (out = A.x + b); Sg: 20-number feColorMatrix (0..1)
    Sm = np.array([Sg[0:5], Sg[5:10], Sg[10:15]], float)
    A = np.array(C)[:, :3]; b = np.array(C)[:, 3] / 255
    Mx = A @ Sm; Mx[:, 4] += b
    return [r(float(v), 5) for v in Mx.ravel()] + [0, 0, 0, 1, 0]
for f, C, how in M['grade_steps']:
    S['grade']['keys'].append([tc(f - 0.5) if how == 'hold' else tc(f), compose(C, SG)] + (['hold'] if how == 'hold' else ['linear']))
S['duration'] = END
S['title'] = 'Section Zero - Beats 001-025 (0:00.000-2:37.967), faithful rebuild of the current cut'
S['_readme'][0] = 'Section Zero, Beats 001-025 (0:00.000-2:37.967). This one file is the directorial/editorial layer: every decision about the video lives here.'
S['provenance'] += (' Batch 5 (B021-B025, 2026-12-10): tilt stills from ChatGPT Ceramic-Direction (registered views, read as data), '
                    'motor yacht from 3D-continuation, runabout and shadows from the ceramic atlas; plane marks, tags and every '
                    'time measured on the review cut (tools/data_b021_025_measured.json, tools/assemble_b021_025.py). '
                    'The Dec-3-evening 2D revision that the cut shows has no editable package (MP4 only), so its layout was re-authored from measurements.')
(SC / 'section-zero-b001-025.json').write_text(json.dumps(S, indent=1, ensure_ascii=False))
print('wrote', len(json.dumps(S)), 'bytes; root:', [c['id'] for c in root])
