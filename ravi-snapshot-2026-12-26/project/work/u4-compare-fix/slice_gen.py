#!/usr/bin/env python3
"""Slice GEN dump unit4-build/dump-gen-c01/gen (1-710) to frames 1-680 beside this script."""
import json, os
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
src = os.path.join(ROOT, 'unit4-build', 'dump-gen-c01', 'gen')
dst = os.path.join(HERE, 'gen-c01-680')
os.makedirs(dst, exist_ok=True)
h = json.load(open(src + '.json'))
lo, hi = 1, 680
assert h['frames'][0] <= lo and hi <= h['frames'][1], h['frames']
NF, NO, NC = h['n_frames'], len(h['keys']), len(h['channels'])
sl = slice(lo - h['frames'][0], hi - h['frames'][0] + 1)
for suf, dt, shape in (('.mw.f32', '<f4', (NF, NO, 12)), ('.col.f32', '<f4', (NF, NO, 4)),
                       ('.pres.u8', 'u1', (NF, NO)), ('.ch.f32', '<f4', (NF, NC))):
    a = np.fromfile(src + suf, dtype=dt).reshape(shape)
    np.ascontiguousarray(a[sl]).tofile(os.path.join(dst, 'gen' + suf))
gh = dict(h); gh['frames'] = [lo, hi]; gh['n_frames'] = hi - lo + 1
json.dump(gh, open(os.path.join(dst, 'gen.json'), 'w'))
print('sliced', src, h['frames'], '->', dst, gh['frames'], 'keys', NO, 'channels', NC)
