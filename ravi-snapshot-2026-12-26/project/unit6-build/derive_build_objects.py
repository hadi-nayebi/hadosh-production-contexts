"""U6-DUMP: derive the Unit 6 build-object keep list by script (never hand-typed).

Sources: work/u6-gen-inputs/inventory.json (500 drawn scene items + camera,
census) cross-checked against work/u6-gen-inputs/scene-keys.json (camera name,
collection object counts: every collection except 'Origin grid').
Output: unit6-build/ref/build-objects.json beside the extract it feeds.
Refuses by name on any count/name/parent mismatch; writes nothing on refusal.
Run from PROJ: python3 unit6-build/derive_build_objects.py
"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INV = os.path.join(ROOT, 'work/u6-gen-inputs/inventory.json')
KEYS = os.path.join(ROOT, 'work/u6-gen-inputs/scene-keys.json')
OUT = os.path.join(ROOT, 'unit6-build/ref/build-objects.json')
GRID_COLL = 'Origin grid'


def die(msg):
    print('DERIVE REFUSED:', msg)
    sys.exit(1)


inv = json.load(open(INV))
items = inv.get('items')
if not isinstance(items, list) or not items:
    die('inventory items missing/empty')
census = inv.get('census') or {}
names = [i['name'] for i in items]
if len(names) != len(set(names)):
    die('duplicate item names')
camera = (inv.get('camera') or {}).get('name')
if not camera:
    die('inventory camera name missing')
if camera in names:
    die('camera also in items: %r' % camera)
for field, want in (('scene_items', len(names)), ('drawn_items', len(names)),
                    ('camera', 1), ('never_drawn', 0)):
    if census.get(field) != want:
        die('census %s=%r != %r' % (field, census.get(field), want))
if census.get('objects_total') != census.get('grid_pieces', -1) + 1 + len(names):
    die('census objects_total does not sum: %r' % census)
parents = sorted({i['parent'] for i in items if i.get('parent')})
outside = [p for p in parents if p not in set(names) and p != camera]
if outside:
    die('parents outside keep list: %r' % outside[:10])
colls = {}
for i in items:
    colls.setdefault(i['coll'], []).append(i['name'])
by_coll = census.get('by_collection') or {}
if {k: len(v) for k, v in colls.items()} != by_coll:
    die('collection counts != census by_collection')

keys = json.load(open(KEYS))
if keys.get('camera') != camera:
    die('scene-keys camera %r != inventory %r' % (keys.get('camera'), camera))
if keys.get('frames') != census.get('frames'):
    die('frames mismatch %r vs %r' % (keys.get('frames'), census.get('frames')))
key_colls = {c[0]: c[1] for c in keys.get('collections') or []}
grid_n = key_colls.pop(GRID_COLL, None)
if grid_n != census.get('grid_pieces'):
    die('scene-keys grid pieces %r != census %r' % (grid_n, census.get('grid_pieces')))
cam_coll = [c for c, n in key_colls.items() if n == 1 and c not in colls]
if len(cam_coll) != 1:
    die('camera collection not uniquely identified: %r' % cam_coll)
key_colls.pop(cam_coll[0])
if key_colls != by_coll:
    die('scene-keys collection counts != census by_collection: %r vs %r' % (key_colls, by_coll))

keep = sorted(names) + [camera]
doc = {
    'job': 'U6-DUMP',
    'source_inventory': 'work/u6-gen-inputs/inventory.json',
    'source_scene_keys': 'work/u6-gen-inputs/scene-keys.json',
    'reference_sha256': census.get('reference_sha256'),
    'frames': census.get('frames'),
    'camera': camera,
    'camera_collection': cam_coll[0],
    'collections': {k: sorted(v) for k, v in sorted(colls.items())},
    'keep': keep,
}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, 'w') as fh:
    json.dump(doc, fh, indent=1, ensure_ascii=False)
    fh.write('\n')
print('DERIVE OK keep=%d items=%d camera=1 collections=%d grid_pieces_excluded=%d frames=%s'
      % (len(keep), len(names), len(colls) + 1, grid_n, census.get('frames')))
print('DERIVE collections', {k: len(v) for k, v in sorted(colls.items())}, cam_coll[0], 1)
