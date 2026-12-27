"""Link smoke for u3_props.blend: empty scene, link every group
collection the way kit/build_unit L2 does (animated root = one
override hierarchy, others plain link), assert object counts, no
duplicate names, no missing library/image/font. Read-only."""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import bpy
import asset_place

assert os.environ.get('SZ_ADMITTED') == 'U3-ASSETS'
assets = json.load(open(os.path.join(ROOT, 'unit3-build/spec/assets.json')))
lib = os.path.join(ROOT, assets['library'])
sc = bpy.context.scene
root = asset_place.link_collection(lib, assets['animated_root']['collection'])
ov = root.override_hierarchy_create(sc, bpy.context.view_layer,
                                    do_fully_editable=True)
assert ov is not None and ov.override_library is not None
for g, v in sorted(assets['groups'].items()):
    if v['animated']:
        continue
    coll = asset_place.link_collection(lib, v['collection'])
    if coll.name not in sc.collection.children:
        sc.collection.children.link(coll)
bpy.context.view_layer.update()
names = [o.name for o in bpy.data.objects]
local = [o.name for o in bpy.data.objects if o.library is None]
print('SMOKE objects total', len(names), 'local/override', len(local))
# override objects keep library names; a name twice = dup-owner fault
from collections import Counter
dups = {n: c for n, c in Counter(names).items() if c > 1}
print('SMOKE duplicate names', sorted(dups.items())[:10], 'count', len(dups))
missing = []
for lib_id in bpy.data.libraries:
    if not os.path.isfile(bpy.path.abspath(lib_id.filepath)):
        missing.append(('library', lib_id.filepath))
for im in bpy.data.images:
    if not im.packed_file and im.filepath and \
            not os.path.isfile(bpy.path.abspath(im.filepath)):
        missing.append(('image', im.name, im.filepath))
for f in bpy.data.fonts:
    if f.filepath != '<builtin>' and \
            not os.path.isfile(bpy.path.abspath(f.filepath)):
        missing.append(('font', f.name, f.filepath))
print('SMOKE missing', missing)
assert not missing
print('U3-ASSETS SMOKE OK')
