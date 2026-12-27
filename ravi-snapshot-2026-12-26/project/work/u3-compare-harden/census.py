"""U3-COMPARE-HARDEN census: channel/look/presence facts the design rests on.
Run from PROJ: python3 work/u3-compare-harden/census.py"""
import json, re
import numpy as np

rh = json.load(open('unit3-build/dump/v6.json'))
r = np.fromfile('unit3-build/dump/v6.ch.f32', dtype='<f4').reshape(rh['n_frames'], -1)
look = json.load(open('unit3-build/spec/look.json'))['params']
mapped = []
for p in look:
    m = re.fullmatch(r'nodes\["(.*)"\]\.inputs\[(\d+)\]\.default_value', p['path'])
    mapped.append(('look|%s|%s|%s|%d' % (p['owner'], m.group(1), m.group(2), p['index']),
                   'look|mat|%s|%s|%d' % (p['owner'], p['path'], p['index'])))
print('look params', len(look), 'mapped to a v6 channel',
      sum(1 for _, vn in mapped if vn in rh['channels']))
for chunk, path in [('c01', 'unit3-build/dump-gen/gen')] + [
        (c, 'unit3-build/dump-gen-%s/gen' % c) for c in ('c02', 'c03', 'c04', 'c05', 'c06')]:
    h = json.load(open(path + '.json'))
    g = np.fromfile(path + '.ch.f32', dtype='<f4').reshape(h['n_frames'], -1)
    f0 = h['frames'][0]
    shared = [c for c in rh['channels'] if c in h['channels'] and not c.startswith('look|')]
    diffs = 0
    for c in shared:
        d = np.abs(r[f0 - 1:f0 - 1 + h['n_frames'], rh['channels'].index(c)].astype(float)
                   - g[:, h['channels'].index(c)].astype(float))
        if not np.isfinite(d).all() or d.max() > 1e-4:
            diffs += 1
    allnan = partial = lookdiff = 0
    for gn, vn in mapped:
        gv = g[:, h['channels'].index(gn)].astype(float)
        rv = r[f0 - 1:f0 - 1 + h['n_frames'], rh['channels'].index(vn)].astype(float)
        n = int((~np.isfinite(gv)).sum())
        if n == len(gv):
            allnan += 1
        elif n:
            partial += 1
        d = np.abs(gv - rv); d = d[np.isfinite(d)]
        if len(d) and d.max() > 1e-4:
            lookdiff += 1
    print(chunk, 'shared-nonlook', len(shared), 'diffs', diffs,
          'look all-nan', allnan, 'partial-nan', partial, 'finite diffs', lookdiff)
