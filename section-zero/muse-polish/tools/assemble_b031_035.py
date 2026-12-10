#!/usr/bin/env python3
"""Authoring tool (run once, locally; provenance only): extend the Beats 001-030 scene with Beats 031-035
(3:13.733-3:58.000). Writes JSON only - no pixels.

Inputs (all data):
  system/scenes/section-zero-b001-030.json   batch-6 scene (unchanged up to 193.733 s)
  tools/data_b031_035_measured.json          every number measured on the review cut (frames at 30 fps)
  tools/assets_b031_035.meta.json            the STAND-IN chip crops (assets_b031_035.py)
  tools/data_b031_035_editorial.json         per-beat editorial text (layers / audio / on-screen text)
  polish/scratch-b7/a/afit_b7.json           voice placement and gains (afit_b031_035.py)
Output: system/scenes/section-zero-b001-035.json. After this runs, the JSON is the source of truth.
Rule kept: nothing before 193.733 s changes (new keys are appended after the old last keys, new layers start
at or after 193.733 s).
"""
import json, pathlib, hashlib, math, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SC = ROOT / 'system' / 'scenes'
S = json.loads((SC / 'section-zero-b001-030.json').read_text())
M = json.loads((ROOT / 'tools' / 'data_b031_035_measured.json').read_text())
META = json.loads((ROOT / 'tools' / 'assets_b031_035.meta.json').read_text())
AFIT = json.loads((ROOT.parent.parent.parent / 'scratch-b7' / 'a' / 'afit_b7.json').read_text())
GR = json.loads((ROOT / 'tools' / 'data_b031_035_grade.json').read_text())
M['grade_keys'] = GR['keys']; M['ref_frame'] = GR['ref_frame']
SNAP = '--snapshot' in sys.argv           # second pass: the print shows the system's own snapshot asset
FPS = 30.0
T0, END = 193.7333, 238.0
F0 = 5812
BIG = 1e9


def tc(c, d=0.0):
    return round((c + d) / FPS, 6)


def r(x, n=3):
    return round(float(x), n)


def lin_keys(fr_vals, n=3, first_hold=False):
    out = []
    for c, v in fr_vals:
        out.append([tc(c), r(v, n)] if not out else [tc(c), r(v, n), 'linear'])
    return out


def thin(fr_vals, tol):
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


def circ(cx, cy, rr):
    return 'M %.2f %.2f a %.2f %.2f 0 1 0 %.2f 0 a %.2f %.2f 0 1 0 %.2f 0' % (cx - rr, cy, rr, rr, 2 * rr, rr, rr, -2 * rr)


def find(n, id_):
    if n.get('id') == id_:
        return n
    for c in n.get('children', []):
        x = find(c, id_)
        if x:
            return x


def add_asset(aid, rel):
    S['assets'][aid] = {'src': rel, 'sha256': hashlib.sha256((SC / rel).read_bytes()).hexdigest()}


def append(node, key, new_keys):
    tr = node.setdefault('tracks', {})
    old = tr.get(key)
    if old is None:
        tr[key] = new_keys
        return
    if not isinstance(old, list):
        old = [[tc(F0 - 2), old]]
    assert new_keys[0][0] > old[-1][0], (node['id'], key)
    tr[key] = old + new_keys


def last_val(node, key, default=1.0):
    v = node.get('tracks', {}).get(key, default)
    return v[-1][1] if isinstance(v, list) else v


O = M['origin']; Ox, Oy = O
P = M['pins']
STYLE = {  # read off the cut (frames 6520 / 6700; perpendicular profiles, tools/b031_035_measure)
    'ray': (96, 78, 45), 'ray_w': 2.6, 'head': (88, 68, 36), 'head_len': 10.0, 'head_half': 3.6,
    'pin': (46, 80, 56), 'pin_r': 3.6,
    'leader': (88, 84, 66), 'leader_w': 1.1, 'leader_dash': '6 4',
    'cap_outer': (54, 66, 40), 'cap_outer_w': 9.5, 'cap_inner': (135, 150, 92), 'cap_inner_w': 6.0,
    'teal_halo': (46, 118, 66), 'teal_core': (22, 85, 64), 'amber_halo': (150, 90, 45), 'amber_core': (128, 58, 24),
    'halo_w': 6.5, 'core_w': 3.0, 'ring_r': 6.0, 'ring_w': 2.2,
    'teal_ring': (40, 112, 72), 'amber_ring': (150, 86, 44),
    'guide': (78, 98, 78), 'guide_w': 2.4, 'guide_dash': '7 4',
}

# ------------------------------------------------------------------ chip timings
EARLY = ['galleon', 'yacht', 'runabout', 'kayak', 'canoe']        # replace the five ceramic boats (crossfade)
LATE = ['coracle', 'longship', 'trireme', 'carrack', 'speedboat', 'houseboat', 'hovercraft']   # B031, one by one
XF = M['crossfade']                                               # 0 -> 1 over 5812-5841


def chip_alpha(k):
    if k in EARLY:
        return thin([(f, a) for f, a in XF], 0.01)
    s = M['chip_in'][k]
    s = [(f, a) for f, a in s]
    return thin(s, 0.01) + ([(s[-1][0] + 1, 1.0)] if s[-1][1] < 1 else [])


def alpha_keys(k):
    return lin_keys(chip_alpha(k), 3)


def t_start(k):
    return tc(chip_alpha(k)[0][0] - 1)


# ------------------------------------------------------------------ old layers fade out at the B031 lead-in
two = find(S['root'], 'two-numbers')
fade = [(f, 1 - a) for f, a in thin(XF, 0.01)]


def fade_out(node, why):
    v0 = last_val(node, 'opacity', 1.0)
    append(node, 'opacity', [[tc(F0 - 1), r(v0)]] + [[tc(f), r(v0 * a), 'linear'] for f, a in fade if f >= F0])
    node['why'] = node.get('why', '') + why


for nid in ('vessels', 'pulses'):
    fade_out(find(two, nid), ' Fades out at the B031 lead-in (5812-5841) as the word map takes over.')
for nid in ('arrow-galleon', 'arrow-yacht', 'arrow-runabout', 'arrow-kayak', 'arrow-canoe', 'arrow-yacht-again'):
    fade_out(find(two, nid), ' Fades out at the B031 lead-in; a thin word-map ray replaces it.')
for nid in ('recent-row', 'recent-row-solid', 'recent-row-extension', 'size-column-up', 'size-column-down', 'tint-history', 'tint-recent'):
    fade_out(find(two, nid), ' Fades out at the B031 lead-in (the word map keeps only the grid, axes and names).')

# the half-plane names: back to full strength on one frame (5813), then glide to the word map's places
LF = M['labels_full_frame']
for k in ('size', 'longer-history', 'more-recent'):
    n = find(two, 'label-' + k)
    append(n, 'opacity', [[tc(LF, -0.75), last_val(n, 'opacity')], [tc(LF, -0.5), 1, 'hold']])
import copy
glide_labels = []   # the two gliding names are new copies, so the original nodes keep their tracks (no change before 193.733 s)
for k, key in (('longer-history', 'label-longer-history'), ('more-recent', 'label-more-recent')):
    n = find(two, 'label-' + k)
    tr = n['tracks']['opacity']; assert tr[-1] == [tc(LF, -0.5), 1, 'hold']
    tr[-1] = [tc(LF, -0.5), 0, 'hold']                           # the original hands over to its copy on frame 5813
    g = M['label_glide'][key]
    xs = thin([(f, x) for f, x, y in g], 0.15); ys = thin([(f, y) for f, x, y in g], 0.15)
    c = copy.deepcopy(n)
    c['id'] = 'wordmap-label-' + k
    c['time'] = [tc(LF, -0.75), BIG]
    c['tracks'] = {'opacity': [[tc(LF, -0.5), 1, 'hold']],
                   'x': [[tc(xs[0][0]), r(xs[0][1], 2)]] + [[tc(f), r(x, 2), 'linear'] for f, x in xs[1:]],
                   'y': [[tc(ys[0][0]), r(ys[0][1], 2)]] + [[tc(f), r(y, 2), 'linear'] for f, y in ys[1:]]}
    c['why'] = ('The "%s" name on the word map: from frame 5813 it takes over from the plane name at full strength and glides to '
                'its word-map place (measured per frame). A copy, so the original node stays unchanged before 193.733 s.' % k)
    glide_labels.append(c)


# ------------------------------------------------------------------ stage grade: the cut's brightness steps in B031-B035
import numpy as np
GK = M.get('grade_keys', [])
for f, mat in GK:
    S['grade']['keys'].append([tc(f), mat, 'hold'])
assert all(S['grade']['keys'][i][0] < S['grade']['keys'][i + 1][0] for i in range(len(S['grade']['keys']) - 1))


def grade_at(frame):
    t = tc(frame); m = None
    for k in S['grade']['keys']:
        if k[0] <= t + 1e-9:
            m = k[1]
    return m


def inverse_grade(mat):
    A = np.eye(5); A[:4, :] = np.array(mat, float).reshape(4, 5)
    return [round(float(v), 5) for v in np.linalg.inv(A)[:4, :].reshape(-1)]


# ------------------------------------------------------------------ the word map (new root layer)
for k, c in META['chips'].items():
    add_asset('chip-' + k, c['src'])


def unit(p):
    dx, dy = p[0] - Ox, p[1] - Oy
    L = math.hypot(dx, dy)
    return dx / L, dy / L, L


def thin_ray(k):
    ux, uy, L = unit(P[k]); px, py = P[k]
    sr, hl, hh = STYLE['pin_r'], STYLE['head_len'], STYLE['head_half']
    a = (Ox + ux * 4, Oy + uy * 4); tip = (px - ux * sr, py - uy * sr); base = (tip[0] - ux * hl, tip[1] - uy * hl)
    nx, ny = -uy, ux
    head = 'M %.2f %.2f L %.2f %.2f L %.2f %.2f Z' % (tip[0], tip[1], base[0] + nx * hh, base[1] + ny * hh, base[0] - nx * hh, base[1] - ny * hh)
    return {'id': 'ray-' + k, 'type': 'group', 'time': [t_start(k), BIG], 'tracks': {'opacity': alpha_keys(k)},
            'why': 'the %s word\'s ray: a thin arrow from the centre to its point' % k,
            'children': [
                {'id': 'ray-%s-shaft' % k, 'type': 'path', 'path': {'d': 'M %.2f %.2f L %.2f %.2f' % (a[0], a[1], base[0] + ux, base[1] + uy),
                 'strokes': [{'color': color(STYLE['ray']), 'width': STYLE['ray_w'], 'cap': 'butt'}]}, 'why': 'shaft'},
                {'id': 'ray-%s-head' % k, 'type': 'path', 'path': {'d': head, 'strokes': [{'color': color(STYLE['head']), 'width': 0.8}],
                 'fill': {'color': color(STYLE['head'])}}, 'why': 'arrowhead just short of the point'},
                {'id': 'ray-%s-pin' % k, 'type': 'path', 'path': {'d': circ(px, py, sr), 'strokes': [{'color': color(STYLE['pin']), 'width': 0.8}],
                 'fill': {'color': color(STYLE['pin'])}}, 'why': 'the word\'s point: a small dark-green dot'}]}


def leader(k):
    x, y, w, h = META['chip_face'][k]; px, py = P[k]
    qx = min(max(px, x), x + w); qy = min(max(py, y), y + h)       # nearest point of the chip face
    if (qx, qy) == (px, py):
        return None
    return {'id': 'leader-' + k, 'type': 'path', 'time': [t_start(k), BIG], 'tracks': {'opacity': alpha_keys(k)},
            'path': {'d': 'M %.2f %.2f L %.2f %.2f' % (qx, qy, px, py),
                     'strokes': [{'color': color(STYLE['leader']), 'width': STYLE['leader_w'], 'dash': STYLE['leader_dash'], 'cap': 'butt'}]},
            'why': 'a faint dashed leader from the %s chip to its point' % k}


def chip(k, asset=None, why=None, tracks=None, time=None):
    c = META['chips'][asset or k]
    return {'id': 'chip-' + (asset or k), 'type': 'image', 'asset': 'chip-' + (asset or k), 'box': c['box'],
            'time': time or [t_start(k), BIG], 'tracks': tracks or {'opacity': alpha_keys(k)},
            'why': (why or 'the "%s" word chip' % k) + '. STAND-IN: chip lifted from the review cut (frame %d); replace with chip art' % c['frame']}


rays = {'id': 'word-rays', 'type': 'group', 'why': 'every vessel word gets a ray from the centre (B031)',
        'children': [thin_ray(k) for k in EARLY + LATE]}
# the brown rays of houseboat/speedboat give way to their coloured rays (B034)
hd = M['ray_house_draw']; sd = M['ray_speed_draw']
append(find(rays, 'ray-houseboat'), 'opacity', [[tc(hd[-1][0]), 1], [tc(hd[-1][0] + 1), 0, 'linear']])
append(find(rays, 'ray-speedboat'), 'opacity', [[tc(sd[-1][0]), 1], [tc(sd[-1][0] + 1), 0, 'linear']])

leaders = {'id': 'word-leaders', 'type': 'group', 'why': 'each chip is tied to its point by a faint dashed leader',
           'children': [x for x in (leader(k) for k in EARLY + LATE if k != 'speedboat') if x]}


# ------------------------------------------------------------------ capsules (B032)
def capsule(nid, k, draw, why):
    px, py = P[k]; ux, uy, L = unit(P[k])
    ex, ey = px + ux * 2, py + uy * 2
    d = 'M %.2f %.2f L %.2f %.2f' % (Ox, Oy, ex, ey)
    dk = lin_keys([(f, e) for f, e in draw], 3)
    return {'id': nid, 'type': 'path', 'path': {'d': d, 'strokes': [
        {'color': color(STYLE['cap_outer']), 'width': STYLE['cap_outer_w'], 'cap': 'round'},
        {'color': color(STYLE['cap_inner']), 'width': STYLE['cap_inner_w'], 'cap': 'round'}]},
        'time': [tc(draw[0][0] - 1), BIG], 'tracks': {'draw': dk}, 'why': why}


CD = M['cap_draw']
f1 = M['cap_fade1']; kt = M['cap_fade1_kayak_tail']
cap_a = {'id': 'capsules-alike', 'type': 'group', 'time': [tc(CD['canoe1'][0][0] - 1), tc(kt['gone'] + 1)],
         'why': '"The canoe and kayak pointed almost the same way": both rays light up as green capsules (B032)',
         'children': [capsule('capsule-canoe', 'canoe', CD['canoe1'], 'the canoe\'s ray lights up first'),
                      capsule('capsule-kayak', 'kayak', CD['kayak1'], 'then the kayak\'s, almost the same direction')]}
cap_a['children'][0]['tracks']['opacity'] = lin_keys(thin(f1, 0.01) + [(kt['hold_until'] + 1, 0)], 3)
kf = [(f, max(kt['hold'], a)) for f, a in thin(f1, 0.01)] + [(kt['hold_until'], kt['hold']), (kt['gone'], 0)]
cap_a['children'][1]['tracks']['opacity'] = lin_keys(kf, 3)
f2 = M['cap_fade2']
cap_b = {'id': 'capsules-opposite', 'type': 'group', 'time': [tc(CD['canoe2'][0][0] - 1), tc(f2[-1][0] + 1)],
         'tracks': {'opacity': lin_keys(thin(f2, 0.01), 3)},
         'why': '"Now look at the canoe and the hovercraft. Their arrows point almost opposite ways." (B032)',
         'children': [capsule('capsule-canoe-again', 'canoe', CD['canoe2'], 'the canoe\'s ray lights up again'),
                      capsule('capsule-hovercraft', 'hovercraft', CD['hover'], 'and the hovercraft\'s, the opposite way')]}

# ------------------------------------------------------------------ chips
GH = M['glaze_house']; GS = M['glaze_speed']
chips = {'id': 'word-chips', 'type': 'group', 'why': 'the vessel words as small cream chips on the tray (B031)',
         'children': [chip(k) for k in EARLY + LATE if k != 'speedboat']}
chips['children'].append(chip('houseboat', 'houseboat-teal', 'B034: the houseboat chip takes a teal glaze',
                              {'opacity': lin_keys(thin([(f, a) for f, a in GH], 0.01), 3)}, [tc(GH[0][0] - 1), BIG]))

# the speedboat: chip, amber glaze, leader and pin move together (B035 slide)
hx, hy = M['speed_chip_home']; pdx, pdy = M['speed_pin_from_chip']
sl = M['speed_slide']
dxk = thin([(f, x - hx) for f, x, y in sl], 0.2); dyk = thin([(f, y - hy) for f, x, y in sl], 0.2)
mv = {'x': lin_keys(dxk, 2), 'y': lin_keys(dyk, 2)}
sx, sy, sw, sh = META['chip_face']['speedboat']
spx, spy = P['speedboat']
qx = sx + sw
speed_set = {'id': 'speedboat-set', 'type': 'group', 'time': [t_start('speedboat'), BIG], 'tracks': mv,
             'why': 'the speedboat word: its chip, leader and point move as one when it slides across the tray (B035)',
             'children': [
                 {'id': 'leader-speedboat', 'type': 'path', 'tracks': {'opacity': alpha_keys('speedboat')},
                  'path': {'d': 'M %.2f %.2f L %.2f %.2f' % (qx, min(max(spy, sy), sy + sh), spx, spy),
                           'strokes': [{'color': color(STYLE['leader']), 'width': STYLE['leader_w'], 'dash': STYLE['leader_dash'], 'cap': 'butt'}]},
                  'why': 'its dashed leader'},
                 {'id': 'speedboat-pin', 'type': 'path', 'time': [tc(sd[-1][0]), BIG],
                  'path': {'d': circ(spx, spy, STYLE['pin_r']), 'strokes': [{'color': color(STYLE['pin']), 'width': 0.8}], 'fill': {'color': color(STYLE['pin'])}},
                  'why': 'its point travels with it (the thin ray\'s own dot hands over when the amber ray takes over)'},
                 chip('speedboat'),
                 chip('speedboat', 'speedboat-amber', 'B034: the speedboat chip takes an amber glaze',
                      {'opacity': lin_keys(thin([(f, a) for f, a in GS], 0.01), 3)}, [tc(GS[0][0] - 1), BIG])]}
chips['children'].append(speed_set)


# ------------------------------------------------------------------ coloured rays (B034) and the slide (B035)
def ang(px, py):
    return math.degrees(math.atan2(py - Oy, px - Ox))


def colour_ray(nid, k, halo, core, ringc, draw, ring_in, chev, why, moving=None):
    ux, uy, L = unit(P[k])
    hl, hh = STYLE['head_len'] + 1, STYLE['head_half'] + 1
    endL = L - STYLE['ring_r'] + 1
    dk = lin_keys(draw, 3)
    kids = [
        {'id': nid + '-halo', 'type': 'path', 'box': [0, -10, endL, 20], 'path': {'d': 'M 4 10 L %.2f 10' % endL,
         'strokes': [{'color': color(halo), 'width': STYLE['halo_w'], 'cap': 'round'}]},
         'tracks': {'draw': dk, 'opacity': lin_keys(M['halo_fade'], 3)}, 'why': 'a soft glow while the pair is introduced, fading later'},
        {'id': nid + '-core', 'type': 'path', 'box': [0, -10, endL, 20], 'path': {'d': 'M 4 10 L %.2f 10' % (endL - hl + 2),
         'strokes': [{'color': color(core), 'width': STYLE['core_w'], 'cap': 'butt'}]}, 'tracks': {'draw': dk}, 'why': 'the coloured ray itself'},
        {'id': nid + '-ring', 'type': 'path', 'box': [L - 10, -10, 20, 20], 'path': {'d': circ(10, 10, STYLE['ring_r']),
         'strokes': [{'color': color(ringc), 'width': STYLE['ring_w']}]},
         'tracks': {'opacity': lin_keys(ring_in + [(f, a) for f, a in M['halo_fade'] if f > ring_in[-1][0]], 3)},
         'why': 'a ring marks the point'},
        {'id': nid + '-head', 'type': 'path', 'box': [0, -10, hl, 20], 'time': [tc(chev[0] - 1), BIG],
         'path': {'d': 'M %.2f 10 L 0 %.2f L 0 %.2f Z' % (hl, 10 - hh, 10 + hh), 'strokes': [{'color': color(core), 'width': 0.8}],
                  'fill': {'color': color(core)}},
         'tracks': {'x': [[tc(chev[0]), r(L * 0.12, 2)], [tc(chev[1]), r(endL - hl, 2), 'smooth']]},
         'why': 'its arrowhead runs out along the ray and settles at the tip'},
    ]
    g = {'id': nid, 'type': 'group', 'box': [Ox, Oy, 0, 0], 'origin': [0, 0], 'time': [tc(draw[0][0] - 1), BIG],
         'tracks': {'angle': r(ang(*P[k]), 3)}, 'why': why, 'children': kids}
    if moving:
        angk, Lk = moving
        g['tracks']['angle'] = angk
        for c in kids[:2]:
            c['origin'] = [0, 0.5]
            c['tracks']['stretchX'] = [[t, r(v / L, 5)] + rest for t, v, *rest in Lk]
        kids[3]['tracks']['x'] += [[t, r(v - (L - endL) - hl, 2)] + rest for t, v, *rest in Lk]
        kids[2]['tracks']['x'] = [[t, r(v - 10, 2)] + rest for t, v, *rest in Lk]
    return g


teal = colour_ray('ray-houseboat-teal', 'houseboat', STYLE['teal_halo'], STYLE['teal_core'], STYLE['teal_ring'],
                  M['ray_house_draw'], [(M['ray_house_draw'][-1][0], 0), (M['ray_house_draw'][-1][0] + 2, 1)], M['chevron_house'],
                  '"Look at houseboat and speedboat": the houseboat\'s ray turns teal (B034)')
# moving speedboat ray: angle and length follow the travelling point (frame by frame where it moves)
frames = sorted(set(f for f, _ in dxk) | set(f for f, _ in dyk))
byf = {f: (x, y) for f, x, y in sl}
pts = [(f, byf[f][0] + pdx, byf[f][1] + pdy) for f in range(sl[0][0], sl[-1][0] + 1)]
angk = lin_keys(thin([(f, ang(x, y)) for f, x, y in pts], 0.05), 3)
Lk = lin_keys(thin([(f, math.hypot(x - Ox, y - Oy)) for f, x, y in pts], 0.2), 2)
Lk[0] = Lk[0] + ['linear']
amber = colour_ray('ray-speedboat-amber', 'speedboat', STYLE['amber_halo'], STYLE['amber_core'], STYLE['amber_ring'],
                   M['ray_speed_draw'], M['ring_speed_in'], M['chevron_speed'],
                   '"Their arrows point almost the same way": the speedboat\'s ray turns amber (B034); it follows the chip when it slides (B035)',
                   moving=(angk, Lk))
# the first key of each moving track must follow the static start: use the static value before the slide
amber['tracks']['angle'] = [[tc(sl[0][0] - 1), r(ang(*P['speedboat']), 3)]] + [k if len(k) == 3 else k + ['linear'] for k in angk]

# B035: guides and the speedboat ring pulses
G = M['guides']
vin = lin_keys(thin(G['vertical_in'], 0.02), 3); hin = lin_keys(thin(G['horizontal_in'], 0.02), 3)
gout = [[t, v, m] for t, v, m in lin_keys([(f, 1 - a) for f, a in thin(G['out'], 0.02)], 3)[1:]]
gst = lambda: {'color': color(STYLE['guide']), 'width': STYLE['guide_w'], 'dash': STYLE['guide_dash'], 'cap': 'butt'}
guides = {'id': 'size-guides', 'type': 'group', 'time': [tc(G['vertical_in'][0][0] - 1), tc(G['out'][-1][0] + 1)],
          'why': '"Where could we show that difference on this map?": dashed guides drop from the size axis to both points (B035)',
          'children': [
              {'id': 'guide-speedboat', 'type': 'path', 'path': {'d': 'M %d %d L %d %d' % tuple(G['v'][0]), 'strokes': [gst()]}, 'tracks': {'opacity': vin + gout}, 'why': 'from the size axis down to the speedboat\'s point'},
              {'id': 'guide-houseboat', 'type': 'path', 'path': {'d': 'M %d %d L %d %d' % tuple(G['v'][1]), 'strokes': [gst()]}, 'tracks': {'opacity': vin + gout}, 'why': 'and to the houseboat\'s'},
              {'id': 'guide-across', 'type': 'path', 'path': {'d': 'M %d %d L %d %d' % tuple(G['h']), 'strokes': [gst()]}, 'tracks': {'opacity': hin + gout}, 'why': 'across to the history axis'}]}
rp = thin(M['ring_speed_pulse'], 0.02)
ring_pulse = {'id': 'speedboat-ring-pulse', 'type': 'path', 'time': [tc(rp[0][0] - 1), tc(rp[-1][0] + 1)],
              'path': {'d': circ(spx, spy, STYLE['ring_r']), 'strokes': [{'color': color(STYLE['amber_ring']), 'width': STYLE['ring_w']}]},
              'tracks': {'opacity': lin_keys(rp, 3)}, 'why': 'the speedboat\'s point pulses twice while the question is asked (B035)'}

word_map = {'id': 'word-map', 'type': 'group', 'time': [T0, BIG], 'grade': inverse_grade(grade_at(M['ref_frame'])),
            'why': 'B031-B035: the ceramic boats give way to a word map - every vessel word as a chip with a ray from the centre. '
                   'Its grade: every colour and chip here was read off the review cut at frame %d, which already carries the stage '
                   'grade in force there; the node grade undoes that once so the stage grade is not applied twice' % M['ref_frame'],
            'children': [rays, leaders, cap_a, cap_b, chips, teal, amber, guides, ring_pulse]}

# ------------------------------------------------------------------ B033 snapshot: flash and print
PR = M['print']; sx0, sy0, sW, sH = PR['src_rect']; b = PR['border_px']
boxes = PR['boxes']
PF = json.loads((ROOT / 'tools' / 'data_b031_035_print_fit.json').read_text())['frames']
pk = []  # [frame, outer x, outer y, outer w, outer h]: the picture as registered on the cut, plus the measured border
x0_, y0_ = boxes[0][1], boxes[0][2]
for f_ in (PR['first_frame'], PF[0][0] - 1):   # 6260-6267: the print sits exactly over the live picture
    pk.append((f_, sx0 - b, sy0 - b, sW + 2 * b, sH + 2 * b))
for f, cx, cy, sc, resp in PF:
    pk.append((f, cx - b, cy - b, sW * sc + 2 * b, sH * sc + 2 * b))
fy = PR['boxes'][-1][2]
for f, x, y in PR['exit']:
    pk.append((f, pk[-1][1], PF[-1][2] - b + (y - fy), pk[-1][3], pk[-1][4]))
scale = [(f, (w - 2 * b) / sW) for f, x, y, w, h in pk]
card = lambda col, dx, dy, nid, why: {'id': nid, 'type': 'path', 'box': [0, 0, 100, 100], 'origin': [0, 0],
    'path': {'d': 'M 0 0 L 100 0 L 100 100 L 0 100 Z', 'strokes': [], 'fill': {'color': col}},
    'tracks': {'x': lin_keys([(f, x + dx) for f, x, y, w, h in pk], 2), 'y': lin_keys([(f, y + dy) for f, x, y, w, h in pk], 2),
               'stretchX': lin_keys([(f, w / 100) for f, x, y, w, h in pk], 5), 'stretchY': lin_keys([(f, h / 100) for f, x, y, w, h in pk], 5)},
    'why': why}
def print_grade():
    A = np.eye(5); A[:4, :] = np.array(inverse_grade(grade_at(6258))).reshape(4, 5)
    T = np.eye(5)
    for ch, (g_, o_) in enumerate(PR['tone']):
        T[ch, ch] = g_; T[ch, 4] = o_
    return [round(float(v), 5) for v in (T @ A)[:4, :].reshape(-1)]


if SNAP:
    add_asset('snapshot-6258', 'assets/opening/muse-derived/b031-035/snapshot-6258.webp')
    content = {'id': 'print-picture', 'type': 'group', 'box': [0, 0, sW, sH], 'origin': [0, 0],
               'tracks': {'x': lin_keys([(f, x + b) for f, x, y, w, h in pk], 2), 'y': lin_keys([(f, y + b) for f, x, y, w, h in pk], 2),
                          'scale': lin_keys(scale, 5)},
               'why': 'the picture on the print: the system\'s own frame at 6258 (208.6 s), cropped to the tray (asset made by snapshot_b031_035.py)',
               'children': [{'id': 'print-photo', 'type': 'image', 'asset': 'snapshot-6258', 'box': [0, 0, sW, sH], 'grade': print_grade(),
                             'why': 'the snapshot. Its grade undoes the stage grade the system frame already carries (so it is not applied twice) '
                                    'and sets the print\'s tone as measured on the cut (slightly more contrast)'}]}
else:
    content = {'id': 'print-picture', 'type': 'group', 'children': [], 'why': 'placeholder for the first pass (no snapshot asset yet)'}
prt = {'id': 'print', 'type': 'group', 'time': [tc(PR['first_frame'] - 0.5), tc(PR['gone_frame'])],
       'why': '"Keep that picture for later": a snapshot print of the map shrinks to the upper-left corner and stays through B033; it slides away at the start of B034',
       'children': [card('rgb(40,44,40)', 2, 2, 'print-shadow', 'a thin dark shadow under the print'),
                    card('rgb(232,224,210)', 0, 0, 'print-card', 'the print\'s cream-white border'), content]}
FL = M['flash']
flash = {'id': 'flash', 'type': 'path', 'time': [tc(FL['alpha'][0][0]), tc(FL['alpha'][-1][0] + 1)],
         'path': {'d': 'M 0 0 L 1280 0 L 1280 720 L 0 720 Z', 'strokes': [], 'fill': {'color': color(FL['rgb'])}},
         'tracks': {'opacity': lin_keys(FL['alpha'], 3)}, 'why': 'the camera shutter: a white flash (B033)'}
snapshot = {'id': 'snapshot', 'type': 'group', 'time': [tc(PR['first_frame'] - 1), tc(PR['gone_frame'] + 1)],
            'why': 'B033: "Keep that picture for later" - shutter flash and a print of the flat word map', 'children': [prt, flash]}

S['root']['children'] += [{'id': 'wordmap-names', 'type': 'group', 'time': [tc(LF, -0.75), BIG], 'grade': two['grade'],
                            'why': 'B031: the two half-plane names that glide to their word-map places (same node grade as two-numbers, where the originals live)', 'children': glide_labels},
                           word_map, snapshot]

# ------------------------------------------------------------------ audio
AF = {it['name']: it for it in AFIT['items']}
add_asset('score-bed-7', 'assets/opening/muse-derived/score-bed-b031-035.wav')
K = 0.70711
g = lambda n: r(sum(AF[n]['gain']) / 2 * K, 4)
def clip(nid, name, why):
    it = AF[name]; t0 = round(it['cut_time'], 6)
    return {'id': nid, 'asset': 'dialogue-stem-b021', 'time': [t0, round(t0 + it['len'], 6)], 'sourceStart': it['src_start'],
            'gain': g(name), 'why': why}
S['audio'] += [
    clip('dialogue-b031', 'stem-b031', 'B031 line from ChatGPT\'s clean dialogue stem (stem time = cut time + 1.567 s).'),
    clip('dialogue-b033', 'stem-b033', 'B033 "Now, back to the tray..." from the same stem (stem time = cut time - 15.233 s).'),
    clip('dialogue-b034-035', 'stem-b034-035', 'B034-B035 lines from the same stem (stem time = cut time - 14.733 s).'),
    {'id': 'score-bed-7', 'asset': 'score-bed-7', 'time': [T0, END], 'gain': 1.0,
     'why': 'STAND-IN bed for Beats 031-035: the review cut minus the placed voice. It still carries the B032-B033 voice '
            '(about 196.4-212.4 s: "The canoe and kayak..." to "Keep that picture for later."), because no clean take of '
            'those lines is in any package. Replace when the take and the real score are placed (pending Hadi).'},
]

# ------------------------------------------------------------------ editorial
ED = json.loads((ROOT / 'tools' / 'data_b031_035_editorial.json').read_text())
beats = {bb['id']: bb for bb in S['beats']}
for bid, ed in ED.items():
    bb = beats[bid]
    bb['visual']['layers'] = ed['layers']
    bb['audio'] = ed['audio']
    bb['written']['on_screen_text'] = ed['on_screen_text']
    bb['written']['on_screen_text_note'] = 'draft: needs Hadi - read from the cut frames'
    bb['status'] = 'built in system (batch 7, section-zero-b001-035.json; awaiting Hadi review)'

S['duration'] = END
S['title'] = 'Section Zero - Beats 001-035 (0:00.000-3:58.000), faithful rebuild of the current cut'
S['_readme'][0] = 'Section Zero, Beats 001-035 (0:00.000-3:58.000). This one file is the directorial/editorial layer: every decision about the video lives here.'
S['provenance'] += (' Batch 7 (B031-B035, 2026-12-10): the chip word map has no package art, so the 14 chips are STAND-IN crops of the '
                    'review cut; rays, pins, leaders, capsules, coloured rays, guides, flash, print frame and every time measured on the '
                    'review cut (tools/measure_b031_035.py -> tools/data_b031_035_measured.json, tools/assemble_b031_035.py); the print '
                    'shows the system\'s own frame 6258 (tools/snapshot_b031_035.py).')
(SC / 'section-zero-b001-035.json').write_text(json.dumps(S, indent=1, ensure_ascii=False))
print('wrote', len(json.dumps(S)), 'bytes; snapshot pass' if SNAP else 'bytes; first pass')
