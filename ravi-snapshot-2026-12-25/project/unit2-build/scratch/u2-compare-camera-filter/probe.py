"""Self-probes for U2-COMPARE-CAMERA-FILTER beyond the selftest:
declared-but-missing sensor channel and malformed res fail by name."""
import importlib.util, json, os
import numpy as np

ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
spec = importlib.util.spec_from_file_location(
    'cmp', os.path.join(ROOT, 'unit2-build/compare_gen_fix1.py'))
cmp = importlib.util.module_from_spec(spec); spec.loader.exec_module(cmp)
dd = os.path.join(ROOT, 'unit2-build/scratch/u2-compare-camera-filter/probe')
os.makedirs(dd, exist_ok=True)
sets = cmp.intended_sets()
kept = sorted(n for n, o in sets['layout'].items()
              if o['group'].startswith('u2_props')
              and n not in sets['labels'] and n not in sets['flights']
              and n not in sets['flight_subtree']
              and n not in sets['p1_subtree'])[0]
keys = ['Camera | Wide \u2192 Tray', kept]
types = {keys[0]: 'CAMERA', kept: 'MESH'}
F = 2748
mw = np.tile(np.eye(3, 4), (F, 2, 1, 1)).astype(np.float64)
mw[:, 1, 2, 3] = -5.0
col = np.ones((F, 2, 4)); pres = np.ones((F, 2), np.uint8)

# 1. sensor_width channel missing from both dumps
for label in ('fix1', 'gen'):
    cmp._write_dump(dd, label, keys, types, ['camera|lens'],
                    mw.reshape(F, 2, 12), col, pres,
                    np.tile([35.0], (F, 1)))
rep = cmp.compare(dd, sets=sets, require_fixes=False)
print('missing sensor:', rep['verdict'],
      [f for f in rep['fails'] if f['kind'].startswith('camera')])
assert rep['verdict'] == 'FAIL' and any(
    'missing' in f.get('why', '') for f in rep['fails'])

# 2. malformed res in ref header
for label in ('fix1', 'gen'):
    cmp._write_dump(dd, label, keys, types,
                    ['camera|lens', 'camera|sensor_width'],
                    mw.reshape(F, 2, 12), col, pres,
                    np.tile([35.0, 36.0], (F, 1)))
h = json.load(open(os.path.join(dd, 'fix1.json'))); h['res'] = [1280.0]
json.dump(h, open(os.path.join(dd, 'fix1.json'), 'w'))
rep = cmp.compare(dd, sets=sets, require_fixes=False)
print('malformed res:', rep['verdict'],
      [f for f in rep['fails'] if f['kind'].startswith('camera')])
assert rep['verdict'] == 'FAIL' and any(
    'res missing/malformed' in f.get('why', '') for f in rep['fails'])

# 3. non-finite lens
for label in ('fix1', 'gen'):
    cmp._write_dump(dd, label, keys, types,
                    ['camera|lens', 'camera|sensor_width'],
                    mw.reshape(F, 2, 12), col, pres,
                    np.tile([np.nan, 36.0], (F, 1)))
rep = cmp.compare(dd, sets=sets, require_fixes=False)
print('nan lens:', rep['verdict'],
      [f for f in rep['fails'] if f['kind'].startswith('camera')])
assert rep['verdict'] == 'FAIL' and any(
    'non-finite' in f.get('why', '') for f in rep['fails'])
print('PROBES PASS 3/3')
