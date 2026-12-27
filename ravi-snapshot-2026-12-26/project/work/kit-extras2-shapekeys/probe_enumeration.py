"""Enumeration proof for KIT-EXTRAS2-SHAPEKEYS.

Fresh SDNA extract of v6 (pure Python) + existing geom-v6.json evaluated/base data.
Every mesh classified: evaluated==base / differs-with-modifier / differs-with-animated-geometry /
differs-with-shapekey-cause / differs-unexplained (must be 0).
Then compare_extras2.compare() on the bundle (geom shape_keys taken from the fresh SDNA record:
the in-Blender reader is proven by duck-typed fakes in test_dump_extras2.py; live two-reader
agreement waits for the next admitted dump session, no blender.lock in this job).
Known-bad: the pre-edit comparer copy on the same bundle without shape_keys fields must FAIL
naming a turning leaf.
"""
import copy
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(PROJ, 'unit3-build'))
import compare_extras2 as C  # noqa: E402
import sdna_u3 as S  # noqa: E402

V6 = os.path.join(PROJ, 'unit3-ravi-v3/work/project/opening/Picture-03-Ravi-v6.blend')
TRAY = 'B008 | Tray • fluted stoneware'
sd = S.extract(V6, os.path.join(HERE, 'scratch'), [TRAY])
ge = json.load(open(os.path.join(PROJ, 'unit3-build/dump/geom-v6.json')))
db = json.load(open(os.path.join(PROJ, 'unit3-build/dump/dump-v6.json')))

counts = {}
unexplained = []
for n, m in sorted(ge['meshes'].items()):
    if m['base'] is None or m['evaluated'] is None:
        cls = 'empty'
    elif m['base']['bbox_min'] == m['evaluated']['bbox_min'] and m['base']['bbox_max'] == m['evaluated']['bbox_max']:
        cls = 'evaluated==base'
    elif ge['objects'][n]['modifiers']:
        cls = 'differs-with-modifier'
    elif ge['objects'][n]['animated_geometry']:
        cls = 'differs-with-animated-geometry'
    elif C._shape_key_causes(sd['meshes'][n]['shape_keys']):
        cls = 'differs-with-shapekey-cause'
    else:
        cls = 'differs-unexplained'
        unexplained.append(n)
    counts[cls] = counts.get(cls, 0) + 1
print('census over', len(ge['meshes']), 'meshes:', json.dumps(counts, sort_keys=True))
print('unexplained:', unexplained)

for n, m in ge['meshes'].items():
    m['shape_keys'] = copy.deepcopy(sd['meshes'][n]['shape_keys'])
r = C.compare(sd, ge, db)
print('compare PASS evaluated_differs:', json.dumps(r['evaluated_differs']))

# known-bad: pre-edit comparer, bundle without the new field
spec = importlib.util.spec_from_file_location('compare_old', os.path.join(HERE, 'compare_extras2.py'))
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
sd_old = copy.deepcopy(sd)
ge_old = copy.deepcopy(ge)
for m in sd_old['meshes'].values():
    m.pop('shape_keys')
for m in ge_old['meshes'].values():
    m.pop('shape_keys')
try:
    old.compare(sd_old, ge_old, db)
    print('OLD COMPARER: PASS (BAD - blind spot not reproduced)')
except old.Fail as e:
    print('OLD COMPARER FAILS as expected:', e)
