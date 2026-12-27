"""U6-ARCS: 48 baked chord segments (Arc g j, g 0-3 x j 0-11) -> 4 kit curve_arcs
in unit6-build/spec/arrows.json + intended-differences entries, from the v5g dump.

Measured (dump v5g.mw/col, GEN timeline via retime map B): each group is 12 static
chord segments on a sphere about Hub | local (matrix constant while alpha > 0,
colour rgb constant, alpha identical within a group, fade in/out, peak 0.79).
Points = segment centres extended half a segment at both ends (curve length =
12 segments); radius = median x-column norm of the segment matrices (tube radius,
diameter ~ fleet shaft_d); color_keys = rgb const + alpha RDP linear refit
tol 2e-4 over the alpha>0 span; drawn_runs = alpha>0.01 span (pending GEN
1065-1350 overall). Exits as v5g: alpha fade, then CONSTANT hide_render.
Run from PROJ: python3 work/u6-arcs/build_u6_arcs.py
"""
import json, os, sys
import numpy as np
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import timing  # noqa

def load(p): return json.load(open(os.path.join(ROOT, p)))
def dump(p, d): json.dump(d, open(os.path.join(ROOT, p), 'w'), indent=1, ensure_ascii=False)

ev = load('unit6-build/dump/v5g.json'); K = ev['keys']; ki = {n: i for i, n in enumerate(K)}
mw = np.fromfile(os.path.join(ROOT, 'unit6-build/dump/v5g.mw.f32'), np.float32).reshape(-1, len(K), 3, 4).astype(float)
col = np.fromfile(os.path.join(ROOT, 'unit6-build/dump/v5g.col.f32'), np.float32).reshape(-1, len(K), 4).astype(float)
F1 = mw.shape[0]
mb = load('work/u6-gen-inputs/retime.json')['map_B']
EDITS = [(i['insert_after'], i['frames']) for i in mb['inserts']] + [(c['remove'][0] - 1, -c['frames']) for c in mb['cuts']]
W = timing.remap_fn(EDITS); G1 = W(F1); assert G1 == 2323, G1
removed = set()
for c in mb['cuts']: removed.update(range(c['remove'][0], c['remove'][1] + 1))
GEN2SRC = np.zeros(G1 + 1, int)
for f in range(1, F1 + 1):
    if f not in removed: GEN2SRC[W(f)] = f
for g in range(1, G1 + 1):
    if GEN2SRC[g] == 0: GEN2SRC[g] = GEN2SRC[g - 1]
GV = GEN2SRC[1:G1 + 1] - 1

def rdp_keys(xs, ys, tol=2e-4):
    keep = [0, len(ys) - 1]; stack = [(0, len(ys) - 1)]
    while stack:
        a, b = stack.pop()
        if b - a < 2: continue
        t = (xs[a + 1:b] - xs[a]) / (xs[b] - xs[a])
        err = np.abs(ys[a + 1:b] - (ys[a] + t * (ys[b] - ys[a])))
        k = int(np.argmax(err))
        if err[k] > tol:
            m = a + 1 + k; keep.append(m); stack += [(a, m), (m, b)]
    return sorted(keep)

items, intended = [], []
for g in range(4):
    names = ['Arc %d %d' % (g, j) for j in range(12)]
    assert all(n in ki for n in names), names
    alpha = col[GV, ki[names[0]], 3]
    for n in names[1:]:  # one alpha/rgb per group, proven not assumed
        assert np.abs(col[GV, ki[n]] - col[GV, ki[names[0]]]).max() == 0.0, n
    drawn = np.flatnonzero(alpha > 0.01) + 1
    live = np.flatnonzero(alpha > 0) + 1
    f0 = int(live[0])  # GEN frame; matrix static while alpha>0 (src check below)
    src = GEN2SRC[f0]
    for n in names:
        span = np.flatnonzero(col[:, ki[n], 3] > 0)
        assert np.abs(mw[span, ki[n]] - mw[span[0], ki[n]]).max() == 0.0, n
    centres = np.array([mw[src - 1, ki[n], :, 3] for n in names])
    pts = [centres[0] - (centres[1] - centres[0]) / 2] + list(centres) + \
          [centres[-1] + (centres[-1] - centres[-2]) / 2]
    radius = float(np.median([np.linalg.norm(mw[src - 1, ki[n], :, 0]) for n in names]))
    rgb = [round(float(v), 9) for v in col[src - 1, ki[names[0]], :3]]
    xs = live.astype(float); ys = alpha[live - 1]
    keys = [[int(xs[k]), rgb + [round(float(ys[k]), 9)]] for k in rdp_keys(xs, ys)]
    # refit proof over every live frame
    interp = np.interp(xs, [k[0] for k in keys], [k[1][3] for k in keys])
    assert np.abs(interp - ys).max() <= 2e-4, (g, np.abs(interp - ys).max())
    aid = 'arc-%d' % g
    items.append({'id': aid,
                  'points': [[round(float(v), 9) for v in q] for q in pts],
                  'radius': round(radius, 9),
                  'material': 'Glass \u2022 object emission',
                  'drawn_runs': [[int(drawn[0]), int(drawn[-1])]],
                  'color_keys': keys})
    for n in names:
        intended.append({'object': n, 'channel': 'presence', 'span_gen': [1, G1],
                         'kind': 'removed_v6/must_not_draw_gen',
                         'reason': "U6-ARCS baked chord segment replaced by kit curve 'Arc | %s' "
                                   "(12 static segments, one POLY curve tube, points/radius/colour "
                                   "from dump); ref pres all frames with alpha 0 outside GEN %d-%d "
                                   "and GEN drops the piece entirely, so removed span is the full film"
                                   % (aid, drawn[0], drawn[-1])})
    intended.append({'object': 'Arc | %s' % aid, 'channel': 'presence',
                     'span_gen': [int(drawn[0]), int(drawn[-1])], 'kind': 'gen_only',
                     'reason': 'U6-ARCS kit curve tube replacing 12 baked Arc %d segments; static '
                               'world points, radius and alpha fade from dump' % g})
    print(aid, 'drawn GEN', int(drawn[0]), int(drawn[-1]), 'points', len(pts),
          'radius', round(radius, 9), 'color_keys', len(keys), 'rgb', rgb)

arrows = load('unit6-build/spec/arrows.json')
arrows['curve_arcs'] = {'items': items}
arrows['_status'] += ('; U6-ARCS Dec 26 2026: curve_arcs 4 kit curve tubes replacing 48 baked '
                      'Arc segments GEN 1065-1350 (points/radius/colour from v5g dump)')
arrows['kit'] += ' + curve_arcs (U6-ARCS)'
arrows.setdefault('rules', {})['curve_arcs'] = (
    'static world-space POLY curve tubes; exits per asset as v5g alpha fade then CONSTANT '
    'hide_render; radius = v5g segment tube radius (diameter ~ fleet shaft_d)')
dump('unit6-build/spec/arrows.json', arrows)

diff = load('unit6-build/spec/intended-differences.json')
diff['entries'] = [e for e in diff['entries']
                   if not (str(e.get('object', '')).startswith('Arc ')
                           or str(e.get('object', '')).startswith('Arc | arc-'))] + intended
dump('unit6-build/spec/intended-differences.json', diff)
print('intended entries now', len(diff['entries']), 'arc entries', len(intended))

todo = open(os.path.join(ROOT, 'unit6-build/spec/TODO-FILL.tsv')).read().splitlines()
keep = [r for r in todo if 'arcs.owner' not in r]
assert len(keep) == len(todo) - 1, (len(todo), len(keep))
open(os.path.join(ROOT, 'unit6-build/spec/TODO-FILL.tsv'), 'w').write('\n'.join(keep) + '\n')
print('TODO rows', len(todo), '->', len(keep))
