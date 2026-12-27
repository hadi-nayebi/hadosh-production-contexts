#!/usr/bin/env python3
"""U4-COMPARE-FIX: summarise the C1 compare verdict (proof JSON) plus an
independent channel census GEN slice vs v3, frames 1-680.

From PROJ: python3 work/u4-compare-fix/summarize.py
"""
import collections, json, os, re
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
p = json.load(open(os.path.join(HERE, 'compare-c01-680.json')))
print('verdict', p['verdict'], 'n_fails', p['n_fails'], 'frames', p['frames'],
      'camera_worst_px', p['camera_worst_px'])
print('fails_by_kind', p['fails_by_kind'])
print('judged', p['judged'])
print('declared_unjudged', p['declared_unjudged'])
for f in p['fails']:
    if f[2] == 'head-geometry-refused':
        print('REFUSED', f)
objs = collections.Counter(f[1] for f in p['fails'] if f[2] == 'matrix')
print('matrix fails in capped proof list by object (top):', objs.most_common(5),
      'of', p['fails_by_kind'].get('matrix'), 'matrix fails total')

# independent channel census: shared non-look channels, same rule as compare
gh = json.load(open(os.path.join(HERE, 'gen-c01-680', 'gen.json')))
rh = json.load(open(os.path.join(ROOT, 'unit4-build', 'dump', 'v3.json')))
gch = np.fromfile(os.path.join(HERE, 'gen-c01-680', 'gen.ch.f32'), '<f4') \
    .reshape(gh['n_frames'], len(gh['channels'])).astype(float)
rch = np.fromfile(os.path.join(ROOT, 'unit4-build', 'dump', 'v3.ch.f32'), '<f4') \
    .reshape(rh['n_frames'], len(rh['channels'])).astype(float)[:680]
gc = {c: i for i, c in enumerate(gh['channels'])}
rc = {c: i for i, c in enumerate(rh['channels'])}
shared = [c for c in gc if c in rc and not c.startswith('look|')]
diff = []
frames_hit = np.zeros(680, dtype=bool)
for c in shared:
    gv, rv = gch[:, gc[c]], rch[:, rc[c]]
    tol = 0.0 if c.endswith('|body_hash') or c.endswith('|geo|n') else 1e-4
    bad = ~np.isfinite(gv) | ~np.isfinite(rv) | (np.abs(gv - rv) > tol)
    if bad.any():
        diff.append((c, int(bad.sum()),
                     float(np.nanmax(np.abs(gv - rv))) if np.isfinite(gv - rv).any() else None))
        frames_hit |= bad
diff.sort(key=lambda x: -x[1])
print('shared non-look channels', len(shared), 'differing', len(diff),
      'frames with a differing channel', int(frames_hit.sum()), 'of 680')
print('worst channels by differing frames:', diff[:10])
print('gen-only channels', sum(1 for c in gc if c not in rc),
      'ref-only channels', sum(1 for c in rc if c not in gc))

# census: every declared head object (axis-head-size-lift + arrow-world-size)
# classified by the same dispatch rule: boat suffix, rod suffix, or refused shape
spec = json.load(open(os.path.join(ROOT, 'unit4-build', 'spec', 'intended-differences.json')))
arrows = json.load(open(os.path.join(ROOT, 'unit4-build', 'spec', 'arrows.json')))
boats = {x['id'] for x in arrows['map_arrows']['items']}
rods = {x['id'] for x in arrows['history_axis']}
built = {k: v for k, v in spec['built_names'].items() if not k.startswith('_')}
declared = []
for e in spec['differences']:
    if e['id'] in ('axis-head-size-lift', 'arrow-world-size'):
        declared += [o for o in e['objects'] if o not in declared]
judged_names, refused_names = [], []
for o in declared:
    gen = built.get(o, o)
    suffix = gen[len('Arrowhead | '):] if gen.startswith('Arrowhead | ') else None
    (judged_names if suffix in boats or suffix in rods else refused_names).append(o)
print('declared head census source_count', len(declared),
      'judged_count', len(judged_names),
      'named_unjudged_count', len(refused_names))
print('declared head refused-shape names', refused_names)
